---
name: wiki-update
description: Patch an existing wiki page — refresh stale claims, fold in new evidence from raw/, fix dead links, resolve contradictions surfaced by lint. Use when lint flags issues with a specific page, a new wiki-ingest revealed new evidence for an existing page, a wiki-query exposed a gap, or the user asks to revise a specific page.
license: MIT
compatibility: Designed for Claude Code and other agentskills.io-compatible agents
metadata:
  when_to_invoke: |
    - Lint flagged issues with a specific page
    - A new wiki-ingest revealed new evidence for an existing page
    - A wiki-query exposed a gap
    - The user asks to revise a specific page
  inputs:
    topic_slug: which topic
    page: which wiki page to update
    reason: why the update is happening (lint finding, new evidence, gap, manual request)
  outputs:
    - Updated wiki/<page>.md
    - Re-run lint on that page
---

# wiki-update

Revise a single wiki page.

## Steps

1. **Read the target page.** Identify the claims that need updating.

2. **Identify the change scope.**
   - Fix broken link? → update the link, verify target exists.
   - Fold in new evidence? → read `raw/<source>.md`, add claim with `[source: ...]` citation.
   - Resolve contradiction? → read both claims' sources, decide which to revise or mark as disputed.
   - Refresh stale claim? → check `raw/` for newer evidence, update or add `[verified: <date>]`.

3. **Edit the page.** Make minimal, focused changes. Prefer:
   - Adding claims to existing sections over creating new sections
   - Marking `[confidence: low]` over deletion when evidence is thin
   - Adding `[disputed with: <other-page>]` over removing contested claims

4. **Never edit `raw/`.** If a raw source needs annotation, do it in `wiki/`.

5. **Re-run lint** on the updated page (`python scripts/lint.py <path-to-page>`).

6. **Update `inventory/source-manifest.json`** if a new raw source was absorbed.

7. **Report.** Tell the user:
   - What changed (diff summary)
   - Which lint findings were resolved
   - Any new findings introduced

## Anti-patterns

- **Rewriting the whole page.** A wiki-update should be surgical. Major rewrites are a separate operation.
- **Removing evidence.** If a claim was once true and is now outdated, mark it `[outdated as of: <date>]` rather than deleting. Future readers may want the history.
- **Skipping citations.** Every new claim must cite a source. Lint will fail otherwise.
- **Single-pass updates.** If a page has many issues, run multiple `wiki-update` passes — one per logical change. Easier to review, easier to revert.

## Reference

- [AGENTS.md § wiki-update](../../../AGENTS.md)
- See [[workflow]] in the demo topic for where this skill sits in the lifecycle