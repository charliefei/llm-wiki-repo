# llm-wiki-repo

**English** · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md)（暂未提供）

A **living implementation** of Andrej Karpathy's [LLM Wiki knowledge base paradigm](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f), applied to the very research that surfaced the paradigm.

This repo is simultaneously:

1. **A reference implementation** of the paradigm — showing how to structure an LLM Wiki per Karpathy's idea file
2. **A working wiki** — [`topics/llm-wiki-paradigm/`](topics/llm-wiki-paradigm/) is a compiled, cross-linked, citation-checked knowledge base about the LLM Wiki paradigm itself
3. **A portable agent spec** — [`AGENTS.md`](AGENTS.md) and the six `.claude/skills/wiki-*/SKILL.md` files conform to the [agentskills.io open standard](https://agentskills.io/specification), so any compatible agent (Claude Code, OpenAI Codex, OpenCode, Goose, Cursor, …) can operate on this wiki out of the box

---

## Quickstart (30 seconds)

```bash
# 1. Lint the wiki — should report PASS with zero errors
python scripts/lint.py

# 2. Validate the skills against the agentskills.io spec — should report OK
python scripts/validate-skills.py
```

Expected output from `lint.py`:

```
PASS  0 errors, 8 warnings, 0 info
```

The 8 warnings are advisory (`ODD_CITATION`) for places where informal commentary was wrapped in `[source: ...]` brackets instead of being replaced with proper citations. The wiki itself is structurally and epistemically clean.

---

## The paradigm in one paragraph

Traditional RAG re-reads raw chunks on every query. **LLM Wiki inverts that**: an LLM agent **compiles** raw sources into structured, cross-linked Markdown pages once, then **continuously maintains** that compilation. A query reads the compiled wiki, not the original chunks. The wiki is the cache; raw sources are the cold storage. [Why this matters →](topics/llm-wiki-paradigm/wiki/overview.md)

---

## Directory layout

```
llm-wiki-repo/
├── AGENTS.md                                 ← portable spec for any LLM agent
├── README.md                                 ← this file
├── wikis.json                                ← hub registry of all topics
│
├── llm-wiki-research-report.md               ← original raw research report (preserved at root)
├── llm-wiki-research-report.html             ← HTML rendering of the same
│
├── topics/                                   ← one subdirectory per research topic
│   └── llm-wiki-paradigm/                    ← demo topic
│       ├── README.md                         ← thesis + scope + falsification criteria
│       ├── inbox/.placeholder                ← new raw inputs land here
│       ├── raw/                              ← canonicalised sources (immutable)
│       │   ├── .gitkeep
│       │   └── 00-research-report.md
│       ├── wiki/                             ← compiled knowledge (THE WIKI)
│       │   ├── _index.md                     ← wiki home page
│       │   ├── overview.md
│       │   ├── workflow.md
│       │   ├── implementations.md
│       │   ├── empirical-evidence.md
│       │   ├── criticisms.md
│       │   └── future-directions.md
│       ├── inventory/
│       │   └── source-manifest.json          ← every raw source, with URL + claim count
│       └── output/.gitkeep                   ← generated artifacts (reports, exports)
│
├── scripts/
│   ├── lint.py                               ← wiki health auditor (the "Lint" step)
│   ├── validate-skills.py                    ← agentskills.io spec validator
│   └── README.md                             ← CLI reference
│
└── .claude/                                  ← Claude Code config (agent-neutral, ignore for non-Claude)
    ├── settings.json
    ├── settings.local.json
    └── skills/                               ← six skills, one directory each (agentskills.io format)
        ├── wiki-init/SKILL.md
        ├── wiki-ingest/SKILL.md
        ├── wiki-query/SKILL.md
        ├── wiki-lint/SKILL.md
        ├── wiki-update/SKILL.md
        └── wiki-audit/SKILL.md
```

---

## Onboarding guide (for newcomers)

> This section is for people who **don't need to understand the internals — they just want to use this thing to maintain a knowledge base**. If your role is "researcher / writer / PM", start here. The [Usage guide](#usage-guide) below is the command-level reference for engineers — read this section first, look there for commands.

### Mental model: treat the wiki as a small research library

Get the four directories straight and you've got 80% of the workflow:

| Directory | Analogy | You and the agent |
|---|---|---|
| `inbox/` | Inbox / desk pile | **You** drop things here (papers, URLs, notes, PDFs) |
| `raw/` | Bookshelf / archive cabinet (immutable) | **The agent** canonicalises inbox items into here |
| `wiki/` | Your research notebook | **The agent** continuously writes and revises; you mostly just read |
| `wikis.json` | Library catalogue card | Tracks how many "notebooks" (topics) live in the hub |

**Key realisation**: 90% of the time you're doing one of two things — **dropping files into `inbox/`**, or **asking the agent a question**. `raw/` and `wiki/` are the agent's workbench; you generally don't touch them by hand.

### 10-minute first run

#### Step 1: confirm the environment (~1 min)

From the repo root:

```bash
python scripts/lint.py
```

Look for `PASS  0 errors, 8 warnings, 0 info`. Those 8 warnings are known "expected" warnings — **don't try to fix them** (see [FAQ Q8](#faq) below).

> Not seeing `PASS`? Check three things: ① Python ≥3.8 (`python --version`); ② you're in the repo root; ③ path spelled correctly. On Windows the interpreter is `python`, not `python3`.

#### Step 2: tour a finished example topic (~2 min)

Open [`topics/llm-wiki-paradigm/wiki/_index.md`](topics/llm-wiki-paradigm/wiki/_index.md). This is what a **compiled** wiki looks like — every topic you build will eventually look like this.

Notice three things:
1. `_index.md` is the home page and lists every wiki page in the topic
2. Each page is organised around one specific question
3. Every non-trivial claim has a `[source: …]` citation

#### Step 3: ask the agent a wiki question (~5 min)

Open Claude Code (or any [agentskills.io](https://agentskills.io)-compatible agent) and say:

> "Use wiki-query to answer: what's the biggest difference between the LLM Wiki paradigm and traditional RAG?"

The agent reads the relevant pages under `topics/llm-wiki-paradigm/wiki/` and answers with citations. **You don't need to read any source document yourself** — that's the entire point of the system.

If you got through those three steps, the system works for you. The real workflow is below.

---

### Four typical daily scenarios

> 95% of the time you're doing one of these four things. Each lists: **what to say to the agent → what the agent will do → what you need to verify**.

#### 🟢 Scenario A: open a new research topic

**Use case**: you want to systematically research "AI agent evaluation methods".

**Tell the agent**:

> "Create a new topic on 'AI agent evaluation methods', slug `agent-eval`. Research question: what are the mainstream methods for evaluating LLM agents today, and what are their failure modes?"

**What the agent does**:
1. Creates the full `topics/agent-eval/` directory tree (`inbox/`, `raw/`, `wiki/`, `inventory/`, `output/`)
2. Writes a `README.md` with thesis, key variables, falsification criteria
3. Scaffolds `wiki/_index.md` as a placeholder home page
4. Adds the topic to `wikis.json`
5. Creates `inbox/.placeholder` (**required**, otherwise lint complains about an empty inbox)
6. Runs lint to confirm

**What you verify**:
- ✅ `topics/agent-eval/README.md` accurately captures the research question (if not, edit the README directly)
- ✅ `wikis.json` has a new entry with `slug: "agent-eval"`
- ✅ `python scripts/lint.py` still says `PASS`
- ✅ `topics/agent-eval/inbox/.placeholder` exists

#### 🟢 Scenario B: add a new source to the wiki

**Use case**: you've downloaded a paper on agent evaluation and want its findings folded into the wiki.

**Step 1**: drop the source into the inbox. Any form works:

```bash
# PDF
cp ~/Downloads/agent-eval-survey-2026.pdf topics/agent-eval/inbox/

# Plain-text notes (just write them)
echo "Read X paper from ICLR 2026, found ..." > topics/agent-eval/inbox/my-notes.md

# Just a URL — save it as a text file
echo "https://arxiv.org/abs/2605.18490" > topics/agent-eval/inbox/url-2605-18490.txt
```

**Step 2**: tell the agent:

> "Use wiki-ingest to process everything in `topics/agent-eval/inbox/`"

**What the agent does**:
1. Canonicalises each inbox file into Markdown and archives it to `raw/<NN>-<slug>.md`
2. Appends metadata to `inventory/source-manifest.json`
3. Decides which existing wiki pages the new claims belong to (or queues a new page)
4. Appends cited claims to those pages
5. Empties the inbox of processed files (keeps `.placeholder`)
6. Runs lint on the affected pages

**What you verify**:
- ✅ `inbox/` is empty (except `.placeholder`)
- ✅ `raw/` has new `.md` files
- ✅ Some wiki pages have grown, and every new claim has a citation

> 💡 **Contested-topic tip**: if the new source touches a contested topic (e.g. the merits of some method), explicitly tell the agent "also surface any counter-evidence in the wiki". Otherwise the wiki easily develops confirmation bias — this is a hard requirement in [AGENTS.md](AGENTS.md).

#### 🟢 Scenario C: find an answer in the wiki

**Use case**: you want to know something you researched before.

**Tell the agent**:

> "What does the wiki say about the reliability of LLM-as-judge?"

Or more explicitly:

> "Use wiki-query to answer: what are the main reliability problems with LLM-as-judge?"

**What the agent does**:
1. Starts from the topic's `_index.md` to find candidate pages
2. Follows `[[wikilinks]]` to aggregate context
3. Answers with **citations** (formatted as `[wiki: <page>]` or `[source: raw/...]`)
4. Only descends into `raw/` **if** the wiki has a documented gap
5. **Auto-queues** a `wiki-update` task if the answer exposes a new gap

**What you verify**:
- ✅ Every conclusion the agent gives has a citation (be suspicious of any that doesn't)
- ✅ If the agent says "the wiki doesn't cover this" — that's a normal signal, meaning you should now use `wiki-ingest` to add material

#### 🟢 Scenario D: check wiki health

| Tool | Layer checked | Speed | When |
|---|---|---|---|
| `lint.py` | **Structure**: broken links, orphan pages, citation format | Seconds | Before every commit |
| `wiki-audit` | **Semantics**: every claim traces to a raw source | Minutes | Monthly / before publishing |

**Structural check** (seconds, mandatory before every commit):

```bash
python scripts/lint.py
python scripts/validate-skills.py
```

**Semantic check** (minutes, monthly or before publishing):

> "Run wiki-audit on `topics/agent-eval/`"

---

### Periodic maintenance checklist

| Cadence | What | How |
|---|---|---|
| **Before every commit** | Structural lint + skill validation | `python scripts/lint.py && python scripts/validate-skills.py` |
| **Weekly** | Check inboxes for stragglers | Look at each topic's `inbox/`; process or delete anything older than 7 days |
| **After a batch of new sources** | Counter-evidence sweep | Tell the agent: "scan `raw/` for any counter-evidence that didn't make it into the wiki" |
| **Monthly** | Reconcile `wikis.json` `stats` field | Count `raw/` and `wiki/` files by hand and update the numbers (**does not auto-sync**) |
| **Quarterly** | `wiki-audit` on production topics | Have the agent verify every claim is still sourced |

---

### Phrasing templates for talking to the agent

Whether the agent correctly triggers the right skill depends a lot on how you phrase the request. Tested patterns:

| What you want | How to say it |
|---|---|
| New topic | "**Create a new topic** on X, slug Y, research question Z" |
| Add new source | "**Use wiki-ingest** to process `topics/<slug>/inbox/`" |
| Find an answer | "**What does the wiki say** about X?" or "**Use wiki-query** to answer: X" |
| Patch a page | "**Use wiki-update** to fix `wiki/<page>.md` for <issue>" |
| Health check | "**Run wiki-lint**", or just run `python scripts/lint.py` in the terminal |
| Citation audit | "**Run wiki-audit on `<topic>`**" |

**What not to say**: avoid vague requests like "help me clean up my knowledge base" — the agent can't tell if you mean `wiki-init`, `wiki-update`, or `wiki-ingest`. **Always name the verb.**

---

### When to edit by hand vs let the agent do it

| Task | Recommended | Why |
|---|---|---|
| New topic's README and `_index.md` | **Let the agent do it** | Touches `wikis.json` registration, directory structure, templates — easy to miss something by hand |
| Ingest a new paper | **Let the agent do it** | Canonicalisation, file naming, cross-page distribution — agent is more reliable |
| Fix a typo | **By hand** | Highest ROI |
| Rewrite or substantially edit a wiki page | **Let the agent do it** | Touches citations and wikilinks — easy to break by hand |
| Update `wikis.json` `stats` numbers | **By hand** | Pure numeric edit |
| Edit `AGENTS.md` or `CLAUDE.md` | **By hand** | These are agent-facing specs — you need to pick the words yourself |

> Always run `python scripts/lint.py` after editing a wiki page by hand.  
> One trap to remember: writing `[source: this wiki, ...]` (a **self-referential** citation) will be rejected by lint. To express "this is a wiki synthesis" or "this is a known gap", use a blockquote `> **Known gap (YYYY-MM-DD):** ...` instead (with today's date).

---

### <a id="faq"></a>FAQ

<details>
<summary><b>Q1: I edited a wiki page by hand — what could go wrong?</b></summary>

You can, but it's not recommended. After editing, always run `python scripts/lint.py`. Common traps:
- Wrote a citation but the raw file doesn't exist → `MISSING_RAW`
- Wrote `[[wikilink]]` but the target page doesn't exist → `BROKEN_WIKILINK`
- Wrote `[source: this wiki, ...]` (self-referential) → **rejected by lint**; use `> **Known gap (YYYY-MM-DD):** ...` blockquote instead

</details>

<details>
<summary><b>Q2: lint says <code>INBOX_STALE</code> — what do I do?</b></summary>

A file has sat in `inbox/` for more than 7 days. Either ingest it with `wiki-ingest` or delete it. `inbox/` is not a parking lot.

</details>

<details>
<summary><b>Q3: lint says <code>UNREGISTERED_TOPIC</code> — what do I do?</b></summary>

There's a `topics/<slug>/` on disk that isn't in `wikis.json`. Add an entry to the `wikis` array. Easiest: copy an existing entry and change the `slug` and `title`.

</details>

<details>
<summary><b>Q4: lint says <code>REGISTERED_BUT_MISSING</code> — what do I do?</b></summary>

`wikis.json` has a slug registered but there's no `topics/<slug>/` on disk. Either create the directory (let the agent run `wiki-init`) or remove the entry from `wikis.json`.

</details>

<details>
<summary><b>Q5: <code>wikis.json</code> stats numbers look wrong?</b></summary>

The `stats` fields (`raw_sources`, `wiki_pages`, `verified_claims`, `refuted_claims`) are **hand-maintained** — they don't auto-sync with `raw/` or `wiki/`. Remember to update them after adding or removing sources (this drift bit the `flash-attention` topic before).

</details>

<details>
<summary><b>Q6: The agent says "can't read raw/xxx.md"?</b></summary>

Probably the filename is misspelled, or `wiki-ingest` renamed it (the agent normalises sources to the `<NN>-<slug>.md` convention). Have the agent run `ls topics/<slug>/raw/` to see the actual filenames.

</details>

<details>
<summary><b>Q7: How do I bootstrap a brand-new repo from this template?</b></summary>

Copy these into the root of your new repo:

- `AGENTS.md` (the core spec)
- `CLAUDE.md` (if you're using Claude Code)
- `scripts/lint.py` + `scripts/validate-skills.py` + `scripts/README.md`
- `.claude/skills/wiki-*/` (six skill directories)

Add an empty `wikis.json`:

```json
{
  "hub": ".",
  "schema_version": 1,
  "wikis": []
}
```

Then tell the agent "create the first topic on X" — it'll take over from there.

</details>

<details>
<summary><b>Q8: Every lint run shows 8 warnings — should I clear them?</b></summary>

**Don't.** Those 8 are known "expected" warnings — places where informal commentary was deliberately written inside `[source: ...]` brackets (e.g. `[source: project READMEs, surveyed 2026-06-10]`). They're intentional.

Rule of thumb: if the warning count **exceeds 8**, you've introduced a real regression and should fix it. If it stays at 8, leave them alone.

</details>

<details>
<summary><b>Q9: I don't use Claude Code — can I run this with another agent?</b></summary>

Yes. `AGENTS.md` is the agent-neutral spec; the `.claude/skills/wiki-*/SKILL.md` files conform to the [agentskills.io open standard](https://agentskills.io/specification). OpenAI Codex, OpenCode, Goose, Cursor, and 30+ other tools can all read them. See [Compatibility](#compatibility) below.

</details>

<details>
<summary><b>Q10: Can the agent maintain the wiki on a schedule automatically?</b></summary>

Yes, but you have to wire it up — there's no built-in scheduler in this repo. Practical options:
- Run `python scripts/lint.py --json` in CI (e.g. GitHub Actions) and block PRs on failure
- Use your agent client's built-in scheduling (e.g. Claude Code's `/loop` command) to trigger `wiki-audit`

</details>

---

That covers 95% of the day-to-day workflow. For the remaining 5% (full lint issue-code list, CLI flags, agentskills.io frontmatter fields…) see the [Usage guide](#usage-guide) and [CLI reference](#cli-reference) below.

---

## Usage guide

This section walks through every operation in the lifecycle with the exact commands and outputs. It is the **operator's manual** for the wiki.

### Add a new research topic → `wiki-init`

Use when starting a new research area. The agent will create the directory tree, write a README with the thesis/scope/falsification criteria, scaffold `_index.md`, and register the topic in `wikis.json`.

**As an agent invocation** (in Claude Code or any agentskills.io-compatible agent):

> "Create a new wiki topic on transformer interpretability"

The agent reads `.claude/skills/wiki-init/SKILL.md` and follows the steps there.

**Manually**, the directory structure is:

```
topics/<slug>/
├── README.md      # thesis + scope + key variables + falsification criteria
├── inbox/         # new sources land here
├── raw/           # canonicalised sources (immutable)
├── wiki/          # compiled knowledge (this is the wiki)
│   └── _index.md  # wiki home page (required)
├── output/        # generated artifacts
└── inventory/     # optional: source-manifest.json, page-graph.json, claim-index.json
```

See [`topics/llm-wiki-paradigm/`](topics/llm-wiki-paradigm/) for a complete worked example.

### Add a new source → `wiki-ingest`

**Step 1.** Drop the file (or paste a URL) into the topic's `inbox/`:

```bash
# example: download a paper and drop it in the inbox
curl -L -o topics/llm-wiki-paradigm/inbox/new-paper.pdf https://arxiv.org/pdf/2606.12345
```

**Step 2.** Invoke the agent:

> "Ingest topics/llm-wiki-paradigm/inbox/new-paper.pdf"

The agent will:

1. Canonicalise the PDF to Markdown in `raw/<NN>-<slug>.md`
2. Add an entry to `inventory/source-manifest.json`
3. Identify which existing wiki pages the new claims belong to (or queue a new page)
4. Append cited claims to the relevant pages
5. Delete the file from `inbox/`
6. Run `wiki-lint` on the affected pages

**Anti-confirmation-bias**: if the new source is on a contested topic, the agent must search the wiki for counter-claims and surface them. Never write a page that cites only one side.

### Query the wiki → `wiki-query`

> "What does the wiki say about Decomp-RAG vs Wiki?"

The agent:

1. Reads `topics/<slug>/wiki/_index.md` to map question → pages
2. Reads the candidate pages, follows `[[wikilinks]]`
3. Answers with inline `[wiki: <page>]` or `[source: raw/<file>.md]` citations
4. **Only** descends into `raw/` if the wiki has a documented gap
5. Queues a `wiki-update` task for any gap surfaced during the answer

This is the operational definition of the paradigm: **the wiki is the cache, raw sources are cold storage**.

### Patch an existing page → `wiki-update`

Use when lint flags an issue, new evidence arrives, or a `wiki-query` exposed a gap.

> "Update topics/llm-wiki-paradigm/wiki/criticisms.md to address the 3 ODD_CITATION warnings on lines 16, 60, and 82"

The agent will:

1. Read the target page
2. Identify the change scope (fix broken link / fold in new evidence / resolve contradiction / refresh stale claim)
3. Make minimal, surgical edits — never rewrite the whole page
4. Re-run lint on that page

**Anti-patterns** to avoid: deleting outdated claims (mark them `[outdated as of: <date>]` instead), skipping citations on new claims (lint will fail), single-pass updates when a page has many issues (split into multiple passes).

### Health-audit the wiki → `wiki-lint`

```bash
# whole repo
python scripts/lint.py

# one topic
python scripts/lint.py topics/llm-wiki-paradigm

# one page
python scripts/lint.py topics/llm-wiki-paradigm/wiki/implementations.md

# JSON for CI
python scripts/lint.py --json
```

The script reports issues with file path, line number, and a machine-readable code. Severity tiers:

| Tier | Examples | Behaviour |
|------|----------|-----------|
| **error** | `MISSING_INDEX`, `BROKEN_WIKILINK`, `MISSING_RAW`, `PLACEHOLDER_CITATION`, `MISSING_HUB_REGISTRY` | Blocks commit. Fix before merging. |
| **warning** | `UNMANIFESTED_SOURCE`, `ODD_CITATION`, `BROKEN_LINK`, `ORPHAN_PAGE`, `INBOX_STALE`, `UNREGISTERED_TOPIC` | Should fix soon. Doesn't block. |
| **info** | `STALE_PAGE`, `INDEX_MISSING_PAGE` | Advisory. Surfacing drift. |

Exit codes: `0` pass · `1` errors found · `2` invocation error. Works from any cwd (the script locates the repo root from `__file__`).

See [`scripts/README.md`](scripts/README.md) for the full issue-type reference.

### Citation audit → `wiki-audit`

Lint is structural (regex, fast). Audit is semantic (claim-by-claim, slow). Use audit before publishing a derived report, or quarterly for production wikis.

> "Run wiki-audit on topics/llm-wiki-paradigm/"

The agent reads every page, enumerates claims, traces each to a `raw/` citation, and logs anything unsupported. Pass criterion: ≥95% of claims sourced.

### Validate skills against the spec → `validate-skills.py`

```bash
python scripts/validate-skills.py
# → OK — validated 6 skills against agentskills.io spec
```

Checks every `.claude/skills/<name>/SKILL.md` for: presence, YAML frontmatter, `name` matches parent dir + kebab-case + 1–64 chars, `description` 1–1024 chars. Run this after adding or renaming a skill.

---

## Conventions

These are the load-bearing rules. Breaking them will fail lint or produce a wiki that doesn't actually work.

### File layout

- `raw/` is **immutable**. Never edit a raw source after ingestion. Annotations belong in `wiki/`.
- `wiki/_index.md` is the **required** home page of every topic. Every other page should be reachable from it (no orphan pages).
- `inbox/` files older than 7 days trigger an `INBOX_STALE` warning. Don't park things there.

### Citation syntax

Three accepted forms (the linter recognises all three):

| Form | Example | When to use |
|------|---------|-------------|
| Markdown link to URL | `[Karpathy Gist](https://gist.github.com/karpathy/...)` | Default — works in Obsidian, GitHub, everywhere |
| Markdown link to raw source | `[Source title](raw/00-research-report.md §section)` | When citing the local raw file |
| Explicit `[source: …]` | `[source: raw/00-research-report.md]` | When the target needs to be unambiguous |

The linter rejects: empty/placeholder citations (`<url>`), citations to non-existent `raw/` files, citations whose target isn't a URL or `raw/` path.

### File naming inside `raw/`

`<NN>-<slug>.md` where:
- `NN` is a 2-digit sequence number (`00-`, `01-`, `02-`, …) ensuring stable sort order
- `<slug>` is kebab-case and distinctive
- Author or domain prefix when ambiguous: `karpathy-gist-llm-wiki.md`, `arxiv-2605-18490.md`

### Wiki page naming

Kebab-case, no prefix, no number. `overview.md`, `implementations.md`, `criticisms.md`. The stem is the wikilink target: `[[overview]]` resolves to `wiki/overview.md`.

### `wikis.json` schema

```json
{
  "hub": ".",
  "schema_version": 1,
  "wikis": [
    {
      "slug": "topic-name",
      "title": "Human Title",
      "thesis": "The research question this topic answers",
      "status": "active|dormant",
      "obsidian_vault": true,
      "created": "YYYY-MM-DD",
      "owner": "...",
      "tags": ["..."],
      "stats": { "raw_sources": 20, "wiki_pages": 7, "verified_claims": 22 }
    }
  ]
}
```

The linter enforces: every listed slug has a corresponding `topics/<slug>/`, and every on-disk topic is listed.

---

## CLI reference

### `scripts/lint.py`

```
python scripts/lint.py [target] [--json] [--no-color]

target        path to lint (repo root, topic dir, or single wiki page).
              Default: repo root.
--json        emit JSON instead of human-readable text
--no-color    disable ANSI colour (also auto-disabled when not a TTY)
```

**Exit codes**: `0` pass · `1` errors found · `2` invocation error.

**Issue codes** (full list — see [`scripts/README.md`](scripts/README.md)):

`MISSING_INDEX` · `BROKEN_WIKILINK` · `MISSING_RAW` · `PLACEHOLDER_CITATION` · `MISSING_HUB_REGISTRY` · `BAD_HUB_REGISTRY` · `REGISTERED_BUT_MISSING` · `NO_TOPICS_DIR` · `BAD_MANIFEST` · `UNMANIFESTED_SOURCE` · `ODD_CITATION` · `BROKEN_LINK` · `ORPHAN_PAGE` · `INBOX_STALE` · `UNREGISTERED_TOPIC` · `STALE_PAGE` · `INDEX_MISSING_PAGE`

### `scripts/validate-skills.py`

```
python scripts/validate-skills.py [--skills-dir PATH] [--json]

--skills-dir  path to skills directory (default: .claude/skills)
--json        emit JSON instead of human-readable text
```

**Exit codes**: `0` all skills valid · `1` one or more issues.

**Issue codes**: `MISSING_SKILLS_DIR` · `MISSING_SKILL_MD` · `MISSING_FRONTMATTER` · `MISSING_NAME` · `NAME_MISMATCH` · `NAME_TOO_LONG` · `NAME_INVALID` · `MISSING_DESCRIPTION` · `DESCRIPTION_TOO_LONG` · `DESCRIPTION_EMPTY`

---

## Compatibility

| Tool | Reads this wiki via | Notes |
|------|---------------------|-------|
| Claude Code | `.claude/skills/<name>/SKILL.md` | Full skill invocation support |
| OpenAI Codex | `AGENTS.md` (portable spec) + per-skill `SKILL.md` | Drops Claude-specific hints |
| OpenCode | `AGENTS.md` + `SKILL.md` directories | Multi-agent research modes supported via flags |
| Goose | `AGENTS.md` + `SKILL.md` | Same as above |
| Cursor | `AGENTS.md` + `.claude/skills/` | Reads the standard |
| Goose, Kiro, Junie, Amp, and 30+ others | `AGENTS.md` + skill directories | See [agentskills.io/clients](https://agentskills.io/) |
| Plain `git clone` | Everything | Read-only; works as a normal git repo |

The `AGENTS.md` file is deliberately agent-neutral. The six `SKILL.md` files use only `name` and `description` in the required frontmatter — both supported by every agentskills.io-compatible client.

---

## When to use this (and when not to)

**Use this paradigm when:**
- You have a stable, well-bounded research corpus (a body of papers, blog posts, internal docs)
- You'll be asking the same kinds of questions repeatedly over weeks/months
- You want a query to cost 1 read of `wiki/` instead of N reads of `raw/`
- You're willing to invest in a one-time compilation step

**Don't use this when:**
- The corpus is changing faster than an LLM can compile it (real-time news, markets)
- You're serving many users with one-shot questions (use vector RAG instead)
- The corpus is too large to fit in a context window during compilation (>100k pages)
- You need real-time guarantees (the wiki is eventually consistent with raw)

---

## Design principles

These are the load-bearing decisions and why they matter.

1. **Filesystem is the source of truth.** Every index (search, page graph, claim index) is rebuildable from the files. No lock-in to a database or UI.
2. **Raw is immutable; wiki is mutable.** Annotations belong in `wiki/`, never in `raw/`. This makes raw files safe to re-cite and easy to audit.
3. **The agent writes, humans read.** Wiki pages are rarely edited by hand. They are written and revised by an LLM operating on raw sources. This is the core shift from a Notion/Obsidian workflow.
4. **Lint is non-optional.** Before any commit that touches `wiki/`, lint runs. If it fails, the wiki is broken — fix it, don't silence the lint.
5. **Anti-confirmation-bias is mandatory.** When writing on contested topics, agents must surface counter-evidence. No wiki page should cite only one side.
6. **Every claim cites a raw source.** Lint verifies this. If a claim can't be sourced, either find a source or remove the claim.

---

## Background

This repo began as a deep-research project on Karpathy's LLM Wiki paradigm. After producing a 17-page cited report ([`llm-wiki-research-report.md`](llm-wiki-research-report.md)), the natural next step was to **dogfood** the paradigm: structure the repo as the paradigm prescribes, so the wiki is itself a worked example.

The two reports at the root (`llm-wiki-research-report.md` and `llm-wiki-research-report.html`) are the **raw research output** — preserved as historical artifacts at the repo root for human readers. The canonical raw source for the wiki lives at [`topics/llm-wiki-paradigm/raw/00-research-report.md`](topics/llm-wiki-paradigm/raw/00-research-report.md). The compiled, cross-linked, citation-checked wiki lives at [`topics/llm-wiki-paradigm/wiki/`](topics/llm-wiki-paradigm/wiki/).

See [`topics/llm-wiki-paradigm/wiki/_index.md`](topics/llm-wiki-paradigm/wiki/_index.md) for the compiled wiki entry point.

---

## License

The research report content is original synthesis. Sources are cited inline.
The skill files in `.claude/skills/` are MIT-licensed (per their `license` frontmatter).
The hub structure and conventions in this repo are MIT-licensed — fork freely.