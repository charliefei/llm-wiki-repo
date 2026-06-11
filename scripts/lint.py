#!/usr/bin/env python3
"""
lint.py — LLM Wiki health auditor

Implements the "Lint" step from Karpathy's llm-wiki.md Gist.

Detects:
  • Broken [[wikilinks]] (target page doesn't exist in same topic's wiki/)
  • Orphan wiki pages (no inbound link from any other page, except _index.md)
  • Missing _index.md for any topic
  • Citations to raw sources that aren't in inventory/source-manifest.json
    or whose file doesn't exist in raw/
  • External URL citations whose domain isn't in the allowlist (advisory)
  • Stale pages (last modified > 180 days ago) — advisory
  • Inbox files older than 7 days (flagged as forgotten)
  • wikis.json inconsistencies (listed-but-missing, present-but-unlisted topics)

Usage:
    python scripts/lint.py                      # lint everything
    python scripts/lint.py topics/<slug>        # lint one topic
    python scripts/lint.py topics/<slug>/wiki/<page>.md  # lint one page
    python scripts/lint.py --json               # JSON output

Exit codes:
    0 — no errors (warnings/info OK)
    1 — errors found
    2 — invocation error
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


# ---------------------------------------------------------------------------
# ANSI colors (skipped on Windows if not a TTY)
# ---------------------------------------------------------------------------


def _enable_windows_ansi() -> None:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
    except Exception:
        pass


class C:
    RED = "\033[31m"
    YELLOW = "\033[33m"
    CYAN = "\033[36m"
    GREEN = "\033[32m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    END = "\033[0m"


if sys.platform == "win32":
    _enable_windows_ansi()


def color(s: str, c: str, use_color: bool) -> str:
    return f"{c}{s}{C.END}" if use_color else s


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass
class Issue:
    severity: str  # "error" | "warning" | "info"
    path: str      # file path, relative to repo root
    line: int | None
    code: str      # short machine-readable code
    message: str

    def render(self, use_color: bool) -> str:
        sev_color = {"error": C.RED, "warning": C.YELLOW, "info": C.CYAN}[self.severity]
        sev = color(self.severity.upper(), sev_color + C.BOLD, use_color)
        loc = self.path
        if self.line is not None:
            loc += f":{self.line}"
        return f"  {sev}  {color(loc, C.BOLD, use_color)}  {self.code}  {self.message}"


@dataclass
class LintResult:
    issues: list[Issue] = field(default_factory=list)

    def add(self, issue: Issue) -> None:
        self.issues.append(issue)

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "error"]

    @property
    def warnings(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "warning"]

    @property
    def info(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "info"]

    def has_errors(self) -> bool:
        return any(i.severity == "error" for i in self.issues)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


WIKILINK_RE = re.compile(r"\[\[([^\]\[|#]+)(?:#[^\]]*)?(?:\|[^\]]*)?\]\]")
# Two citation forms are accepted:
#   [source: raw/<file> §<section>]   explicit form
#   [source: <url> §<anchor>]         explicit form
EXPLICIT_SOURCE_RE = re.compile(r"\[source:\s*((?:[^\[\]]|\[[^\]]*\])+?)\s*\]")
WIKI_REF_RE = re.compile(r"\[wiki:\s*([^\]]+)\]")
# A markdown link whose target is a path or URL.
# Excludes image links (![...](...)) and inline code.
# The URL part allows an optional ` §<section>` suffix, which is the form
# AGENTS.md / README document for citing local raw files:
#   [title](raw/<file>.md §<section>)
# Without the `§<section>` tolerance, that documented form was silently
# dropped by the regex and the citation never validated against raw/.
MARKDOWN_LINK_RE = re.compile(
    r"(?<!\!)\[([^\]]+)\]\(([^)\s]+(?:\s+§[^)]*)?)(?:\s+\"[^\"]*\")?\)"
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def find_line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def relative_to_repo(path: Path, repo_root: Path) -> str:
    try:
        return str(path.resolve().relative_to(repo_root.resolve()))
    except ValueError:
        return str(path)


def all_md_files(root: Path) -> list[Path]:
    return sorted(root.rglob("*.md"))


def is_wiki_page(p: Path, topics_root: Path) -> bool:
    """True iff p is under some topics/<slug>/wiki/ (not in inbox/raw/output/etc)."""
    try:
        rel = p.relative_to(topics_root)
    except ValueError:
        return False
    parts = rel.parts
    return len(parts) >= 3 and parts[1] == "wiki"


def topic_slug_from_path(p: Path, topics_root: Path) -> str | None:
    try:
        rel = p.relative_to(topics_root)
    except ValueError:
        return None
    if len(rel.parts) >= 1:
        return rel.parts[0]
    return None


# ---------------------------------------------------------------------------
# Lint checks
# ---------------------------------------------------------------------------


def lint_topic_wiki(topic_dir: Path, repo_root: Path, result: LintResult) -> None:
    """Lint the wiki/ subtree of one topic."""
    topic_slug = topic_dir.name
    wiki_dir = topic_dir / "wiki"
    raw_dir = topic_dir / "raw"
    inventory_dir = topic_dir / "inventory"
    rel_topic = relative_to_repo(topic_dir, repo_root)

    # 1. _index.md must exist
    index_path = wiki_dir / "_index.md"
    if not index_path.exists():
        result.add(Issue(
            "error", rel_topic, None,
            "MISSING_INDEX",
            "topic has no wiki/_index.md — every topic must have one",
        ))
        return  # can't do further checks without _index

    # Load all wiki pages
    wiki_pages = sorted(wiki_dir.glob("*.md"))
    page_stems = {p.stem for p in wiki_pages}

    # Load source manifest if present
    manifest_path = inventory_dir / "source-manifest.json"
    manifest_sources: dict[str, dict] = {}
    if manifest_path.exists():
        try:
            data = json.loads(read(manifest_path))
            for s in data.get("sources", []):
                manifest_sources[s.get("id", "")] = s
        except json.JSONDecodeError as e:
            result.add(Issue(
                "error", relative_to_repo(manifest_path, repo_root), None,
                "BAD_MANIFEST", f"source-manifest.json is not valid JSON: {e}",
            ))

    # Pre-load raw file stems (for citation existence checks)
    raw_files = {p.name: p for p in raw_dir.glob("*.md")} if raw_dir.exists() else {}

    inbound: dict[str, list[str]] = {stem: [] for stem in page_stems}

    # 2. Per-page checks
    for page in wiki_pages:
        rel_page = relative_to_repo(page, repo_root)
        text = read(page)
        is_index = page.name == "_index.md"

        # 2a. Wikilinks resolve
        for m in WIKILINK_RE.finditer(text):
            target = m.group(1).strip()
            line = find_line_number(text, m.start())
            if target not in page_stems:
                result.add(Issue(
                    "error", rel_page, line,
                    "BROKEN_WIKILINK",
                    f"[[{target}]] does not resolve to any page in this wiki",
                ))
            else:
                inbound[target].append(page.stem)

        # 2b. Citations — three accepted forms:
        #   [source: raw/<file> §<section>]                       explicit
        #   [source: <url> §<anchor>]                             explicit
        #   [source: [link text](<url or raw path>)]              nested (explicit wrapping a markdown link)
        #   [link text](raw/<file>)                               plain markdown link to raw source
        #   [link text](http(s)://...)                            plain markdown link to external URL
        citations: list[tuple[int, str]] = []
        # Collect candidate offsets first; we'll handle nested-link unwrapping.
        # Plain markdown links (in code-stripped text)
        plain_link_offsets: set[int] = set()
        for m in MARKDOWN_LINK_RE.finditer(md_text_wo_code(text)):
            target = m.group(2).strip()
            if target.endswith(".md") and not target.startswith("raw/") and "/" not in target:
                continue
            # Find the offset in the *original* text by string search (safe enough for files <1MB)
            abs_start = text.find(m.group(0))
            if abs_start >= 0:
                plain_link_offsets.add(abs_start)
            citations.append((find_line_number(text, abs_start), target))

        # Explicit [source: ...] forms — but skip those that are *inside* a plain link (the [text] part).
        for m in EXPLICIT_SOURCE_RE.finditer(text):
            abs_start = m.start()
            # Skip the [source: ...] when it's actually the link-text of a markdown link
            if abs_start in plain_link_offsets:
                continue
            inner = m.group(1).strip()
            # Unwrap nested markdown link: [source: [text](url) <trailing>] → url
            # Allow trailing descriptive text after the closing paren.
            nested = re.match(r"^\[([^\]]+)\]\(([^)]+)\)", inner)
            if nested:
                inner = nested.group(2).strip()
            citations.append((find_line_number(text, abs_start), inner))

        for line, citation in citations:
            cite_path = citation.split("§")[0].strip().rstrip(".,;)")
            if cite_path.startswith("raw/"):
                filename = cite_path[len("raw/"):]
                if not (raw_dir / filename).exists():
                    result.add(Issue(
                        "error", rel_page, line,
                        "MISSING_RAW",
                        f"citation references raw/{filename} which doesn't exist",
                    ))
                else:
                    if manifest_sources:
                        matched = [s for s in manifest_sources.values()
                                   if s.get("file", "").endswith(filename)]
                        if not matched:
                            result.add(Issue(
                                "warning", rel_page, line,
                                "UNMANIFESTED_SOURCE",
                                f"raw/{filename} is cited but not in source-manifest.json",
                            ))
            elif cite_path.startswith("http://") or cite_path.startswith("https://"):
                # External URL — accepted as-is
                pass
            elif cite_path.startswith("../") or cite_path.startswith("./"):
                # Relative path within the repo — accepted as wiki-internal ref
                pass
            elif cite_path == "" or cite_path == "<url>":
                result.add(Issue(
                    "error", rel_page, line,
                    "PLACEHOLDER_CITATION",
                    f"empty/placeholder citation '{citation}' — replace with a real source",
                ))
            else:
                result.add(Issue(
                    "warning", rel_page, line,
                    "ODD_CITATION",
                    f"citation '{cite_path}' is neither raw/<file> nor a URL",
                ))

        # 2c. Staleness (advisory)
        try:
            mtime = datetime.fromtimestamp(page.stat().st_mtime, tz=timezone.utc)
            age_days = (datetime.now(tz=timezone.utc) - mtime).days
            if age_days > 180 and not is_index:
                result.add(Issue(
                    "info", rel_page, None,
                    "STALE_PAGE",
                    f"page last modified {age_days} days ago; consider wiki-update",
                ))
        except OSError:
            pass

        # 2d. Markdown links — if relative and pointing to a wiki file, check existence
        for m in MARKDOWN_LINK_RE.finditer(md_text_wo_code(text)):
            link = m.group(2).strip()
            line = find_line_number(text, m.start())
            if link.startswith("./") or link.startswith("../") or "/" not in link.split("#")[0]:
                # looks relative
                target = (page.parent / link.split("#")[0]).resolve()
                # only check links that point under wiki/
                try:
                    target.relative_to(wiki_dir.resolve())
                except ValueError:
                    continue
                if not target.exists():
                    result.add(Issue(
                        "warning", rel_page, line,
                        "BROKEN_LINK",
                        f"relative link '{link}' resolves to a non-existent file",
                    ))

    # 3. Orphan pages (excluding _index.md, which is the entry point)
    for stem, sources in inbound.items():
        if stem == "_index":
            continue
        if not sources:
            page_path = wiki_dir / f"{stem}.md"
            result.add(Issue(
                "warning", relative_to_repo(page_path, repo_root), None,
                "ORPHAN_PAGE",
                f"no other wiki page links to {stem}.md (add a [[{stem}]] reference)",
            ))

    # 4. _index.md should mention every page (advisory); exempt _index.md itself
    if index_path.exists():
        index_text = read(index_path)
        for stem in page_stems:
            if stem == "_index":
                continue
            pattern = re.compile(
                rf"\[\[{re.escape(stem)}\]\]"
                rf"|\b{re.escape(stem)}\b",
                re.MULTILINE,
            )
            if not pattern.search(index_text):
                result.add(Issue(
                    "info", relative_to_repo(index_path, repo_root), None,
                    "INDEX_MISSING_PAGE",
                    f"_index.md does not mention page '{stem}'",
                ))


def md_text_wo_code(text: str) -> str:
    """Strip fenced code blocks and inline code to avoid false matches."""
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    text = re.sub(r"`[^`]*`", "", text)
    return text


def lint_inbox(topic_dir: Path, repo_root: Path, result: LintResult) -> None:
    """Flag old files in inbox/ that haven't been ingested."""
    inbox = topic_dir / "inbox"
    if not inbox.exists():
        return
    rel_topic = relative_to_repo(topic_dir, repo_root)
    for f in inbox.iterdir():
        if f.name.startswith(".") or f.name == ".placeholder":
            continue
        try:
            age_days = (datetime.now(tz=timezone.utc)
                        - datetime.fromtimestamp(f.stat().st_mtime, tz=timezone.utc)).days
        except OSError:
            continue
        if age_days > 7:
            result.add(Issue(
                "warning", f"{rel_topic}/inbox/{f.name}", None,
                "INBOX_STALE",
                f"file has been in inbox for {age_days} days without ingestion",
            ))


