---
name: wiki-ingest
description: Take a new raw input (URL, PDF, tweet thread, file in inbox/), canonicalise it to Markdown, file it in raw/ with a stable filename, and link it into the relevant wiki pages — or queue it for wiki-update. Use when a new source needs to be added to the wiki, a file lands in topics/<slug>/inbox/, or the user provides a URL and asks to add it to the wiki.
license: MIT
compatibility: Designed for Claude Code and other agentskills.io-compatible agents
metadata:
  when_to_invoke: |
    - A new source needs to be added to the wiki
    - A file has been dropped in topics/<slug>/inbox/
    - The user provides a URL and asks to add it to the wiki
  inputs:
    topic_slug: which topic's wiki
    source: URL, file path in inbox/, or pasted content
    source_meta: optional {title, author, date} if known
  outputs:
    - raw/<stable-slug>.md
    - inventory/source-manifest.json updated
    - wiki/<page>.md updated (if claims belong to existing pages)
    - OR a queued wiki-update task for new pages
---

# wiki-ingest

Add a new raw source to an existing topic's wiki.

## Steps

1. **Locate the source.**
   - If the user gave a URL, fetch and parse it.
   - If a file is in `topics/<slug>/inbox/`, read it.
   - If pasted content, write it to a temp file first.

2. **Canonicalise to Markdown.**
   - Strip ads, navigation, footers.
   - Preserve headings, lists, code blocks, citations.
   - Add a frontmatter header:
     ```
     ---
     source_url: <original>
     source_type: tweet | paper | blog | forum | doc | other
     ingested_at: <ISO date>
     slug: <stable-slug>
     ---
     ```

3. **Choose a stable slug.** Filename is `<NN-slug>.md` where NN is a 2-digit sequence number ensuring sort-order. Slug should be:
   - kebab-case
   - Distinctive (don't use just `paper.md`)
   - Author or domain-prefixed when ambiguous (e.g., `karpathy-gist-llm-wiki.md`)

4. **Move from inbox to raw.** If the source was in `inbox/`, delete it after successful canonicalisation.

5. **Update `inventory/source-manifest.json`** — add the new entry. Required fields: `id`, `type`, `title`, `file`, `ingestion_date`. Optional: `url`, `date`, `key_quote`, `verified`.

6. **Extract claims.** For each non-trivial factual claim in the source:
   - Identify which existing wiki page it belongs to (if any).
   - If yes: append the claim to that page with `[source: raw/<file>.md §<section>]` citation. Flag the page for `wiki-lint` re-run.
   - If no existing page fits: queue a `wiki-update` task to create a new page that absorbs the claim.

7. **Anti-confirmation-bias check.** If the source is on a contested topic, search the wiki for existing counter-claims and surface them in the new page or the page being updated. Never write a page that cites only one side.

8. **Report.** Tell the user what was ingested, what was added/updated, and what was queued for `wiki-update`.

## Constraints

- `raw/` files are **immutable**. Never edit a raw source after ingestion.
- Citations must use the `[source: ...]` or markdown-link form — the lint script verifies this.
- Do not invent facts not present in the source. If the source is ambiguous, mark the claim with `[confidence: low]`.

## Reference

- [AGENTS.md § wiki-ingest](../../../AGENTS.md)
- `topics/llm-wiki-paradigm/inventory/source-manifest.json` for the schema.