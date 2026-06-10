@AGENTS.md

## Quick reminders for Claude sessions

The full operating spec is in [AGENTS.md](AGENTS.md). These are the patterns Claude is most likely to get wrong on this self-dogfooding wiki repo:

- **Lint baseline is a floor, not a target.** Clean-repo lint is `0 errors, 8 warnings, 0 info`. The 8 warnings are documented expected; do not "fix" them. New warnings *on top of* the baseline are real regressions — fix them in the wiki, do not silence the lint.
- **Never write `[source: this wiki, ...]`.** The linter rejects self-referential citation forms. For "this is a known gap" or "this is a synthesis", use a `> **Known gap (YYYY-MM-DD):** ...` blockquote. (Pattern that produced 4 lint regressions fixed 2026-06-10.)
- **No self-referential citation — use this form instead.** A wiki page that synthesises or admits a gap should write `> **Known gap (2026-06-10):** ...` (today's date, in a blockquote). `[source: this wiki, ...]` is rejected by the linter; the blockquote form is not.
- **Inbox must contain `.placeholder`.** The `wiki-init/SKILL.md` template creates `inbox/.placeholder`; a topic with empty/missing `inbox/` is incomplete. `python` (not `python3`) is the interpreter; forward slashes work in this bash shell.
- **Pre-commit gate has two halves.** `python scripts/lint.py` audits the wiki; `python scripts/validate-skills.py` audits `.claude/skills/` against the agentskills.io spec. Run both before any commit that touches `wiki/` *or* `.claude/skills/`.
- **Inventory is one file.** Only `inventory/source-manifest.json` is implemented across the repo. References to `inventory/page-graph.json` or `inventory/claim-index.json` are aspirational — don't try to write them.
- **`wikis.json` stats are hand-maintained.** The per-topic `stats: { raw_sources, wiki_pages, verified_claims, refuted_claims }` in [wikis.json](wikis.json) does NOT auto-sync with `wiki/` or `raw/`. Update it whenever sources/pages change, or it will drift (this happened in the `flash-attention` topic before 2026-06-10).
- **Self-dogfooding repo.** This repo is itself a worked example of the LLM Wiki paradigm (`topics/llm-wiki-paradigm/`). When uncertain about a rule, read AGENTS.md, run `python scripts/lint.py`, or check `topics/llm-wiki-paradigm/wiki/_index.md` for a worked answer.
