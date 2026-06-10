---
name: wiki-query
description: Answer a user question by reading the compiled wiki (not raw sources). Only descend into raw/ when the wiki has a documented gap. If the answer reveals a wiki gap, queue a wiki-update. Use when the user asks a question about the wiki's topic, or a skill/tool needs to consult the wiki.
license: MIT
compatibility: Designed for Claude Code and other agentskills.io-compatible agents
metadata:
  when_to_invoke: |
    - The user asks a question about the wiki's topic
    - A skill or tool needs to consult the wiki
  inputs:
    topic_slug: which topic's wiki
    question: the user's question
  outputs:
    - A natural-language answer
    - Optionally: queued wiki-update tasks for any gaps surfaced
---

# wiki-query

Answer a question against the compiled wiki.

## Core principle

> **Read `wiki/` first. Only descend into `raw/` if the wiki has a documented gap.**

This is the operational definition of the LLM Wiki paradigm — the wiki is the cache, raw sources are the cold storage.

## Steps

1. **Locate the relevant topic.** If unclear, ask the user.

2. **Read `_index.md`** to map the question to a likely page or set of pages.

3. **Read the candidate pages.** Follow `[[wikilinks]]` as needed, but stay in `wiki/`.

4. **Synthesise the answer.** Inline citations: `[wiki: <page-name>]` for wiki-derived claims; `[source: raw/<file>.md]` only if you had to descend into raw.

5. **Gap detection.** After answering, ask:
   - Is any part of my answer unsupported by a wiki page?
   - Did I have to read `raw/` to answer?
   - Did the question reveal a contradiction between pages?

   If any of these, queue a `wiki-update` task with the specific gap. Do not silently fix the wiki — the user should know.

6. **Report.** Answer + list of queued `wiki-update` tasks (if any).

## When to *not* use this skill

- The question is about a source, not the wiki's topic → use `Read` directly.
- The question is "what does the wiki say about X?" → that's still this skill.
- The question requires accessing sources not yet ingested → use `wiki-ingest` first.

## Anti-patterns

- **Re-reading raw on every query.** If you find yourself reaching for `raw/` often, the wiki needs a `wiki-update` to absorb that content.
- **Skipping the wiki.** Don't answer from your training data when the wiki covers the topic. The whole point is the wiki is authoritative.
- **Hallucinating cross-references.** Only link to pages that actually exist in `wiki/`.

## Reference

- [AGENTS.md § wiki-query](../../../AGENTS.md)
- `topics/llm-wiki-paradigm/wiki/_index.md` for a page map example.