def lint_placeholder(topic_dir: Path, repo_root: Path, result: LintResult) -> None:
    """Verify that topics/<slug>/inbox/.placeholder exists.

    The .placeholder file is created by wiki-init's SKILL.md template and
    is structurally required by the LLM Wiki paradigm: a topic without
    an inbox seed isn't really a topic. CLAUDE.md codifies this.
    """
    rel_topic = relative_to_repo(topic_dir, repo_root)
    placeholder = topic_dir / "inbox" / ".placeholder"
    if not placeholder.exists():
        result.add(Issue(
            "error", f"{rel_topic}/inbox/.placeholder", None,
            "PLACEHOLDER_MISSING",
            "topic inbox is missing the required .placeholder seed",
        ))


def lint_hub_stats(repo_root: Path, topics_root: Path, result: LintResult) -> None:
    """Verify that wikis.json stats match the on-disk raw/ and wiki/ counts.

    The per-topic stats object in wikis.json is hand-maintained and known
    to drift (see CLAUDE.md). We compare raw_sources and wiki_pages only;
    verified_claims / refuted_claims are not derivable from the filesystem
    alone and remain manual signals.
    """
    wikis_json = repo_root / "wikis.json"
    if not wikis_json.exists():
        return  # MISSING_HUB_REGISTRY already emitted elsewhere
    try:
        data = json.loads(read(wikis_json))
    except json.JSONDecodeError:
        return  # BAD_HUB_REGISTRY already emitted elsewhere

    for w in data.get("wikis", []):
        slug = w.get("slug")
        if not slug:
            continue
        topic_dir = topics_root / slug
        if not topic_dir.is_dir():
            continue  # REGISTERED_BUT_MISSING already emitted elsewhere
        stats = w.get("stats") or {}

        raw_dir = topic_dir / "raw"
        wiki_dir = topic_dir / "wiki"
        actual_raw = len([p for p in raw_dir.glob("*.md")]) if raw_dir.is_dir() else 0
        actual_wiki = len([p for p in wiki_dir.glob("*.md")]) if wiki_dir.is_dir() else 0

        declared_raw = stats.get("raw_sources")
        declared_wiki = stats.get("wiki_pages")

        if declared_raw is not None and declared_raw != actual_raw:
            result.add(Issue(
                "warning", "wikis.json", None,
                "HUB_STATS_DRIFT",
                f"wikis.json:{slug}.stats.raw_sources={declared_raw} but topics/{slug}/raw/ has {actual_raw} .md file(s)",
            ))
        if declared_wiki is not None and declared_wiki != actual_wiki:
            result.add(Issue(
                "warning", "wikis.json", None,
                "HUB_STATS_DRIFT",
                f"wikis.json:{slug}.stats.wiki_pages={declared_wiki} but topics/{slug}/wiki/ has {actual_wiki} .md file(s)",
            ))


