---
name: wiki-audit
description: Walk every wiki page, trace every claim to a raw source, log any claim that lacks one. More thorough than wiki-lint: lint checks structural integrity, audit checks epistemic integrity. Use before publishing a derived report, quarterly for production wikis, after major batches of wiki-ingest, or when the user wants to know "is every claim in the wiki actually sourced?"
license: MIT
compatibility: Designed for Claude Code and other agentskills.io-compatible agents
metadata:
  when_to_invoke: |
    - Before publishing a derived report from the wiki
    - Quarterly for production wikis
    - After major batches of wiki-ingest
    - When the user wants to know "is every claim in the wiki actually sourced?"
  inputs:
    topic_slug: which topic
  outputs:
    - Audit report: per-page claim counts, sourced/unsourced ratio, list of unsourced claims
---

# wiki-audit

Epistemic audit of one wiki. Catches what structural lint cannot.

## Steps

1. **Read every page in `topics/<slug>/wiki/`.**

2. **For each page, enumerate claims.** A claim is any sentence that asserts a fact about the world, the topic, or a source. Skip:
   - Section headers
   - "See also" links
   - Methodological notes about the wiki itself

3. **For each claim, check the citation.**
   - Is there a `[source: ...]` or `[wiki: ...]` marker?
   - Does the cited raw file exist?
   - Does the cited URL/URL-section actually contain the claim?

4. **Log unsourced claims.** Output format per page:
   ```
   ## <page-name>
   - Total claims: <N>
   - Sourced: <M>
   - Unsourced: <K>

   ### Unsourced claims:
   1. "<quote of claim>" — suggested fix: <add citation to raw/X or remove>
   ```

5. **Aggregate.** Total wiki stats:
   - Pages audited
   - Total claims
   - Sourced %
   - Unsourced claim list (for `wiki-update` queue)

6. **Report.** Pass/fail criterion: ≥95% of claims must be sourced to pass. Below that, the wiki needs `wiki-update` cycles.

## Distinguishing from `wiki-lint`

| Concern | wiki-lint | wiki-audit |
|---------|-----------|------------|
| Broken `[[wikilinks]]` | ✅ | ✅ |
| Orphan pages | ✅ | — |
| Missing `[[wikilinks]]` (claim should link to another page) | — | ✅ |
| Every claim has a citation | — | ✅ |
| Citation actually supports the claim | — | ✅ |
| Speed | Fast (regex) | Slow (claim-by-claim) |

Lint is mechanical and runs frequently. Audit is semantic and runs rarely. Use both.

## Constraints

- Audit is **read-only**. Do not edit pages from this skill.
- The output is a queue of `wiki-update` tasks. Address them in a separate pass.

## Reference

- [AGENTS.md § wiki-audit](../../../AGENTS.md)
- See [[empirical-evidence]] in the demo topic for what rigorous sourcing looks like in practice