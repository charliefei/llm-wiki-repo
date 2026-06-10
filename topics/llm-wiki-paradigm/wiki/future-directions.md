# Future Directions: Open Questions and Likely Trajectories

> The LLM Wiki paradigm is younger than 60 days old as of this writing. The trajectory is unclear — but several concrete research, product, and engineering questions are worth naming.

## Research questions that would actually move the field

### 1. The longitudinal drift study

The single most important empirical gap. A study that:

- Maintains a real wiki for 3–6 months with real sources arriving continuously
- Measures quality (LLM-judge + human spot-check) at t=0, t=1mo, t=3mo, t=6mo
- Tracks which failure modes emerge (citation drift, contradiction accumulation, stale summarisation)
- Compares different maintenance cadences (event-driven vs scheduled)

Would resolve whether the paradigm is viable for sustained use or only for short research projects.

[source: gap analysis from [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1)]

### 2. Wiki vs Decomp-RAG vs fine-tuning vs hybrid

A four-arm study with:

| Arm | Description | Cost | Quality |
|-----|-------------|------|---------|
| Wiki | Karpathy paradigm | High | Best (so far) |
| Decomp-RAG | Decompose query, then retrieve | Medium | ~88% of Wiki's advantage |
| Fine-tuned RAG | Fine-tune the model on the corpus, then RAG | High upfront, low per-query | Unknown |
| **Hybrid** | Wiki for personal use + RAG for production | Variable | Unknown |

[source: speculative, based on gaps in [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1)]

### 3. Large-corpus validation

The 24-paper study fits in a context window. A study using a 10,000+ document corpus would test whether the cost advantage of RAG scales, and whether Wiki's quality advantage persists.

### 4. Multi-model replicability

The preregistered study used one model family. Replication across Claude / GPT / Gemini / local open-weight models would establish whether results are model-specific.

## Product directions

Karpathy's closing remark — *"I think there is room here for an incredible new product instead of a hacky collection of scripts"* — is a deliberate signal. [source: [Karpathy 2026-04-02 tweet](https://x.com/karpathy/status/2039805659525644595)]

Likely product categories that haven't been built yet:

1. **Hosted LLM Wiki as a service.** [llmwiki.app](https://llmwiki.app) exists; a deeper SaaS with collaboration, permissions, and audit trails doesn't.
2. **Obsidian plugin with agent backend.** The wiki side is solved; the agent-side UX (when does the agent rewrite a page? when does it ask the user?) is not.
3. **Wiki-for-teams.** Personal wikis work; team wikis with merge semantics, conflict resolution, and review workflows don't exist.
4. **Vertical wikis.** A wiki specifically tuned for legal research, medical literature, code archaeology, etc. — with domain-specific lint rules.
5. **Wiki + RAG hybrid product.** A single product that uses RAG for high-volume queries and Wiki for deep dives.

[source: synthesis from [Epsilla](https://www.epsilla.com/blogs/llm-wiki-kills-rag-karpathy-enterprise-semantic-graph) and [Atlan](https://atlan.com/know/llm-wiki-vs-rag-knowledge-base)]

## Engineering directions

### 1. Standardisation

The lack of a standard format is the biggest engineering blocker. Candidates:

- A shared `wikis.json` schema (this repo proposes one; see [`wikis.json`](../../../wikis.json))
- A shared citation syntax (e.g. `[Source Name](https://url)` or `[source: raw/00-research-report.md]`) — both forms are accepted by this repo's linter
- A shared skill-naming convention (the `wiki-*` prefix from [kfchou](https://github.com/kfchou/wiki-skills) is gaining traction)
- A shared lint output format (SARIF? custom JSON?)

[Cross-comparison of project implementations](https://github.com/nvk/llm-wiki)

### 2. Drift-resistant wiki structures

Current wiki pages are flat Markdown. Ideas that could improve resilience:

- **Versioned claims.** Each claim gets a `last_verified_at` timestamp and a `source_hash`. Lint flags claims whose sources have changed.
- **Structured claim extraction.** Instead of free-form Markdown, claims live in a typed schema (`{subject, predicate, object, citation, confidence}`) with the Markdown rendered from the schema.
- **Contradiction-detection passes.** A `wiki-audit` step that compares new claims against existing claims and flags conflicts.

[source: speculative synthesis from [karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) and survey of community proposals]

### 3. Multi-modal wikis

All current implementations are text-only. The wiki paradigm should extend to:

- Images (compiled diagrams, annotated screenshots)
- Audio (transcribed + indexed podcast archives)
- Video (key-frame extracted with citations)
- Code (compiled architecture diagrams with citations to commits)

[source: [aimaker.substack.com](https://aimaker.substack.com/p/llm-wiki-obsidian-knowledge-base-andrej-karphaty) — speculative]

### 4. Privacy and provenance

A serious product needs:

- Per-source access controls
- Full audit trail (which agent changed which page when, why)
- Local-only mode for sensitive corpora
- Encrypted-at-rest wiki stores

[source: [gnu.support critique](https://gnu.support/articles/lack-of-thinking/Critique-of-LLM-Wiki-Tutorial-Limitations-and-Production-Readiness-124404.html)]

## What I (this wiki's compiler) would bet on

If forced to predict the 12-month trajectory:

- **Consolidation**: 2–3 of the 5 implementations merge or one clearly wins. Most likely winner: [nvk/llm-wiki](https://github.com/nvk/llm-wiki), because of portability.
- **A reference paper** with replication across models and corpora.
- **A product launch** — possibly by Karpathy himself, possibly by an existing knowledge-management company.
- **The Decomp-RAG finding generalises** — and Wiki becomes the "deep dive" mode of a hybrid system, not the default.

[source: speculative, this wiki's compiler's inference]

## See also

- [[criticisms]] — what the field needs to address
- [[empirical-evidence]] — the studies that should be replicated
- [[implementations]] — the projects most likely to converge