# Conformance audit: current repo vs Karpathy's LLM Wiki paradigm

> Audit compiled 2026-06-11.

## Executive summary

Verdict: **partially_conforms**. This repo is a high-quality, near-textbook self-dogfooding implementation of Karpathy's LLM Wiki paradigm — it has the canonical `topics/<slug>/` directory layout, a hub registry in [`wikis.json`](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) (mirrored in this repo at [`../../../wikis.json`](../../../wikis.json)), the six-skill lifecycle in [AGENTS.md](../../AGENTS.md), an executable Python lint script, and six agentskills.io-compatible skills under [`.claude/skills/`](../../.claude/skills). Its strongest sections are the *real* adoption of anti-confirmation-bias (see [[empirical-evidence]] for three refuted claims) and thesis-driven filtering (the README's five falsifiable variables). The most material gaps: both topics' `inbox/` directories are missing `.placeholder` files, the `flash-attention` topic's `wikis.json` stats are at risk of drift, and the hub's `stats` fields are hand-maintained. [source: synthesis from [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f), [AGENTS.md](../../AGENTS.md), and [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1)]

## Karpathy's paradigm, restated

In April 2026, Andrej Karpathy published [two tweets and a Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) proposing a personal knowledge base architecture where an LLM agent compiles raw sources into a persistent, cross-linked Markdown wiki (viewable in Obsidian) and **continuously maintains** it — rather than re-reading raw chunks on every query as traditional RAG does. The shift is: *knowledge is compiled once and kept fresh, instead of being re-derived on each query.* The three-layer architecture is `raw/` (immutable) + `wiki/` (LLM-owned) + a schema (CLAUDE.md/AGENTS.md); the two special files are `index.md` and `log.md`; the three core operations are Ingest, Query, and Lint. [source: [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)]