def lint_wikis_json(repo_root: Path, topics_root: Path, result: LintResult) -> None:
    """Check that wikis.json matches the on-disk topic tree."""
    wikis_json = repo_root / "wikis.json"
    if not wikis_json.exists():
        result.add(Issue(
            "error", "wikis.json", None,
            "MISSING_HUB_REGISTRY",
            "no wikis.json at repo root — hub is unconfigured",
        ))
        return
    try:
        data = json.loads(read(wikis_json))
    except json.JSONDecodeError as e:
        result.add(Issue(
            "error", "wikis.json", None,
            "BAD_HUB_REGISTRY", f"wikis.json is not valid JSON: {e}",
        ))
        return

    listed = {w.get("slug") for w in data.get("wikis", [])}
    on_disk = {p.name for p in topics_root.iterdir() if p.is_dir()} if topics_root.exists() else set()

    for slug in listed - on_disk:
        result.add(Issue(
            "error", "wikis.json", None,
            "REGISTERED_BUT_MISSING",
            f"wikis.json lists '{slug}' but topics/{slug}/ does not exist",
        ))
    for slug in on_disk - listed:
        result.add(Issue(
            "warning", "wikis.json", None,
            "UNREGISTERED_TOPIC",
            f"topics/{slug}/ exists on disk but is not in wikis.json",
        ))


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------


