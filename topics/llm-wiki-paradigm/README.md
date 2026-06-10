# Topic: Karpathy's LLM Wiki Knowledge Base Paradigm

## Thesis

**What is Andrej Karpathy's LLM Wiki paradigm, how does it differ from traditional RAG, what does the evidence say, and what implementations exist?**

## Scope

**In scope:**
- Karpathy's original proposal (April 2026 tweets + Gist)
- Architectural comparison: Wiki vs vector RAG vs decomposition RAG
- Empirical evidence (the preregistered arXiv study 2605.18490v1)
- Open-source implementation landscape (5+ projects)
- Community reaction, criticism, and open problems
- Future directions

**Out of scope:**
- General RAG tutorials (we treat RAG as a known baseline)
- Non-wiki knowledge base paradigms (Notion, Logseq, Roam workflows without an LLM agent)
- Code-document generation tools like DeepWiki (these generate "what the code does"; LLM Wiki generates "what the project knows")

## Key variables (the things we want to be able to falsify)

| Variable | Falsifiable prediction |
|----------|------------------------|
| `V_advantage` | Wiki produces measurably better answers than vector RAG on synthesis tasks |
| `V_cost` | Wiki's quality advantage costs >5× more tokens per query |
| `V_structural` | The advantage comes from wiki *structure*, not from query *decomposition* |
| `V_maintenance` | Wiki quality does not collapse over months of agent maintenance |
| `V_portability` | The Gist's idea transfers to multiple agent runtimes without modification |

## Falsification criteria

- If `V_advantage` is not significant in a preregistered study → the paradigm has no empirical basis.
- If `V_cost` is >50× and the corpus is large → not viable at scale.
- If `V_structural` is false (Decomp-RAG closes the gap) → the wiki structure is not the active ingredient.
- If `V_portability` is false → implementations diverge into incompatible forks.

## Current state

22 verified claims / 3 refuted claims → see [`wiki/_index.md`](wiki/_index.md).