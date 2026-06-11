# Wiki: Karpathy's LLM Wiki Knowledge Base Paradigm

> **This wiki is itself a worked example of the paradigm it describes.** It was compiled by an LLM agent from the raw sources tracked in [`../inventory/source-manifest.json`](../inventory/source-manifest.json).

## Pages

| Page | What it answers |
|------|-----------------|
| [[overview]] | What is the LLM Wiki paradigm? |
| [[workflow]] | How does the six-skill lifecycle operate day-to-day? |
| [[implementations]] | What open-source implementations exist and how do they differ? |
| [[empirical-evidence]] | What does the preregistered study say about Wiki vs RAG? |
| [[criticisms]] | Where does the paradigm fail or get criticised? |
| [[future-directions]] | What are the open questions and likely trajectories? |
| [[conformance-audit]] | How well does this repo actually conform to Karpathy's paradigm? |

## TL;DR (90 seconds)

In April 2026, Andrej Karpathy published [two tweets and a GitHub Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) proposing a personal knowledge base architecture where an LLM agent compiles raw sources into a persistent, cross-linked Markdown wiki (viewable in Obsidian) and **continuously maintains** it — rather than re-reading raw chunks on every query as traditional RAG does. [source: [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)]

The shift: **knowledge is compiled once and kept fresh, instead of being re-derived on each query.** [source: [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)]

## Key empirical findings (from the preregistered arXiv study)

- Wiki beats vector RAG by **+6.625** on synthesis tasks (judge mean, 4 subtasks). [source: [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1)]
- Wiki citation support rate: **40.2%** vs RAG's **18.9%**. [source: [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1)]
- Wiki cost: **~21× more tokens per query** than RAG. [source: [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1)]
- **Decomposition RAG recovers ~88% of Wiki's advantage at ~3.4× lower cost** — suggesting the wiki structure may not be the active ingredient. [source: [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1)]

## Implementations (5+ as of June 2026)

| Project | Format | Distinguishing feature |
|---------|--------|------------------------|
| [lucasastorian/llmwiki](https://github.com/lucasastorian/llmwiki) | Next.js + MCP server | Filesystem-as-truth, SQLite FTS5 (no vector retrieval), 7 MCP tools |
| [nvk/llm-wiki](https://github.com/nvk/llm-wiki) | Claude Code / Codex / OpenCode / AGENTS.md | Agent-neutral, multi-agent parallel research (5/8/10), anti-confirmation-bias |
| [kfchou/wiki-skills](https://github.com/kfchou/wiki-skills) | Six-skill lifecycle | `wiki-init`, `wiki-ingest`, `wiki-query`, `wiki-lint`, `wiki-update`, `wiki-audit` |
| [ussumant/llm-wiki-compiler](https://github.com/ussumant/llm-wiki-compiler) | Claude Code plugin | Synthesises "project knows" (decisions, ops), not "code does" (API docs) |
| [nashsu/llm_wiki](https://github.com/nashsu/llm_wiki) | Desktop app | Cross-platform GUI + preserves Karpathy's design elements explicitly |

## Status

- **22 verified claims** / **3 refuted claims** / **17 used in this wiki**
- Last lint: 2026-06-11 — 0 errors, 8 warnings, 0 info (all warnings are ODD_CITATION on project-accepted informal commentary; see CLAUDE.md)
- Confidence: high on origin and implementations; medium on empirical generalisability; speculative on future directions

## How this wiki was compiled

1. Deep-research workflow (5 angles, 20 sources, 95 candidate claims)
2. Adversarial verification: each claim voted on by 3 independent judges, ≥2 votes to confirm
3. 22 confirmed claims → 17 deduplicated → 7 wiki pages
4. Refuted claims (3): ussumant "1183-file benchmark", nashsu "three-layer architecture", arXiv `list_pages` tool set

## See also

- [AGENTS.md](../../AGENTS.md) — portable operating spec for any LLM agent
- [README.md](../../README.md) — repo overview
- [Topic README](../README.md) — thesis + falsification criteria