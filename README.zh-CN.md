# llm-wiki-repo

[English](README.md) · **简体中文** · [繁體中文](README.zh-TW.md)（暂未提供）

> 这里是 Andrej Karpathy [LLM Wiki 知识库范式](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)的一份**活的实现**，并被应用到产出该范式的那份研究本身。

本仓库同时承载三种角色：

1. **参考实现** — 演示如何按照 Karpathy 的 idea file 来组织一个 LLM Wiki
2. **一份真实可用的 wiki** — [`topics/llm-wiki-paradigm/`](topics/llm-wiki-paradigm/) 是一个已经编译完成、交叉链接、并经过引用校验的知识库，其主题正是"LLM Wiki 范式"本身
3. **可移植的 agent 规约** — [`AGENTS.md`](AGENTS.md) 以及 `.claude/skills/wiki-*/SKILL.md` 六个 skill 文件遵循 [agentskills.io 开放标准](https://agentskills.io/specification)，任何兼容该标准的 agent（Claude Code、OpenAI Codex、OpenCode、Goose、Cursor …）开箱即可驱动本 wiki

---

## 快速开始（30 秒）

```bash
# 1. 检查 wiki 健康状态 — 应当输出 PASS，零 error
python scripts/lint.py

# 2. 校验 skills 是否符合 agentskills.io 规范 — 应当输出 OK
python scripts/validate-skills.py
```

`lint.py` 的预期输出：

```
PASS  0 errors, 8 warnings, 0 info
```

其中 8 条 `warning` 是建议性的 `ODD_CITATION`，原因是部分非正式评注被写在了 `[source: …]` 括号里、并未替换为正式引用。Wiki 本身在结构与引用层面是干净的。

---

## 一段话说清这个范式

传统 RAG 每次查询都会重新读一遍原始切片。**LLM Wiki 反其道而行**：让 LLM agent **把原始资料编译**成结构化、交叉链接的 Markdown 页面（只编译一次），然后**持续维护**这份编译结果。查询时直接读已经编译好的 wiki，而不是再去读原始 chunk。Wiki 是缓存，原始资料是冷存储。[为什么这件事重要 →](topics/llm-wiki-paradigm/wiki/overview.md)

---

## 目录结构

```
llm-wiki-repo/
├── AGENTS.md                                 ← 可移植规约（任意 LLM agent 均可读取）
├── README.md                                 ← 英文 README
├── README.zh-CN.md                           ← 本文件
├── wikis.json                                ← 所有 topic 的 hub 注册表
│
├── llm-wiki-research-report.md               ← 原始研究报告（保留在根目录）
├── llm-wiki-research-report.html             ← 同一份报告的 HTML 版本
│
├── topics/                                   ← 每个研究方向一个子目录
│   └── llm-wiki-paradigm/                    ← 示范 topic
│       ├── README.md                         ← thesis + 范围 + 可证伪条件
│       ├── inbox/.placeholder                ← 新原始资料先落地这里
│       ├── raw/                              ← 规范化后的原始资料（不可变）
│       │   ├── .gitkeep
│       │   └── 00-research-report.md
│       ├── wiki/                             ← 已编译的知识（这就是 wiki 本身）
│       │   ├── _index.md                     ← wiki 首页
│       │   ├── overview.md
│       │   ├── workflow.md
│       │   ├── implementations.md
│       │   ├── empirical-evidence.md
│       │   ├── criticisms.md
│       │   └── future-directions.md
│       ├── inventory/
│       │   └── source-manifest.json          ← 所有原始资料的元数据 + 引用计数
│       └── output/.gitkeep                   ← 生成的产物（报告、导出）
│
├── scripts/
│   ├── lint.py                               ← wiki 健康审计（即 Karpathy 的 "Lint" 步骤）
│   ├── validate-skills.py                    ← agentskills.io 规范校验器
│   └── README.md                             ← CLI 参考
│
└── .claude/                                  ← Claude Code 配置（agent 中立，非 Claude 用户可忽略）
    ├── settings.json
    ├── settings.local.json
    └── skills/                               ← 六个 skill，每个一个目录（agentskills.io 标准）
        ├── wiki-init/SKILL.md
        ├── wiki-ingest/SKILL.md
        ├── wiki-query/SKILL.md
        ├── wiki-lint/SKILL.md
        ├── wiki-update/SKILL.md
        └── wiki-audit/SKILL.md
```

---

## 使用指南

本节按生命周期中的每一个操作给出**确切命令与预期输出**，相当于本 wiki 的**操作员手册**。

### 新建一个研究方向 → `wiki-init`

适用场景：开启一个新的研究领域。Agent 会自动创建目录树、写一份含 thesis/scope/可证伪条件的 README、初始化 `_index.md`，并把该 topic 注册进 `wikis.json`。

**通过 agent 调用**（在 Claude Code 或任何兼容 agentskills.io 的 agent 中）：

> "帮我新建一个关于 transformer 可解释性的 wiki topic"

agent 会读取 `.claude/skills/wiki-init/SKILL.md` 并按其中步骤执行。

**手动方式**，目录结构应为：

```
topics/<slug>/
├── README.md      # thesis + 范围 + 关键变量 + 可证伪条件
├── inbox/         # 新原始资料落地处
├── raw/           # 规范化后的原始资料（不可变）
├── wiki/          # 已编译的知识（这就是 wiki）
│   └── _index.md  # wiki 首页（必需）
├── output/        # 生成的产物
└── inventory/     # 可选：source-manifest.json、page-graph.json、claim-index.json
```

完整可参考的样例：[`topics/llm-wiki-paradigm/`](topics/llm-wiki-paradigm/)

### 添加一条新原始资料 → `wiki-ingest`

**步骤 1.** 把文件丢进（或粘贴 URL 到）该 topic 的 `inbox/` 目录：

```bash
# 示例：下载一篇论文丢进 inbox
curl -L -o topics/llm-wiki-paradigm/inbox/new-paper.pdf https://arxiv.org/pdf/2606.12345
```

**步骤 2.** 调用 agent：

> "把 topics/llm-wiki-paradigm/inbox/new-paper.pdf 摄取进来"

agent 会：

1. 把 PDF 规范化为 Markdown，落到 `raw/<NN>-<slug>.md`
2. 在 `inventory/source-manifest.json` 中新增条目
3. 判断新声明应该归入哪些已有 wiki 页面（或排队新页面）
4. 把带引用的声明追加到对应页面
5. 把 inbox 中的源文件删除
6. 在受影响的页面上跑 `wiki-lint`

**反确认偏差**：若新资料涉及争议性主题，agent **必须**主动检索 wiki 中已有的反方证据并呈现。绝不允许出现只引用一方的 wiki 页面。

### 查询 wiki → `wiki-query`

> "wiki 里关于 Decomp-RAG 和 Wiki 的对比是怎么说的？"

agent 的执行流程：

1. 读 `topics/<slug>/wiki/_index.md`，把问题映射到若干候选页面
2. 读取候选页面，顺着 `[[wikilinks]]` 跳转
3. 用内联的 `[wiki: <page>]` 或 `[source: raw/<file>.md]` 给出引用
4. **仅当** wiki 中确实存在已记录的缺口时，才下沉到 `raw/`
5. 若回答过程暴露了 wiki 的缺口，则排队一个 `wiki-update` 任务

这正是该范式的操作性定义：**wiki 是缓存，原始资料是冷存储**。

### 修改已有页面 → `wiki-update`

适用场景：lint 报告了某页面的问题、新证据到来、或 `wiki-query` 暴露了缺口。

> "请修改 topics/llm-wiki-paradigm/wiki/criticisms.md，修复第 16、60、82 行的 3 个 ODD_CITATION 警告"

agent 会：

1. 读取目标页面
2. 判断修改范围（修复断链 / 补充新证据 / 解决矛盾 / 刷新过期声明）
3. 做最小化、外科手术式的修改——绝不重写整页
4. 在该页面重跑 lint

**应避免的反模式**：直接删除过期声明（应改为 `[outdated as of: <date>]` 保留历史）、新声明不写引用（lint 会失败）、当一页问题很多时一次性大改（应分多次提交，便于回滚）。

### 健康审计 → `wiki-lint`

```bash
# 整个仓库
python scripts/lint.py

# 单个 topic
python scripts/lint.py topics/llm-wiki-paradigm

# 单个页面
python scripts/lint.py topics/llm-wiki-paradigm/wiki/implementations.md

# JSON 输出（用于 CI）
python scripts/lint.py --json
```

脚本会输出文件路径、行号、机器可读的错误码。严重程度分三档：

| 等级 | 示例 | 行为 |
|------|------|------|
| **error** | `MISSING_INDEX`、`BROKEN_WIKILINK`、`MISSING_RAW`、`PLACEHOLDER_CITATION`、`MISSING_HUB_REGISTRY` | 阻止 commit，必须修复后才能合并 |
| **warning** | `UNMANIFESTED_SOURCE`、`ODD_CITATION`、`BROKEN_LINK`、`ORPHAN_PAGE`、`INBOX_STALE`、`UNREGISTERED_TOPIC` | 应尽快修复，不阻塞 commit |
| **info** | `STALE_PAGE`、`INDEX_MISSING_PAGE` | 建议性，提示漂移 |

退出码：`0` 通过 · `1` 存在 error · `2` 调用错误。从任意目录运行均可（脚本通过 `__file__` 定位仓库根）。

完整错误码列表见 [`scripts/README.md`](scripts/README.md)。

### 引用审计 → `wiki-audit`

Lint 是结构性的（基于正则，速度快）。Audit 是语义性的（逐条声明，速度慢）。Audit 适用于：发布派生报告前、生产 wiki 每季度一次。

> "对 topics/llm-wiki-paradigm/ 跑一次 wiki-audit"

agent 会读取每个页面、枚举其中的每一条声明、追溯其到 `raw/` 的引用、并记录所有未引用的声明。通过门槛：≥95% 的声明必须有引用。

### 校验 skills 符合规范 → `validate-skills.py`

```bash
python scripts/validate-skills.py
# → OK — validated 6 skills against agentskills.io spec
```

校验 `.claude/skills/<name>/SKILL.md` 中的：文件存在性、YAML frontmatter 完整性、`name` 与目录名匹配且为 kebab-case 且长度 ≤64、`description` 长度在 1–1024 之间。新增或重命名 skill 之后跑一下。

---

## 约定规范

这些是承重的规则。违反它们要么会被 lint 拒绝，要么会破坏 wiki 的实际可用性。

### 文件布局

- `raw/` **不可变**。原始资料一旦摄取就不要再改。若要注解，请在 `wiki/` 页面里写。
- `wiki/_index.md` 是**必需的** wiki 首页。其他所有页面都应可由它到达（不能成为 orphan）。
- `inbox/` 中超过 7 天的文件会触发 `INBOX_STALE` 警告。不要把东西长期堆在那里。

### 引用语法

lint 接受以下三种写法（按推荐度排序）：

| 形式 | 示例 | 适用场景 |
|------|------|---------|
| 指向 URL 的 Markdown 链接 | `[Karpathy Gist](https://gist.github.com/karpathy/...)` | **默认推荐** — 在 Obsidian、GitHub、任何 Markdown 渲染器中均可点击 |
| 指向 raw 源的 Markdown 链接 | `[源文件标题](raw/00-research-report.md §section)` | 引用本地原始资料 |
| 显式 `[source: …]` | `[source: raw/00-research-report.md]` | 目标需要无歧义时 |

lint 会拒绝：空引用或占位符（`<url>`）、引用不存在的 `raw/` 文件、目标既不是 URL 也不是 `raw/` 路径的引用。

### `raw/` 内文件命名

`<NN>-<slug>.md`，其中：
- `NN` 是 2 位序列号（`00-`、`01-`、`02-`、…）保证排序稳定
- `<slug>` 用 kebab-case，且具有区分度
- 在有歧义时加作者或域名前缀：`karpathy-gist-llm-wiki.md`、`arxiv-2605-18490.md`

### wiki 页面命名

kebab-case，无前缀，无编号。`overview.md`、`implementations.md`、`criticisms.md`。文件名主干（stem）就是 wikilink 目标：`[[overview]]` 解析到 `wiki/overview.md`。

### `wikis.json` schema

```json
{
  "hub": ".",
  "schema_version": 1,
  "wikis": [
    {
      "slug": "topic-name",
      "title": "人类可读标题",
      "thesis": "本 topic 要回答的研究问题",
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

lint 强制保证：每个列出的 slug 都有对应的 `topics/<slug>/` 目录，且每个磁盘上存在的 topic 都已被列出。

---

## CLI 参考

### `scripts/lint.py`

```
python scripts/lint.py [target] [--json] [--no-color]

target        要 lint 的路径（仓库根、topic 目录或单个 wiki 页面）。
              默认：仓库根。
--json        输出 JSON 而不是人类可读文本
--no-color    关闭 ANSI 颜色（非 TTY 时自动禁用）
```

**退出码**：`0` 通过 · `1` 存在 error · `2` 调用错误。

**错误码**（完整列表见 [`scripts/README.md`](scripts/README.md)）：

`MISSING_INDEX` · `BROKEN_WIKILINK` · `MISSING_RAW` · `PLACEHOLDER_CITATION` · `MISSING_HUB_REGISTRY` · `BAD_HUB_REGISTRY` · `REGISTERED_BUT_MISSING` · `NO_TOPICS_DIR` · `BAD_MANIFEST` · `UNMANIFESTED_SOURCE` · `ODD_CITATION` · `BROKEN_LINK` · `ORPHAN_PAGE` · `INBOX_STALE` · `UNREGISTERED_TOPIC` · `STALE_PAGE` · `INDEX_MISSING_PAGE`

### `scripts/validate-skills.py`

```
python scripts/validate-skills.py [--skills-dir PATH] [--json]

--skills-dir  skills 目录路径（默认：.claude/skills）
--json        输出 JSON 而不是人类可读文本
```

**退出码**：`0` 全部 skill 合法 · `1` 存在一个问题。

**错误码**：`MISSING_SKILLS_DIR` · `MISSING_SKILL_MD` · `MISSING_FRONTMATTER` · `MISSING_NAME` · `NAME_MISMATCH` · `NAME_TOO_LONG` · `NAME_INVALID` · `MISSING_DESCRIPTION` · `DESCRIPTION_TOO_LONG` · `DESCRIPTION_EMPTY`

---

## 兼容性

| 工具 | 通过以下方式读取本 wiki | 备注 |
|------|---------------------|------|
| Claude Code | `.claude/skills/<name>/SKILL.md` | 完整支持 skill 调用 |
| OpenAI Codex | `AGENTS.md`（可移植规约）+ 每个 skill 的 `SKILL.md` | 丢弃 Claude 专属提示 |
| OpenCode | `AGENTS.md` + `SKILL.md` 目录 | 支持多 agent 并行研究模式（通过 flags） |
| Goose | `AGENTS.md` + `SKILL.md` | 同上 |
| Cursor | `AGENTS.md` + `.claude/skills/` | 读取标准 |
| Goose、Kiro、Junie、Amp 等 30+ 工具 | `AGENTS.md` + skill 目录 | 见 [agentskills.io/clients](https://agentskills.io/) |
| 普通 `git clone` | 全部 | 只读，作为普通 git 仓库使用 |

`AGENTS.md` 是有意写成 agent 中立的。六个 `SKILL.md` 仅在必需 frontmatter 中使用 `name` 和 `description`——这两项被所有兼容 agentskills.io 的客户端支持。

---

## 何时使用（以及何时不要使用）

**适用场景：**

- 你有一份稳定、有明确边界的研究语料（一批论文、博客、内部文档）
- 你会在数周乃至数月内反复询问同类问题
- 你希望每次查询的成本是"读 1 次 wiki"而不是"读 N 次 raw"
- 你愿意为一次性编译步骤投入成本

**不适用场景：**

- 语料变化速度超过 LLM 编译速度（实时新闻、市场行情）
- 服务大量用户、且每次都是一次性提问（用向量 RAG 更合适）
- 语料过大，编译阶段单次塞不进上下文窗口（>10 万页）
- 你需要实时一致性保证（wiki 最终一致，不是强一致）

---

## 设计原则

以下六条是承重的决策，及其背后的理由。

1. **文件系统是唯一真相源。** 任何索引（搜索、页面图谱、声明索引）都可以从文件重建。不绑定任何数据库或 UI。
2. **原始资料不可变，wiki 可变。** 注解放在 `wiki/` 里，绝不放进 `raw/`。这让原始资料可以安全地被反复引用、便于审计。
3. **Agent 写，人类读。** Wiki 页面很少手工编辑。它们由 LLM 读 raw 后编写和修订。这是与传统 Notion/Obsidian 工作流的核心差异。
4. **Lint 不可省略。** 任何触碰 `wiki/` 的 commit 之前都要跑 lint。若失败则说明 wiki 已坏——修复它，而不是关掉 lint。
5. **反确认偏差是强制要求。** 涉及争议主题时，agent 必须主动呈现反方证据。任何 wiki 页面都不应只引用一方。
6. **每条声明都引用 raw 源。** Lint 会强制校验。若一条声明找不到来源，要么补上来源，要么删掉它。

---

## 背景

本仓库源于一个对 Karpathy LLM Wiki 范式的深度研究项目。在产出一份 17 页带引用的报告（[`llm-wiki-research-report.md`](llm-wiki-research-report.md)）之后，最自然的下一步就是**亲自用一用**这个范式：按范式本身的规定来组织仓库，使 wiki 自身就成为一个 worked example。

仓库根目录下的两份报告（`llm-wiki-research-report.md` 与 `llm-wiki-research-report.html`）是**原始研究产物**——为人类读者保留在根目录。供 wiki 使用的规范化原始资料位于 [`topics/llm-wiki-paradigm/raw/00-research-report.md`](topics/llm-wiki-paradigm/raw/00-research-report.md)。编译完成、交叉链接、并经过引用校验的 wiki 位于 [`topics/llm-wiki-paradigm/wiki/`](topics/llm-wiki-paradigm/wiki/)。

wiki 入口：[`topics/llm-wiki-paradigm/wiki/_index.md`](topics/llm-wiki-paradigm/wiki/_index.md)

---

## 许可证

研究报告内容为原创综合，所有来源均已在文中标注引用。
`.claude/skills/` 中的 skill 文件遵循其 frontmatter 中的 `license` 字段（MIT）。
本仓库的 hub 结构与约定采用 MIT 协议——欢迎自由 fork。