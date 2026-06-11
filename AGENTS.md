# AGENTS.md — LLM Wiki Operations

> **This is an idea file.** It is designed to be copy-pasted to your own LLM Agent. It communicates the high-level idea; your agent will build out the specifics in collaboration with you.
>
> **Origin**: Andrej Karpathy, April 2026 — [gist.github.com/karpathy/442a6bf555914893e9891c11519de94f](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)

## What this is

A **persistent, cross-linked Markdown knowledge base** that an LLM Agent compiles from raw sources and continually maintains. The wiki lives in `topics/<slug>/wiki/` as ordinary `.md` files — viewable in Obsidian, version-controllable with git, and editable by any text tool. You rarely ever edit it manually; it's the domain of the LLM.

## Core invariant

> **Filesystem is the source of truth. Everything else (search index, lint report, derived views) is rebuildable from the files.**

If a file isn't on disk, it doesn't exist. If two pages disagree, the file timestamps decide which is canonical.

## Directory layout

```
<hub-root>/
├── AGENTS.md                    ← this file (portable spec)
├── wikis.json                   ← registry of all topics
├── topics/
│   └── <topic-slug>/            ← one topic per research area
│       ├── README.md            ← thesis + scope (the question being answered)
│       ├── inbox/               ← NEW raw inputs land here first
│       ├── raw/                 ← canonicalised source documents
│       ├── wiki/                ← COMPILED knowledge (the wiki itself)
│       │   ├── _index.md        ← wiki home, required
│       │   └── <page>.md        ← one topic per page
│       ├── output/              ← generated artifacts (reports, exports)
│       ├── inventory/           ← optional structured index
│       └── datasets/            ← optional structured data
└── scripts/
    └── lint.py                  ← wiki health auditor (mandatory)
```

## The six-skill lifecycle

Any agent operating on this wiki should support these six operations:

| # | Skill | Purpose | When to use |
|---|-------|---------|-------------|
| 1 | **`wiki-init`** | Bootstrap a new topic: create dirs, scaffold `_index.md`, write README thesis | Once per topic |
| 2 | **`wiki-ingest`** | Move an inbox item into `raw/`, extract structured claims, link to wiki pages | New source arrives |
| 3 | **`wiki-query`** | Answer a question by reading `wiki/` (rarely re-reading `raw/`); may update a page if answer reveals a gap | User asks |
| 4 | **`wiki-lint`** | Run `scripts/lint.py`; surface broken links, orphans, stale citations, contradictions | Before commits, on schedule |
| 5 | **`wiki-update`** | Patch an existing page: refresh stale claims, fix links, fold in new evidence from `raw/` | When lint flags issues or evidence shifts |
| 6 | **`wiki-audit`** | Page-by-page citation walk: every claim traced to a `raw/` source; gaps logged | Periodically or before publishing |

## Operating principles

### 1. Compile, don't retrieve (the core shift)

Traditional RAG re-reads raw chunks on every query. This wiki **compiles** raw sources into structured pages once, and **maintains** that compilation. A query reads `wiki/`, not `raw/`. New evidence flows into `wiki/` via `wiki-update`, not by re-reading the original document.

### 2. Raw is immutable; wiki is mutable

Files in `raw/` are treated as read-only citations. If you need to challenge or annotate a raw source, do it in `wiki/<page>.md`, not by editing `raw/`.

### 3. Every wiki claim cites a raw source

Every non-trivial factual claim in `wiki/<page>.md` must end with a citation of the form `[source: raw/<filename>.md §<section>]` or `[source: <URL>]`. The lint script verifies this.

### 4. Cross-link aggressively

When a concept appears in two pages, link both directions. Use Obsidian-style `[[wiki-page-name]]` wikilinks (these are just markdown links to other files in `wiki/`).

### 5. Lint is non-optional

Before any commit that touches `wiki/`, run `scripts/lint.py`. If it fails, fix the wiki, do not silence the lint.

### 6. Pages should be self-contained

A single wiki page should answer its titular question without requiring the reader to chase links. Links are for depth, not for basic comprehension.

## Multi-agent patterns

When the topic is large or contested, fan out:

- **Standard (5 agents)**: academic, technical, applied, news, contrarian — synthesize.
- **Deep (8 agents)**: standard + historical, adjacent-fields, data-stats.
- **Max (10 agents)**: skip planning, max parallelism, most aggressive.
- **`--plan` mode**: decompose the research question into 3–5 parallel paths before fanning out.

**Anti-confirmation-bias**: in a second pass, if the first round mostly surfaced supporting evidence, actively search for refuting evidence. Never write a wiki page that only cites supporting sources.

**Thesis-driven filtering**: before ingesting, state the research question, its key variables, falsifiable predictions, and falsification criteria. Reject sources that don't bear on a variable.

