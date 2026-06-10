# Criticisms: Where the Paradigm is Contested

> The LLM Wiki paradigm has been received enthusiastically, but serious critiques exist. This page separates **limitations the paradigm itself admits** (cost, drift, scope) from **critiques the community has raised** (production readiness, fragmentation, hidden assumptions).

## Cost: 21× is real

The most concrete limitation comes from the [preregistered study](https://arxiv.org/html/2605.18490v1): every query against a wiki costs roughly **21× more tokens** than the equivalent vector-RAG query (1.65M vs 78K). [source: [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1)]

For personal use this is fine — humans ask tens of questions per day, not thousands. For any product serving many users or running automated agents, the cost premium is **the** blocker.

**Mitigations that have been proposed (none validated yet):**
- Smaller, cheaper wiki compilers (e.g., local models per [nvk/llm-wiki's Pi-mode](https://github.com/nvk/llm-wiki))
- Incremental wiki compilation (only update pages whose sources changed)
- Wiki summarisation layers (coarse-grained first, descend only on demand)

[source: synthesis from [Towards AI](https://pub.towardsai.net/andrej-karpathy-killed-rag-or-did-he-the-llm-wiki-pattern-7824d876e790) and [Epsilla blog](https://www.epsilla.com/blogs/llm-wiki-kills-rag-karpathy-enterprise-semantic-graph)]

## Decomp-RAG: is the wiki structure actually doing the work?

The Decomp-RAG ablation (see [[empirical-evidence#the-ablation-that-changes-the-interpretation-decomp-rag]]) recovered ~88% of Wiki's advantage at ~3.4× lower cost. This is the single most damaging finding for the paradigm: it suggests **the wiki structure may not be the active ingredient** — query decomposition is.

The counter-evidence is the **citation support rate**: Wiki 40.2% vs Decomp-RAG 19.2% — Wiki's persistent, compiled structure enables far better source grounding than any retrieve-time technique. So the wiki *does* add something; the question is whether that something is worth the 6× cost premium over Decomp-RAG.

[source: [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1)]

## Wiki drift: nobody has measured it

The paradigm's value depends on the wiki *staying correct*. But:

- There is **no longitudinal study** measuring how wiki quality evolves over months of agent maintenance.
- The LLM-judge-based study ran over weeks, not months.
- LLM agents can confidently introduce subtle errors (citation drift, link rot, false synthesis) that are not caught by structural lint.

[source: gap analysis from [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1) — limitations]

## Community critique: production readiness

The [gnu.support critique](https://gnu.support/articles/lack-of-thinking/Critique-of-LLM-Wiki-Tutorial-Limitations-and-Production-Readiness-124404.html) makes the case that **the implementations are not production-ready**:

> "Current implementations are a hacky collection of scripts — there is no standardised input/output format, no integration with existing knowledge tools, no security model for private material."

[source: [gnu.support critique](https://gnu.support/articles/lack-of-thinking/Critique-of-LLM-Wiki-Tutorial-Limitations-and-Production-Readiness-124404.html)]

Specifically:

1. **No standard format.** Each project invents its own `wiki-lint` rules, citation syntax, and skill naming. Cross-project portability is weak.
2. **No integration with existing tools.** Obsidian and Notion integration is read-only in most implementations; Logseq support is essentially absent.
3. **No security model.** Sensitive source material (private chats, internal docs) flows through cloud LLM providers with no audit trail.
4. **No collaboration model.** Wikis are personal. Multi-user editing has not been designed.
5. **No notion of permissions.** All-or-nothing access to the wiki.

[source: [gnu.support critique](https://gnu.support/articles/lack-of-thinking/Critique-of-LLM-Wiki-Tutorial-Limitations-and-Production-Readiness-124404.html)]

## The "Karpathy killed RAG" framing is wrong

Several media outlets framed the paradigm as "RAG is dead." [Towards AI's rebuttal](https://pub.towardsai.net/andrej-karpathy-killed-rag-or-did-he-the-llm-wiki-pattern-7824d876e790) is explicit:

> "Karpathy didn't kill RAG. He proposed a *complementary* approach for personal knowledge management. For production systems serving many users on large corpora, RAG remains the only viable option."

[source: [Towards AI](https://pub.towardsai.net/andrej-karpathy-killed-rag-or-did-he-the-llm-wiki-pattern-7824d876e790)]

The correct framing: **Wiki is for the personal knowledge loop; RAG is for the production question-answering loop.** They solve different problems.

## The "everything is wiki" temptation

A subtler risk: once the paradigm is adopted, the temptation is to wiki *everything*. But:

- Not all knowledge needs persistent structure. Frequently-changing operational data belongs in a database, not a wiki.
- Not all sources deserve wiki pages. Sources that bear on no key variable should be filtered out (thesis-driven filtering, see [[workflow#thesis-driven-filtering-avoiding-wiki-bloat]]).
- Wiki bloat is a real failure mode: pages accumulate, cross-links tangle, lint becomes unmanageable.

[source: synthesis of [nvk/llm-wiki](https://github.com/nvk/llm-wiki) thesis-driven filtering and survey of community discussion]

## Implementation fragmentation

Five+ implementations diverging in <2 months is both a sign of vitality *and* a problem:

- Skills aren't portable across implementations (`wiki-lint` means different things in [kfchou](https://github.com/kfchou/wiki-skills) vs [nvk](https://github.com/nvk/llm-wiki)).
- Citation syntax differs project to project.
- The hub/wikis.json registry is only in some projects.

[source: cross-comparison of project READMEs]

A consolidation event (either Karpathy publishing a reference implementation, or one implementation winning by network effects) would help.

## See also

- [[empirical-evidence]] — the data behind these critiques
- [[future-directions]] — what would address them
- [[overview]] — the conceptual frame being critiqued