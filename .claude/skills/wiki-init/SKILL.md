---
name: wiki-init
description: Bootstrap a new LLM Wiki topic — create the directory tree, scaffold the wiki home page, and write a README that states the thesis, scope, key variables, and falsification criteria. Use when the user asks to start a new research topic as a wiki, scaffold a new topics/<slug>/ directory, or re-scope an existing topic.
license: MIT
compatibility: Designed for Claude Code and other agentskills.io-compatible agents
metadata:
  when_to_invoke: |
    - User asks to start a new research topic as a wiki
    - A new topics/<slug>/ directory needs to be scaffolded
    - Re-run when re-scoping an existing topic (will not destroy existing content)
  inputs:
    topic_slug: kebab-case identifier (e.g., "transformer-interpretability")
    title: human-readable title
    thesis: the research question the wiki will answer
  outputs:
    - topics/<slug>/README.md
    - topics/<slug>/inbox/ (placeholder)
    - topics/<slug>/raw/ (placeholder)
    - topics/<slug>/wiki/_index.md
    - topics/<slug>/output/ (placeholder)
    - topics/<slug>/inventory/ (placeholder)
    - wikis.json updated with new entry
---

# wiki-init

Bootstrap a new LLM Wiki topic in this hub.

## Steps

1. **Confirm scope with the user.** Before creating directories, ask:
   - What is the research question (thesis)?
   - What is in scope vs out of scope?
   - What would falsify the thesis?
   - What is the slug for the topic?

2. **Create the directory tree.**
   ```
   topics/<slug>/
   ├── README.md
   ├── inbox/.placeholder
   ├── raw/.gitkeep
   ├── wiki/_index.md
   ├── output/.gitkeep
   └── inventory/.gitkeep
   ```

3. **Write `topics/<slug>/README.md`** with the following sections:
   - `# Topic: <title>`
   - `## Thesis` — the research question
   - `## Scope` — in scope / out of scope
   - `## Key variables` — the things we want to be able to falsify
   - `## Falsification criteria` — what would prove the thesis wrong
   - `## Current state` — empty for a new topic

   Use `topics/llm-wiki-paradigm/README.md` in this repo as a template.

4. **Write `topics/<slug>/wiki/_index.md`** with:
   - Title and one-paragraph scope summary
   - An empty `## Pages` table to be filled as pages are written
   - A `## TL;DR` section to be filled once pages exist

5. **Update `wikis.json`** at the repo root: add an entry under `wikis` for the new topic with `slug`, `title`, `thesis`, `status: "active"`, `created: <today>`.

6. **Report back to the user** with the directory structure and the thesis statement for confirmation.

## Constraints

- Do not delete or overwrite any existing topic.
- If the topic slug already exists, refuse to overwrite — ask the user.
- Keep placeholder files minimal; the README is the load-bearing artifact.

## Reference

- [AGENTS.md § Topic structure](../../../AGENTS.md)
- See `topics/llm-wiki-paradigm/` for a complete example.