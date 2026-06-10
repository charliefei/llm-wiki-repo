# Workflow: How the Six-Skill Lifecycle Operates

> The LLM Wiki paradigm is operationalised by a six-skill lifecycle. This page describes each skill, when to use it, and how the skills compose. The skill names follow the [kfchou/wiki-skills](https://github.com/kfchou/wiki-skills) convention, which is the most explicit enumeration in the implementations surveyed.

## The six skills

### 1. `wiki-init` — Bootstrap a topic

**Purpose.** Create the directory tree for a new research topic, scaffold `_index.md`, and write a README that states the thesis, scope, key variables, and falsification criteria.

**When.** Once per topic. Re-run only when re-scoping.

**Output.**
```
topics/<slug>/
├── README.md            # thesis + scope + falsification
├── inbox/               # new raw inputs land here
├── raw/                 # canonical sources (treated immutable)
├── wiki/                # compiled knowledge
│   └── _index.md        # wiki home page (required)
├── output/              # generated artifacts
├── inventory/           # optional structured indexes
└── datasets/            # optional structured data
```

[source: this repo's `AGENTS.md` and [kfchou/wiki-skills](https://github.com/kfchou/wiki-skills)]

### 2. `wiki-ingest` — Move inbox → raw, link to wiki

**Purpose.** Take a new raw input from `inbox/`, canonicalise it (convert PDF/HTML/tweet thread to Markdown), file it in `raw/` with a stable filename, and link it from the relevant wiki pages (or queue it for `wiki-update`).

**When.** Every time new material arrives — a paper, a tweet thread, a blog post, an interview.

**Constraints.**
- `raw/` files are immutable. Annotations belong in `wiki/`.
- Each ingested source gets an entry in `inventory/source-manifest.json`.

[source: synthesis of [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) and [kfchou/wiki-skills](https://github.com/kfchou/wiki-skills)]

### 3. `wiki-query` — Answer against the wiki

**Purpose.** Read `wiki/` pages, synthesise an answer. Only descend into `raw/` when the wiki has a gap (rare).

**When.** The user asks a question.

**Contrast with RAG.** A traditional RAG system reads `raw/` chunks and re-derives the answer on every query. A wiki-query reads the *compiled* wiki and answers from there. The wiki is the cache. [source: [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)]

**Side effect.** If the answer reveals a wiki gap, queue a `wiki-update` to fill it.

### 4. `wiki-lint` — Health audit

**Purpose.** Detect broken internal links, orphan pages, pages missing citations, and pages that haven't been re-verified against their sources in too long.

**When.** Before commits; on a schedule (e.g., weekly for active wikis).

**Implementation.** In this repo: `scripts/lint.py`. See [[implementations#lucasastorianllmwiki]] for the reference design.

[source: [Karpathy Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) — Lint step + this repo's `scripts/lint.py`]

### 5. `wiki-update` — Patch an existing page

**Purpose.** Edit a single wiki page: refresh stale claims, fold in new evidence from `raw/`, fix dead links, resolve contradictions surfaced by lint.

**When.** Lint flags an issue; a new `wiki-ingest` reveals new evidence; a `wiki-query` exposed a gap.

**Constraint.** Never edit `raw/` from this skill — that's read-only.

[source: [kfchou/wiki-skills](https://github.com/kfchou/wiki-skills)]

### 6. `wiki-audit` — Citation walk

**Purpose.** Walk every wiki page, trace every claim back to a `raw/` citation, log any claim that lacks a source. More thorough than `wiki-lint`: lint checks structural integrity, audit checks *epistemic* integrity.

**When.** Before publishing a derived report; quarterly for production wikis; after major `wiki-ingest` batches.

[source: [kfchou/wiki-skills](https://github.com/kfchou/wiki-skills)]

## How the skills compose

```
new source arrives
       │
       ▼
[wiki-ingest] ──► inbox/ ──► raw/ + source-manifest entry
                              │
                              ▼
                       [wiki-update] ──► wiki/<page>.md (revised)
                              │
                              ▼
                       [wiki-lint] ──► fixes needed?
                              │ yes
                              ▼
                       [wiki-update] loop

periodic:
  [wiki-lint]  ──► structural issues
  [wiki-audit] ──► missing citations

on user question:
  [wiki-query] ──► answer from wiki/, fall back to raw/ only if needed
```

## Multi-agent fan-out (large or contested topics)

When the topic is broad or politically contested, **a single agent reading everything sequentially is the bottleneck.** The [nvk/llm-wiki](https://github.com/nvk/llm-wiki) implementation documents a multi-agent pattern:

| Mode | Agents | Use when |
|------|--------|----------|
| **Standard** | 5 (academic, technical, applied, news, contrarian) | Default for any non-trivial topic |
| **`--deep`** | 8 (adds historical, adjacent-fields, data-stats) | Topic has strong interdisciplinary roots |
| **`--retardmax`** | 10 (max concurrency, no planning overhead) | Time-critical, low-stakes |
| **`--plan`** | 3–5 parallel research paths after decomposition | Question is large and decomposable |

**Anti-confirmation-bias iteration.** In a second pass, if the first round mostly surfaced supporting evidence for a contested claim, the agent *actively* searches for refuting evidence. Never write a wiki page that only cites supporting sources.

[source: [nvk/llm-wiki](https://github.com/nvk/llm-wiki) README]

## Thesis-driven filtering (avoiding wiki bloat)

Before ingesting a batch of sources, state:

- **Research question** (what we're trying to answer)
- **Key variables** (what would change the answer)
- **Falsifiable predictions** (what we'd expect to see if a hypothesis is true)
- **Falsification criteria** (what would prove the hypothesis wrong)

Reject sources that don't bear on a key variable. This prevents the wiki from growing into an unmaintainable archive.

[source: [nvk/llm-wiki](https://github.com/nvk/llm-wiki) — "Thesis-driven anti-redundancy filtering"]

## What this lifecycle is NOT

- **Not a content pipeline.** Each skill is interactive: the agent may ask the user for clarification, especially at `wiki-init` and on contested `wiki-update`s.
- **Not a cron job.** `wiki-lint` and `wiki-audit` can be scheduled, but the value skills (`wiki-ingest`, `wiki-update`) are event-driven by new information.
- **Not a substitute for source reading.** `wiki-query` reads the wiki, but the wiki was built by reading sources. If the underlying sources are wrong, the wiki is wrong — no amount of linting fixes that.

## See also

- [AGENTS.md § The six-skill lifecycle](../../AGENTS.md#the-six-skill-lifecycle)
- [[implementations]] — which projects implement which skills
- [[criticisms]] — where the lifecycle breaks down in practice