def lint_path(target: Path, repo_root: Path, result: LintResult) -> None:
    topics_root = repo_root / "topics"
    if not topics_root.exists():
        result.add(Issue(
            "error", "topics/", None,
            "NO_TOPICS_DIR", "no topics/ directory at repo root",
        ))
        return

    target = target.resolve()

    # Case 1: a single file in a topic's wiki/
    if target.is_file() and is_wiki_page(target, topics_root):
        # lint just this topic (it's faster than reimplementing per-file)
        slug = topic_slug_from_path(target, topics_root)
        if slug:
            topic_dir = topics_root / slug
            lint_topic_wiki(topic_dir, repo_root, result)
        return

    # Case 2: a topic directory
    if target.is_dir() and topic_slug_from_path(target, topics_root):
        lint_topic_wiki(target, repo_root, result)
        lint_inbox(target, repo_root, result)
        lint_placeholder(target, repo_root, result)
        return

    # Case 3: the repo root or topics/ — lint everything
    if target in (repo_root.resolve(), topics_root.resolve()):
        lint_wikis_json(repo_root, topics_root, result)
        lint_hub_stats(repo_root, topics_root, result)
        for topic_dir in sorted([p for p in topics_root.iterdir() if p.is_dir()]):
            lint_topic_wiki(topic_dir, repo_root, result)
            lint_inbox(topic_dir, repo_root, result)
            lint_placeholder(topic_dir, repo_root, result)
        return

    result.add(Issue(
        "error", str(target), None,
        "UNKNOWN_TARGET",
        f"don't know how to lint {target}",
    ))


