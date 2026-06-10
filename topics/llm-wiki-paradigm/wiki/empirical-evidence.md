# Empirical Evidence: What the Studies Show

> **As of June 2026 there is exactly one preregistered empirical study comparing LLM Wiki to traditional RAG: arXiv 2605.18490v1.** This page summarises its findings, the design, and — critically — what the evidence does *not* support.

## The study

**arXiv 2605.18490v1** — a preregistered comparison of LLM Wiki vs single-pass vector RAG across cross-paper synthesis tasks.

**Design.**
- 24 academic papers as the corpus
- 13 research questions spanning 4 subtask types (T3-mia, T3-rwd, T4-cross-domain, T4-eelgrass)
- LLM-judge scoring on a fixed rubric
- Pre-registered outcomes: synthesis quality, structure quality, citation support rate

[source: [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1)]

## Headline finding: Wiki wins on synthesis, loses on cost

| Metric | Wiki | RAG | Δ |
|--------|------|-----|---|
| Synthesis quality (judge mean) | — | — | **+6.625 in Wiki's favour** |
| Fully-supported claims | **40.2%** | 18.9% | +21.3 pp |
| Unsupported claims | **6.2%** | 34.1% | −27.9 pp |
| Tokens per query | 1,651,357 | 78,093 | **~21× more for Wiki** |

[source: [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1) — synthesis table]

## Subtask-level breakdown

| Subtask | Wiki advantage (judge mean) |
|---------|----------------------------|
| T3-mia | +7.5 |
| T3-rwd | +3.0 |
| T4-cross-domain | +7.0 |
| T4-eelgrass | +9.0 |

Structure integrity advantage was +1.625 — **below the preregistered threshold of +2.0**, so it is classified as "weak support."

[source: [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1)]

## The ablation that changes the interpretation: Decomp-RAG

The study includes a third condition: **Decomposition RAG** — a variant that decomposes the query into sub-questions *before* retrieval, but uses the same vector index as baseline RAG.

| Metric | Wiki | Decomp-RAG | RAG |
|--------|------|------------|-----|
| Inter-paper mapping (judge mean) | **+6.25** | +0.75 | 0 (baseline) |
| Fully-supported claims | **40.2%** | 19.2% | 18.9% |
| Tokens per query | 1,651,357 | ~485k | 78,093 |

**The interpretation.** Decomp-RAG recovers ~**88%** of Wiki's synthesis advantage at ~**3.4× lower cost**. On the citation support dimension, Decomp-RAG is indistinguishable from baseline RAG — *neither* matches Wiki's 40.2% support rate.

[source: [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1)]

## What this means for the paradigm

Two readings are possible:

1. **Wiki structure is the active ingredient.** Wiki uniquely enables cross-page linking and persistent structure, which Decomp-RAG cannot replicate.
2. **Decomposition is the active ingredient.** Most of Wiki's synthesis advantage is actually the benefit of *thinking through the question* before retrieval. The wiki structure adds modest marginal value beyond that.

The citation-support gap (40.2% vs 19.2%) is the **strongest evidence for reading 1**: Wiki's persistent compiled structure enables much better source-grounding than any retrieve-time approach.

But the cost gap (21×) is real, and the corpus was small (24 papers). See [[criticisms#study-limitations]].

## Important caveats

- **Small corpus.** 24 papers fit easily in a context window. The 21× cost multiplier would shrink in real-world corpora where RAG must retrieve more aggressively.
- **Single study.** No replication yet. No other preregistered comparison exists.
- **Single model family.** The LLM judge and the wiki compiler were both from one provider. Provider-specific effects cannot be ruled out.
- **Short timescale.** Maintenance quality over months was not measured.
- **Unrefereed.** Not yet through peer review as of survey date.

[source: [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1) — limitations section + author statements]

## Refuted claim from the paper

A widely-shared reading of the paper claimed it documented a specific tool set: `list_pages`, `read_page`, `submit_answer` for the wiki condition. **This claim did not survive verification** (only 1 of 3 judges confirmed). The actual tool surface in the study is not described in the terms of that summary. Do not cite it.

[source: refuted during this wiki's compilation]

## Where the empirical record is *silent*

- **No measurement of wiki drift over time.** Does quality degrade after 3 months of agent maintenance?
- **No measurement of human-edit value.** Do human corrections to wiki pages yield better downstream answers than leaving the wiki untouched?
- **No comparison to fine-tuning.** Could the same gain come from fine-tuning the model on the corpus, without maintaining a wiki?
- **No measurement of large-corpus behaviour.** The 24-paper setup is unrepresentative of a real research workflow.

[source: gap analysis from [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1) and [gnu.support critique](https://gnu.support/articles/lack-of-thinking/Critique-of-LLM-Wiki-Tutorial-Limitations-and-Production-Readiness-124404.html)]

## See also

- [[criticisms]] — broader limitations beyond the study
- [[future-directions]] — what experiments would close the gaps
- [[overview]] — the conceptual shift the study is testing