The repo's [AGENTS.md](../../AGENTS.md) is a concrete adaptation of this abstract idea — it adds the `topics/<slug>/` directory tree, a `wikis.json` hub registry, a six-skill lifecycle (`wiki-init`, `wiki-ingest`, `wiki-query`, `wiki-lint`, `wiki-update`, `wiki-audit`), and a deterministic Python lint script. The adaptation is faithful in spirit but adds several features Karpathy's Gist does not mention: multi-agent fan-out modes, a `wikis.json` hub registry, and skill packaging against the [agentskills.io](https://agentskills.io/specification) open standard. [source: synthesis of [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) and [AGENTS.md](../../AGENTS.md) lines 79-103]

## Principle-by-principle conformance

| Principle | Karpathy quote | Status | Evidence |
|-----------|----------------|--------|----------|
| Filesystem is the source of truth | "This is your source of truth." — gist § Raw sources | conformant | [AGENTS.md](../../AGENTS.md) line 13: "Filesystem is the source of truth. Everything else (search index, lint report, derived views) is rebuildable from the files." |
| Compile, don't retrieve | "The knowledge is compiled once and then *kept current*, not re-derived on every query." — gist § The core idea | conformant | [AGENTS.md](../../AGENTS.md) lines 53-55 declare the principle; [`.claude/skills/wiki-query/SKILL.md`](../../.claude/skills/wiki-query/SKILL.md) requires reading `wiki/` before `raw/`. |
| Raw is immutable; wiki is mutable | "These are immutable — the LLM reads from them but never modifies them." — gist § Architecture | conformant | [AGENTS.md](../../AGENTS.md) line 129 forbids in-place edits to `raw/`; the inventory holds a `synthesis` type distinct from `primary-*` sources. |
| Every claim cites a raw source | Implied by Architecture ("a document ... that tells the LLM how the wiki is structured ... workflows to follow when ingesting sources") | partial | [AGENTS.md](../../AGENTS.md) lines 61-63 and `scripts/lint.py` enforce citation regex; [[_index]] lines 18-27 cite inline. Baseline 8 ODD_CITATION warnings on informal commentary are documented and accepted. |
| Cross-link aggressively | "The cross-references are already there." — gist § The core idea | conformant | [AGENTS.md](../../AGENTS.md) lines 65-67 declare the principle; [[_index]] lines 9-14 are a wikilink table; [[implementations]] lines 114-117 build a dense bidirectional graph. |
| Lint is non-optional | "(Lint) Periodically, ask the LLM to health-check the wiki." — gist § Operations | conformant | `python scripts/lint.py` reports `0 errors, 8 warnings, 0 info` on the current tree; [AGENTS.md](../../AGENTS.md) lines 69-71 and lines 122 enforce a pre-commit gate. |
| Pages should be self-contained | No direct Gist statement; derived from Operations § Ingest ("A single source might touch 10-15 wiki pages") | partial | [AGENTS.md](../../AGENTS.md) lines 73-75 state the principle; `scripts/lint.py` checks `ORPHAN_PAGE` (backlinks) but not forward-link density per page. |
| Multi-agent patterns (Standard/Deep/Max/--plan) | NOT IN THE GIST — AGENTS.md adapter extension | partial | [AGENTS.md](../../AGENTS.md) lines 79-84 declare the four modes; [[_index]] line 47 records the deep-research workflow (5 angles, 20 sources, 95 candidate claims). No `wiki-research-*` command is implemented. |
| Anti-confirmation-bias | Closest in gist: Lint § "contradictions between pages, stale claims" | conformant | [AGENTS.md](../../AGENTS.md) line 86 declares the principle; [[criticisms]] is an entire page of counter-evidence; [[empirical-evidence]] line 80 marks three refuted claims with `do not cite`. |
| Thesis-driven filtering | NOT IN THE GIST — AGENTS.md adapter | conformant | [AGENTS.md](../../AGENTS.md) line 88 declares the principle; the [topic README](../README.md) lines 22-37 list five falsifiable variables (`V_advantage`, `V_cost`, `V_structural`, `V_maintenance`, `V_portability`) with explicit falsification criteria. |
| Multi-wiki hub (`wikis.json` registry) | NOT IN THE GIST — this is the AGENTS.md adapter's own contribution | conformant | [`wikis.json`](../../../wikis.json) lines 1-51 use `schema_version: 1` with two topics; `scripts/lint.py` lines 414-444 enforce four registry codes (`MISSING_HUB_REGISTRY`, `BAD_HUB_REGISTRY`, `REGISTERED_BUT_MISSING`, `UNREGISTERED_TOPIC`). |
| What it is NOT (not vector DB / not CMS / not notebook) | NOT IN THE GIST — AGENTS.md adapter | partial | [AGENTS.md](../../AGENTS.md) lines 105-109 state the three negations; both `topics/<slug>/inbox/` directories are missing the `.placeholder` file that the [wiki-init SKILL.md](../../.claude/skills/wiki-init/SKILL.md) line 41 mandates. |
| Skill packaging (agentskills.io) | NOT IN THE GIST — Claude Code adapter | conformant | Six skills under [`.claude/skills/`](../../.claude/skills) all pass `python scripts/validate-skills.py`; each has YAML frontmatter with `name` (kebab-case, 1-64 chars) and `description` (1-1024 chars). |

[source: principle table synthesised from the [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f), [AGENTS.md](../../AGENTS.md), [`scripts/lint.py`](../../../scripts/lint.py), and the verified pages of this wiki]

## Comparison with other implementations

**nvk/llm-wiki** ([github.com/nvk/llm-wiki](https://github.com/nvk/llm-wiki)) ships a real multi-agent orchestrator with twelve published commands (`/wiki:compile`, `/wiki:research`, `/wiki:thesis`, etc.) and executable Standard/Deep/Max/--plan fan-out scripts; this repo declares the same modes in [AGENTS.md](../../AGENTS.md) lines 79-84 but has no parallel-execution harness under [`.claude/`](../../.claude). The principled divergence is that nvk's lint is *agentic* (the agent judges itself), whereas this repo ships a deterministic Python `scripts/lint.py` that runs without an LLM in the loop — a position consistent with the gnu.support critique's concern that LLM-as-programmer is unreliable. [source: synthesis from [nvk/llm-wiki](https://github.com/nvk/llm-wiki) README and [gnu.support critique](https://gnu.support/articles/lack-of-thinking/Critique-of-LLM-Wiki-Tutorial-Limitations-and-Production-Readiness-124404.html)]

**kfchou/wiki-skills** ([github.com/kfchou/wiki-skills](https://github.com/kfchou/wiki-skills)) is the canonical source for the six-skill lifecycle naming (`wiki-init` through `wiki-audit`) that this repo adopts verbatim. Its distinguishing contribution is semantic tags on `[synthesis]` pages plus dated `lint-<date>.md` and `audit-<page>-<date>.md` reports that are themselves wiki pages — making the lint history re-readable. This repo, by contrast, puts structured evidence in [`inventory/source-manifest.json`](../inventory/source-manifest.json) (5 angles → 20 sources → 95 candidate claims → 22 verified → 17 used) and trusts the lint script's exit code rather than a re-readable report. The divergence is principled: kfchou optimises for re-enterability of the audit, this repo optimises for verifiable evidence provenance. [source: synthesis from [kfchou/wiki-skills](https://github.com/kfchou/wiki-skills) and this repo's [`inventory/source-manifest.json`](../inventory/source-manifest.json)]

**lucasastorian/llmwiki** ([github.com/lucasastorian/llmwiki](https://github.com/lucasastorian/llmwiki)) is the reference web app: Next.js + FastAPI + MCP server with seven tools (`guide`, `search`, `read`, `create`, `edit`, `append`, `delete`) and a hosted instance at [llmwiki.app](https://llmwiki.app). Its local-mode storage uses SQLite with FTS5 + porter stemming — explicitly *no* vector/embedding retrieval. This repo, by contrast, ships no SQLite and no MCP server, holding fast to "filesystem is the source of truth" with no derived index beyond what `git diff` produces. The divergence is principled: lucasastorian offers a usable product, this repo offers a transparent mechanism. [source: synthesis from [lucasastorian/llmwiki](https://github.com/lucasastorian/llmwiki) README and [[implementations#lucasastorianllmwiki]]]

**praneybehl/llm-wiki-plugin** ([github.com/praneybehl/llm-wiki-plugin](https://github.com/praneybehl/llm-wiki-plugin)) introduces a typed graph (`ontology.yaml` + `graph.sqlite`), `str_replace` surgical edits, and explicit scaling thresholds in a playbook. This repo uses `wikis.json` + `source-manifest.json` as plain-text registries and never edits by string replacement. The divergence is *not* principled: praneybehl's typed graph is a legitimate optimisation for very large wikis, and this repo has not yet needed it. The repo should expect to converge toward some form of typed claims as the topic graph grows. [source: synthesis from [praneybehl/llm-wiki-plugin](https://github.com/praneybehl/llm-wiki-plugin) and the structural claims in this repo's [AGENTS.md](../../AGENTS.md)]

## Self-dogfooding consistency check

The repo's `topics/llm-wiki-paradigm/` subwiki is highly consistent with its own rules. (1) The [[_index]] line 18 cites the [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) and line 24 cites [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1), and both URLs appear in [`inventory/source-manifest.json`](../inventory/source-manifest.json). (2) [[implementations]] lines 9-13 list five GitHub projects whose URLs are all registered as `implementation` type. (3) The "22 verified / 3 refuted" claim at [[_index]] line 41 matches the refuted markers at [[implementations]] lines 97 and 103 plus [[empirical-evidence]] line 80. (4) The `wikis.json` `stats` (20 raw sources, 7 wiki pages) match the on-disk counts. The one minor inconsistency is [[_index]] line 42, which still reads "Last lint: not yet run — see `scripts/lint.py`" while the actual lint output is `0 errors, 8 warnings, 0 info` — a wiki that has not been self-updated. [source: raw/00-research-report.md § self-dogfooding consistency]

## Prioritized gaps

**P0 — must fix before claiming "self-dogfooding example" status:**

- Both `topics/llm-wiki-paradigm/inbox/` and `topics/flash-attention/inbox/` are missing `.placeholder` files, violating the [wiki-init SKILL.md](../../.claude/skills/wiki-init/SKILL.md) line 41 template and [CLAUDE.md](../../CLAUDE.md) line 10's "Inbox must contain `.placeholder`" rule. (Evidence: [`wiki-init/SKILL.md:41`](../../.claude/skills/wiki-init/SKILL.md), [CLAUDE.md:10](../../CLAUDE.md))
- [[_index]] line 42 still reads "Last lint: not yet run" while the actual `scripts/lint.py` output is `0 errors, 8 warnings, 0 info` — a self-referential error in a self-dogfooding wiki. (Evidence: [[_index]] line 42 vs [CLAUDE.md:7](../../CLAUDE.md))

**P1 — should fix before scaling the repo:**

- The `flash-attention` topic has `raw_sources: 1` in [`wikis.json`](../../../wikis.json) line 44 yet the topic's `_index.md` lines 23-25 discuss v1/v2/v3 generations; v2/v3 claims have no `raw/` source. CLAUDE.md line 13 already flags this as a known drift point. (Evidence: [`wikis.json:44`](../../../wikis.json), [CLAUDE.md:13](../../CLAUDE.md))
- [`wikis.json`](../../../wikis.json) `stats.{raw_sources, wiki_pages, verified_claims, refuted_claims}` are hand-maintained; no pre-commit check compares them to disk. (Evidence: [CLAUDE.md:13](../../CLAUDE.md))
- The 22 wiki claims in this subwiki ultimately trace to one `synthesis` raw source (`raw/00-research-report.md`) plus four `primary-*` sources; this is Mehul Gupta's "lost source fidelity" critique in microcosm. (Evidence: [`inventory/source-manifest.json:6-15`](../inventory/source-manifest.json))
- [AGENTS.md](../../AGENTS.md) lines 79-84 declare Standard/Deep/Max/--plan modes but no [`wiki-research-*`](../../.claude/skills) command exists to execute the fan-out; the deep-research record at [[_index]] line 47 is from a one-off, not a reusable skill.

**P2 — worth tracking, not blocking:**

- No longitudinal drift measurement tool exists; [[criticisms]] lines 33-40 and [[future-directions]] lines 7-18 both flag this as the most important empirical gap. (Evidence: [[criticisms]], [[future-directions]])
- `scripts/lint.py` emits Windows backslash paths in its report (e.g. `topics\\llm-wiki-paradigm\\wiki\\criticisms.md`) while [AGENTS.md](../../AGENTS.md) line 124 says "forward slashes work in this bash shell" — a cosmetic inconsistency.
- No wiki page has a `human_reviewed_at` or `human_rebuttal` field; the [[criticisms]] page is wholly agent-synthesised, which qaadika's [towardsai.net piece](https://towardsai.net/p/machine-learning/the-llm-wiki-trend-has-a-retention-problem-nobody-mentions) explicitly criticises.

> **Known gap (2026-06-11):** The verdict `partially_conforms` is itself a synthesis judgment by the auditor, not a numeric score derivable from the lint script. The eight P0/P1/P2 priorities above are ordered by the auditor's reading of [[implementations]] and [[criticisms]]; another auditor might re-rank them.

## Sources

### Karpathy

- [Karpathy LLM Wiki Gist (April 2026)](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) — the canonical idea file
- [Karpathy original LLM Wiki tweet (2026-04-02)](https://x.com/karpathy/status/2039805659525644595) — first public framing
- [Karpathy follow-up tweet (2026-04-04)](https://x.com/karpathy/status/2040470801506541998) — idea-not-code positioning
- [Agentpedia summary of the Gist](https://agentpedia.codes/blog/karpathy-llm-wiki-idea-file)

### Implementations

- [lucasastorian/llmwiki](https://github.com/lucasastorian/llmwiki) — reference web app, Next.js + FastAPI + MCP, SQLite FTS5
- [nvk/llm-wiki](https://github.com/nvk/llm-wiki) — agent-neutral multi-runtime, 5/8/10 fan-out modes
- [kfchou/wiki-skills](https://github.com/kfchou/wiki-skills) — six-skill lifecycle origin
- [praneybehl/llm-wiki-plugin](https://github.com/praneybehl/llm-wiki-plugin) — typed graph + str_replace edits
- [MehmetGoekce/llm-wiki](https://github.com/MehmetGoekce/llm-wiki) — L1/L2 chat-context cache variant
- [nashsu/llm_wiki](https://github.com/nashsu/llm_wiki) — cross-platform desktop app
- [Astro-Han/karpathy-llm-wiki](https://github.com/Astro-Han/karpathy-llm-wiki) — community implementation

### Community

- [arXiv 2605.18490v1](https://arxiv.org/html/2605.18490v1) — the preregistered Wiki vs RAG study
- [Jonadas Techio — Beyond Karpathy's LLM Wiki](https://www.jonadas.com/writing/essays/beyond-karpathys-llm-wiki) — cognitive governance essay
- [Nate's Newsletter — Your AI re-derives everything](https://natesnewsletter.substack.com/p/your-ai-re-derives-everything-it) — write-time error compounding
- [gnu.support critique](https://gnu.support/articles/lack-of-thinking/Critique-of-LLM-Wiki-Tutorial-Limitations-and-Production-Readiness-124404.html) — production readiness
- [towardsai.net — The LLM Wiki trend has a retention problem](https://towardsai.net/p/machine-learning/the-llm-wiki-trend-has-a-retention-problem-nobody-mentions) — Mayank Bohra's personal-understanding critique
- [Medium — Karpathy's LLM Wiki is a bad idea](https://medium.com/data-science-in-your-pocket/andrej-karpathys-llm-wiki-is-a-bad-idea-8c7e8953c618) — error compounding
- [VentureBeat — Karpathy shares LLM knowledge base architecture](https://venturebeat.com/data/karpathy-shares-llm-knowledge-base-architecture-that-bypasses-rag-with-an)
- [Daily Dose of DS — The next step after Karpathy's wiki](https://blog.dailydoseofds.com/p/the-next-step-after-karpathys-wiki) — operational-data applicability
- [Hacker News discussion thread](https://news.ycombinator.com/item?id=47640875) — RAG-bypass debate
