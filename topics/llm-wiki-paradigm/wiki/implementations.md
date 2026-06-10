# Implementations: The Open-Source Landscape

> As of June 2026, at least five independent open-source implementations of Karpathy's paradigm exist on GitHub, all explicitly citing his Gist as the theoretical foundation. This page catalogues them, notes their distinguishing features, and flags claims that didn't survive verification.

## At a glance

| Project | Format | Distinguishing feature | Stars (Jun 2026) |
|---------|--------|------------------------|------------------|
| [lucasastorian/llmwiki](https://github.com/lucasastorian/llmwiki) | Next.js + FastAPI + MCP | Filesystem-as-truth, no vector retrieval, 7 MCP tools | ~1.1k |
| [nvk/llm-wiki](https://github.com/nvk/llm-wiki) | Multi-runtime (Claude Code / Codex / OpenCode / AGENTS.md) | Agent-neutral, multi-agent fan-out (5/8/10), anti-confirmation-bias | n/a |
| [kfchou/wiki-skills](https://github.com/kfchou/wiki-skills) | Six-skill lifecycle (Claude Code skills) | Explicit `wiki-init`, `wiki-ingest`, `wiki-query`, `wiki-lint`, `wiki-update`, `wiki-audit` | n/a |
| [ussumant/llm-wiki-compiler](https://github.com/ussumant/llm-wiki-compiler) | Claude Code plugin | Synthesises "project knows" not "code does" | n/a |
| [nashsu/llm_wiki](https://github.com/nashsu/llm_wiki) | Desktop app (cross-platform GUI) | Preserves Karpathy's design elements explicitly | n/a |

[source: project READMEs, surveyed 2026-06-10]

## lucasastorian/llmwiki — the reference web app

**Architecture.** Next.js frontend + FastAPI backend + an MCP server (stdio transport). The wiki lives on disk as plain Markdown in `wiki/`; everything else (search index, page graph) is a derived cache.

**Storage.**
- *Local mode*: SQLite with FTS5 + porter stemming. **Explicitly no vector/embedding retrieval** — full-text search is sufficient because the wiki is already structured.
- *Hosted mode*: PGroonga.

[source: [lucasastorian/llmwiki README](https://github.com/lucasastorian/llmwiki)]

**MCP tool set (7 tools).** `guide`, `search`, `read`, `create`, `edit`, `append`, `delete`. Every tool writes to disk first; the index is rebuilt.

**Online service.** [llmwiki.app](https://llmwiki.app) — a hosted instance.

**Community metrics.** 1.1k stars, 175 forks as of survey date. [source: GitHub repo page, 2026-06-10]

## nvk/llm-wiki — agent-neutral, multi-runtime

**The biggest contribution is portability.** The same wiki spec ships in four flavours:

| Runtime | System prompt size | Notes |
|---------|-------------------|-------|
| Claude Code plugin | ~22k tokens | Full-featured |
| OpenAI Codex plugin | ~3k tokens | Compressed for context budget |
| OpenCode instructions | ~3k tokens | Same as Codex |
| Portable `AGENTS.md` | ~3k tokens | Any agent can read it |
| Pi local model | ~1k tokens | Minimum viable |

[source: [nvk/llm-wiki](https://github.com/nvk/llm-wiki)]

**Multi-agent parallel research.**
- Standard: 5 agents (academic, technical, applied, news, contrarian)
- `--deep`: 8 agents (adds historical, adjacent-fields, data-stats)
- `--retardmax`: 10 agents (max parallelism, skip planning)
- `--plan`: decompose into 3–5 parallel paths

[source: [nvk/llm-wiki](https://github.com/nvk/llm-wiki) README]

**Anti-confirmation-bias iteration.** `--min-time` mode: if the first round mostly found supporting evidence, the second round actively searches for refuting evidence. No wiki page should cite only one side.

[source: [nvk/llm-wiki](https://github.com/nvk/llm-wiki)]

**Multi-wiki hub architecture.**
- Lightweight hub `~/wiki/`: contains only `wikis.json` registry and a global log.
- Each topic lives under `topics/<slug>/` with `inbox/`, `raw/`, `wiki/`, `output/`, optional `inventory/` and `datasets/`.
- Each topic can be opened as a *separate* Obsidian vault.

[source: [nvk/llm-wiki](https://github.com/nvk/llm-wiki)]

This is the architectural template this repo follows. See [AGENTS.md](../../AGENTS.md).

**Thesis-driven filtering.** Before ingesting, decompose the question into key variables, falsifiable predictions, and falsification criteria — then reject sources that don't bear on a variable. This prevents wiki bloat.

[source: [nvk/llm-wiki](https://github.com/nvk/llm-wiki)]

## kfchou/wiki-skills — explicit six-skill lifecycle

**The contribution is naming and packaging the lifecycle.** The six skills are Claude Code skills (`SKILL.md` files) that wrap each operation:

| Skill | Operation |
|-------|-----------|
| `wiki-init` | Bootstrap a topic |
| `wiki-ingest` | Move inbox → raw, link to wiki |
| `wiki-query` | Read wiki, answer |
| `wiki-lint` | Health audit |
| `wiki-update` | Patch an existing page |
| `wiki-audit` | Page-by-page citation walk |

This repo's [`.claude/skills/`](../../.claude/skills) follows the same naming and shape.

[source: [kfchou/wiki-skills](https://github.com/kfchou/wiki-skills)]

## ussumant/llm-wiki-compiler — project-knowledge compiler

**Distinguishing positioning.** The README is explicit about *what* is being compiled: not "what the code does" (API documentation, AST-derived) but "what the project knows" — decisions, deployment notes, ops knowledge, architectural reasoning.

This is the **same conceptual target as Karpathy's paradigm** — the agent reads docs, ADRs, runbooks, chat logs and synthesises a navigable knowledge base.

[source: [ussumant/llm-wiki-compiler](https://github.com/ussumant/llm-wiki-compiler)]

**Refuted claim (do not cite).** The README's "1183-file benchmark with 89% token reduction and $13 vs $2.60 breakeven" claim was flagged during verification and **did not survive adversarial review** (only 1 of 3 judges confirmed). It is included here only so future readers know *not* to repeat it. [source: refuted during this wiki's compilation]

## nashsu/llm_wiki — desktop application

**Cross-platform desktop app** with a GUI on top of the same idea. The README has a section explicitly titled "What we kept from the original" — listing, item by item, the design elements inherited from Karpathy's Gist.

**Refuted claim (do not cite).** A widely-shared summary of this project described it as having a "three-layer architecture (Raw Sources → Wiki → Schema) and three operations (Ingest, Query, Lint)." This claim **did not survive verification** — only 1 of 3 judges confirmed it. The architecture may exist, but the specific three-layer framing is not supported by the source. [source: refuted during this wiki's compilation]

## What none of the implementations do well (yet)

- **Long-term drift measurement.** No implementation ships a longitudinal quality monitor. The lint check is structural; nobody measures *semantic* drift over months.
- **Multi-user editing.** All implementations assume a single owner. Wikis are personal, not collaborative.
- **Permissioning.** No implementation handles private/sensitive source material with role-based access.
- **Cross-wiki search.** The hub architecture exists in nvk/llm-wiki but global cross-topic search is not implemented.

[source: synthesis of [gnu.support critique](https://gnu.support/articles/lack-of-thinking/Critique-of-LLM-Wiki-Tutorial-Limitations-and-Production-Readiness-124404.html) and survey of project READMEs]

## See also

- [[workflow]] — the six-skill lifecycle these implementations embody
- [[criticisms]] — community critique of the implementation landscape
- [[empirical-evidence]] — does any of this *work* better than RAG?