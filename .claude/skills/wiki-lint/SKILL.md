---
name: wiki-lint
description: Run the wiki health auditor (scripts/lint.py). Detect broken internal links, orphan pages, missing citations, stale sources, and other structural issues. Surface findings; do not silently fix them. Use before any commit that touches wiki/, on a schedule for active wikis, after batches of wiki-update, or when the user asks for a health check.
license: MIT
compatibility: Designed for Claude Code and other agentskills.io-compatible agents. Requires Python 3.8+ for scripts/lint.py
metadata:
  when_to_invoke: |
    - Before any commit that touches wiki/
    - On a schedule (e.g., weekly for active wikis)
    - The user asks for a health check
    - After a batch of wiki-update operations
  inputs:
    topic_slug: optional — limit to one topic; default = all
  outputs:
    - Lint report: pass/fail + list of issues + suggested fixes
---

# wiki-lint

Audit the structural integrity of one or all wikis in this hub.

## Steps

1. **Run `scripts/lint.py`.**
   - All topics: `python scripts/lint.py`
   - One topic: `python scripts/lint.py topics/<slug>`
   - One page: `python scripts/lint.py topics/<slug>/wiki/<page>.md`
   - JSON output (for CI): `python scripts/lint.py --json`

2. **Parse the output.** The script reports issues with file path and line number.

3. **Categorise issues.**
   - **Errors** (must fix before commit):
     - Broken `[[wikilinks]]` (target page doesn't exist)
     - Wiki pages with no inbound links (orphans — except `_index.md`)
     - Wiki pages missing `_index.md` entry
   - **Warnings** (should fix soon):
     - Citations to raw sources not in `inventory/source-manifest.json`
     - Citations using deprecated syntax
     - Pages not updated in >N days (configurable, default 30)
   - **Info** (advisory):
     - Stale `wikis.json` entry
     - Empty placeholder files in `inbox/`, `raw/`, `output/`

4. **Report to user.** For each issue:
   - File and line
   - Issue type
   - Suggested fix (don't auto-fix)

5. **Offer to fix.** Ask the user: "Run `wiki-update` to address these issues, or leave for manual review?"

## Constraints

- Lint is read-only. It never modifies wiki files.
- Lint is **non-optional** before commits. If it fails, fix the wiki, do not silence the lint.

## Reference

- [AGENTS.md § Lint is non-optional](../../../AGENTS.md)
- `scripts/lint.py` — implementation
- See [[criticisms]] in the demo topic for why structural lint is necessary but not sufficient