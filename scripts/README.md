# scripts/

Utilities for operating the LLM Wiki.

## `lint.py` — the Lint step

Implements the health audit that [Karpathy's Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) prescribes.

### What it checks

| Severity | Code | Meaning |
|----------|------|---------|
| **error** | `MISSING_INDEX` | A topic has no `wiki/_index.md` |
| **error** | `BROKEN_WIKILINK` | `[[target]]` doesn't resolve to any page in the wiki |
| **error** | `MISSING_RAW` | `[source: raw/<file>]` cites a file that doesn't exist |
| **error** | `MISSING_HUB_REGISTRY` | No `wikis.json` at repo root |
| **error** | `BAD_HUB_REGISTRY` | `wikis.json` is invalid JSON |
| **error** | `REGISTERED_BUT_MISSING` | `wikis.json` lists a topic that doesn't exist |
| **error** | `NO_TOPICS_DIR` | No `topics/` directory |
| **error** | `BAD_MANIFEST` | `source-manifest.json` is invalid JSON |
| **error** | `PLACEHOLDER_MISSING` | A topic is missing the required `inbox/.placeholder` seed |
| **warning** | `UNMANIFESTED_SOURCE` | A `raw/` file is cited but not in `source-manifest.json` |
| **warning** | `ODD_CITATION` | A citation isn't a `raw/<file>` or URL |
| **warning** | `BROKEN_LINK` | A relative markdown link doesn't resolve |
| **warning** | `ORPHAN_PAGE` | A wiki page has no inbound `[[wikilink]]` |
| **warning** | `INBOX_STALE` | A file in `inbox/` is >7 days old |
| **warning** | `UNREGISTERED_TOPIC` | A `topics/<slug>/` exists but isn't in `wikis.json` |
| **warning** | `HUB_STATS_DRIFT` | `wikis.json` `stats.raw_sources` / `stats.wiki_pages` don't match the on-disk counts |
| **info** | `STALE_PAGE` | A wiki page hasn't been modified in >180 days |
| **info** | `INDEX_MISSING_PAGE` | `_index.md` doesn't mention a wiki page |

### Usage

```bash
# Lint everything
python scripts/lint.py

# Lint one topic
python scripts/lint.py topics/llm-wiki-paradigm

# Lint one page
python scripts/lint.py topics/llm-wiki-paradigm/wiki/implementations.md

# JSON output (for CI)
python scripts/lint.py --json
```

### Exit codes

| Code | Meaning |
|------|---------|
| `0` | No errors (warnings/info OK) |
| `1` | Errors found — fix before committing |
| `2` | Invocation error (bad path, internal exception) |

### Design choices

- **Stdlib only.** Runs anywhere Python 3.8+ runs, no pip install.
- **Read-only.** Lint never edits your files. Fixes happen via `wiki-update`.
- **Fast.** Single pass per file, regex-based. Whole-repo lint runs in well under a second on this repo.
- **Severity thresholds:** errors block commits, warnings should be addressed soon, info is advisory.
- **Colour-coded.** Errors red, warnings yellow, info cyan. Disable with `--no-color`.