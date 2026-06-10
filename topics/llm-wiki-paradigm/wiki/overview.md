# Overview: What is the LLM Wiki Paradigm?

## The one-line definition

A **persistent, cross-linked Markdown knowledge base** that an LLM agent compiles from raw sources and continually maintains — replacing the "retrieve-on-every-query" model of RAG with a "compile-once-and-keep-fresh" model.

[source: [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)]

## Origin

**April 2026.** Andrej Karpathy posted [a tweet on 2026-04-02](https://x.com/karpathy/status/2039805659525644595) describing the workflow, then [a follow-up on 2026-04-04](https://x.com/karpathy/status/2040470801506541998) framing it as a portable "idea file" — explicitly stating that sharing specific code was unnecessary; the idea itself was the contribution.

> "there is less of a point/need of sharing the specific code/app, you just share the idea."

[source: [Karpathy 2026-04-04 tweet](https://x.com/karpathy/status/2040470801506541998)]

The canonical idea file is the [Gist `karpathy/442a6bf555914893e9891c11519de94f`](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f), which opens with:

> "This is an idea file, it is designed to be copy pasted to your own LLM Agent..."

## The workflow in Karpathy's words

> "Raw data from a given number of sources is collected, then compiled by an LLM into a .md wiki, then operated on by various CLIs by the LLM to do Q&A and to incrementally enhance the wiki, all viewable in Obsidian. You rarely ever write or edit the wiki manually; it's the domain of the LLM."

[source: [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)]

He closes the original tweet with a deliberate signal:

> "I think there is room here for an incredible new product instead of a hacky collection of scripts."

[source: [Karpathy 2026-04-02 tweet](https://x.com/karpathy/status/2039805659525644595)]

Karpathy also publicly noted that a large share of his own LLM token throughput had shifted from "operating code" to "operating knowledge" — code-as-knowledge and notes-as-knowledge in markdown form, managed through personal knowledge bases. [source: [aimaker.substack.com](https://aimaker.substack.com/p/llm-wiki-obsidian-knowledge-base-andrej-karphaty)]

## The three shifts vs traditional RAG

| Axis | Traditional RAG | LLM Wiki |
|------|----------------|----------|
| **Knowledge lifecycle** | Re-retrieved from raw chunks on every query | Compiled once into structured pages, maintained continuously |
| **Maintenance model** | Passive — re-index when documents change | Active — LLM agent fixes stale claims, repairs links, surfaces contradictions |
| **Surface for users** | Chat-style answers synthesised at query time | Pre-compiled, cross-linked, Obsidian-readable knowledge graph |

The core shift is captured by [lucasastorian/llmwiki's README](https://github.com/lucasastorian/llmwiki):

> "Personal wikis usually fail on maintenance, not intent. Someone has to update links, fix stale summaries, merge overlapping pages, and keep citations aligned with the source material. That work scales with the number of sources, and people stop doing it. LLM Wiki offloads that editing work."

[source: [lucasastorian/llmwiki](https://github.com/lucasastorian/llmwiki)]

## What "the LLM owns the wiki" means

Three concrete commitments distinguish the paradigm from a Notion/Obsidian workflow where humans edit:

1. **Agents write, humans read.** The wiki is rarely edited by hand; it is written and revised by an LLM operating on the raw sources. [source: [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)]
2. **A Lint step.** The Gist prescribes a health audit that checks for contradictions, stale assertions, and missing cross-references. [source: [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)]
3. **Filesystem is source of truth.** The wiki is plain Markdown, viewable in any tool (Obsidian, vim, GitHub), with no lock-in to a proprietary database or UI. [source: [lucasastorian/llmwiki](https://github.com/lucasastorian/llmwiki)]

## The mental model

Traditional RAG is **"every query is a fresh reading of the library."** LLM Wiki is **"we maintain a constantly-revised reading list, and you ask against that list."** [source: synthesis of [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) + [MindStudio comparison](https://www.mindstudio.ai/blog/llm-wiki-vs-rag-markdown-knowledge-base-comparison)]

The library is unchanged in both cases; what changes is whether **the agent does the reading at query time or did it beforehand**.

## See also

- [[workflow]] — the six-skill lifecycle that operationalises this paradigm
- [[implementations]] — concrete code that embodies these ideas
- [[empirical-evidence]] — does it actually work better than RAG?