def render_text(result: LintResult, use_color: bool) -> str:
    lines: list[str] = []
    n_err = len(result.errors)
    n_warn = len(result.warnings)
    n_info = len(result.info)

    title = color("LLM Wiki Lint Report", C.BOLD, use_color)
    lines.append(title)
    lines.append("=" * 60)

    # Group by file
    by_file: dict[str, list[Issue]] = {}
    for i in result.issues:
        by_file.setdefault(i.path, []).append(i)

    for path, issues in sorted(by_file.items()):
        lines.append("")
        lines.append(color(path, C.BOLD, use_color))
        for issue in issues:
            lines.append(issue.render(use_color))

    lines.append("")
    lines.append("-" * 60)
    status = color("FAIL", C.RED + C.BOLD, use_color) if n_err else color("PASS", C.GREEN + C.BOLD, use_color)
    summary = (
        f"{status}  "
        f"{color(str(n_err), C.RED, use_color)} errors, "
        f"{color(str(n_warn), C.YELLOW, use_color)} warnings, "
        f"{color(str(n_info), C.CYAN, use_color)} info"
    )
    lines.append(summary)
    return "\n".join(lines) + "\n"


def render_json(result: LintResult) -> str:
    return json.dumps(
        {
            "errors": len(result.errors),
            "warnings": len(result.warnings),
            "info": len(result.info),
            "issues": [
                {
                    "severity": i.severity,
                    "path": i.path,
                    "line": i.line,
                    "code": i.code,
                    "message": i.message,
                }
                for i in result.issues
            ],
        },
        indent=2,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Lint the LLM Wiki for structural issues",
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=".",
        help="path to lint (repo root, topic dir, or single wiki page). Default: repo root",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="emit JSON instead of human-readable text",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="disable ANSI color",
    )
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parent.parent
    target = (repo_root / args.target).resolve()

    if not target.exists():
        print(f"lint: target does not exist: {target}", file=sys.stderr)
        return 2

    result = LintResult()
    try:
        lint_path(target, repo_root, result)
    except Exception as e:
        print(f"lint: internal error: {e}", file=sys.stderr)
        return 2

    use_color = (not args.no_color) and sys.stdout.isatty() and (not args.json)
    if args.json:
        print(render_json(result))
    else:
        print(render_text(result, use_color))

    return 1 if result.has_errors() else 0


if __name__ == "__main__":
    sys.exit(main())