## Multi-wiki hub

This repo is a *hub*. Each topic under `topics/<slug>/` is an independent wiki that can be opened as its own Obsidian vault. The hub tracks them in `wikis.json`:

```json
{
  "hub": "<hub-root>",
  "wikis": [
    { "slug": "<topic-slug>", "title": "...", "thesis": "...", "status": "active|dormant" }
  ]
}
```

To add a topic: add an entry to `wikis.json` and run `wiki-init` on its slug.

## What this is NOT

- Not a vector database. (Optional secondary index may exist, but the filesystem is authoritative.)
- Not a CMS. (No admin UI; agents are the editors.)
- Not a notebook. (Pages are reference documents, not free-form scratch space — that lives in `inbox/`.)

## Operational quickstart

Concrete commands for working in this repo. For the full operator manual, see [`README.md`](README.md).

| Step | Command | Notes |
|---|---|---|
| Lint everything | `python scripts/lint.py` | Exit 0 = pass, 1 = errors, 2 = invocation error. Read-only. |
| Lint one topic | `python scripts/lint.py topics/<slug>` | Scoped run |
| Lint one page | `python scripts/lint.py topics/<slug>/wiki/<page>.md` | Single file |
| JSON output (CI) | `python scripts/lint.py --json` | Machine-readable |
| Validate skills | `python scripts/validate-skills.py` | Checks every `.claude/skills/<name>/SKILL.md` against the agentskills.io spec |
| Pre-commit gate | `python scripts/lint.py && python scripts/validate-skills.py` | Both must pass before any commit touching `wiki/` or `.claude/skills/` |

Requires Python 3.8+ — stdlib only, no `pip install` needed. On Windows the interpreter is `python` (not `python3`); forward-slash paths work in the bash shell.

## Operational gotchas

- **Clean-repo lint baseline is `0 errors, 8 warnings, 0 info`.** All 8 are `ODD_CITATION` on informal commentary wrapped in `[source: …]` brackets (e.g. `[source: project READMEs, surveyed 2026-06-10]`) inside the `llm-wiki-paradigm` topic. They are **expected and acceptable** — do not "fix" by deleting the commentary. Two additional structural checks are wired into the linter and should NOT fire on a clean repo: `PLACEHOLDER_MISSING` (ERROR — every topic's `inbox/.placeholder` must exist) and `HUB_STATS_DRIFT` (WARNING — `wikis.json` per-topic `stats.raw_sources` / `stats.wiki_pages` must match the actual `.md` count in `raw/` and `wiki/`). Either firing = real regression.
- **`raw/` is read-only after ingestion.** Corrections, annotations, and counter-arguments belong in `wiki/`, never in `raw/`. Re-ingesting a corrected source is fine; in-place edits are not.
- **`wikis.json` and `topics/` must stay in sync.** A `topics/<slug>/` without a registry entry triggers `UNREGISTERED_TOPIC`; the reverse triggers `REGISTERED_BUT_MISSING` (an *error*).
- **`inbox/` files older than 7 days trigger `INBOX_STALE`.** Process via `wiki-ingest` or delete them; `inbox/` is not for parking work.
- **Citation forms recognised by lint:** `[text](URL)`, `[text](raw/<file>.md §<section>)`, `[source: raw/<file>]`. Anything else surfaces as `ODD_CITATION`.
- **The hub registry path is literal.** `wikis.json` lives at the repo root, not under `topics/`. The schema is `{ hub, schema_version, wikis: [...] }`; see `README.md` for field details.

## See also

- [`README.md`](README.md) — full operator manual: per-skill walkthroughs, CLI flags, exit codes, conventions
- `topics/llm-wiki-paradigm/` — a live example: this paradigm applied to its own research
- `scripts/lint.py` — the health auditor
- [`scripts/README.md`](scripts/README.md) — issue-code reference for the linter
- `scripts/validate-skills.py` — validates `.claude/skills/` against the [agentskills.io](https://agentskills.io/specification) spec
- `.claude/skills/wiki-*/SKILL.md` — Claude Code / agentskills.io-compatible skill wrappers around the six operations
- `wikis.json` — current hub registry

## Skill packaging convention

Skills follow the [agentskills.io open standard](https://agentskills.io/specification):

```
.claude/skills/
└── wiki-<operation>/
    └── SKILL.md      # required: YAML frontmatter (name, description) + Markdown body
```

Required frontmatter:
- `name` (1–64 chars, lowercase alphanumeric + hyphens, must match parent directory)
- `description` (1–1024 chars, describes what + when)

Optional: `license`, `compatibility`, `metadata` (arbitrary key-value), `allowed-tools`.

Validate with: `python scripts/validate-skills.py`.