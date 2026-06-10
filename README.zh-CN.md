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

## 上手指南（新手向）

> 这一节为**不需要懂底层细节、只想用这套工具维护一份知识库**的人写。如果你的角色是「研究员 / 写作者 / PM」，从这里开始读。下方的 [使用指南](#使用指南) 是面向工程师的命令级参考——读完本节再去那里查命令即可。

### 心智模型：把 wiki 当成一座研究小图书馆

理解四个目录的角色，就理解了 80% 的工作流：

| 仓库目录 | 类比 | 你和 agent 的关系 |
|---------|------|-----------------|
| `inbox/` | 收件箱 / 桌面材料堆 | **你**随时往里扔东西（论文、URL、笔记、PDF） |
| `raw/` | 书架 / 档案柜（不可修改） | **agent** 把 inbox 的材料规范化后归档进来 |
| `wiki/` | 你自己的研究笔记本 | **agent** 持续编写和修订；你一般只读 |
| `wikis.json` | 图书馆总目录卡片 | 跟踪整个 hub 里有几本「笔记本」（topic） |

**关键认知**：你 90% 的时间只做两件事——**往 `inbox/` 里扔新材料**、**向 agent 提问**。`raw/` 和 `wiki/` 是 agent 的工作区，原则上你不亲手改。

### 10 分钟上手三步走

#### 步骤 1：确认环境正常（约 1 分钟）

进入仓库根目录，执行：

```bash
python scripts/lint.py
```

看到 `PASS  0 errors, 8 warnings, 0 info` 就成。那 8 条 warning 是已知「预期警告」，**不要去消它们**（详见 [FAQ Q8](#faq)）。

> 看不到 `PASS`？检查三件事：①Python 是否 ≥3.8（`python --version`）；②是否在仓库根目录；③路径是否拼错。Windows 下解释器是 `python`，不是 `python3`。

#### 步骤 2：参观一个「已完成的」示范 topic（约 2 分钟）

打开 [`topics/llm-wiki-paradigm/wiki/_index.md`](topics/llm-wiki-paradigm/wiki/_index.md)。这就是一个**编译完成**的 wiki 长什么样——你建的所有 topic 最终都会长这样。

注意三个特征：
1. `_index.md` 是首页，列出该 topic 所有 wiki 页面
2. 每一页都围绕一个明确问题展开
3. 每条非平凡声明后都有 `[source: …]` 引用

#### 步骤 3：让 agent 答一个 wiki 问题（约 5 分钟）

打开 Claude Code（或任意兼容 [agentskills.io](https://agentskills.io) 的 agent），对它说：

> 「请用 wiki-query 回答：LLM Wiki 这个范式与传统 RAG 最大的差别是什么？」

agent 会读 `topics/llm-wiki-paradigm/wiki/` 下相关页面、给出带引用的回答。**你完全不需要自己读源文档**——这正是这套系统存在的意义。

跑通这三步，系统对你来说就已经可用。下面才是真正的日常工作流。

---

### 四个典型日常场景

> 95% 的时间你都在做这四件事之一。每一项包含：**触发措辞 → agent 会做什么 → 你需要确认什么**。

#### 🟢 场景 A：开一个新的研究主题

**用例**：你打算系统调研「AI agent 评估方法」。

**对 agent 说**：

> 「新建一个 topic，主题是『AI agent 评估方法』，slug 用 `agent-eval`。研究问题：当前评估 LLM agent 的主流方法有哪些？各自的失效模式是什么？」

**agent 会做**：
1. 创建 `topics/agent-eval/` 整套目录树（`inbox/`、`raw/`、`wiki/`、`inventory/`、`output/`）
2. 写一份带 thesis、关键变量、可证伪条件的 `README.md`
3. 初始化 `wiki/_index.md` 占位首页
4. 在 `wikis.json` 中追加注册项
5. 创建 `inbox/.placeholder`（**必须**，否则 lint 会抱怨 inbox 空目录）
6. 跑一次 lint 确认结构

**你需要确认**：
- ✅ `topics/agent-eval/README.md` 中的「研究问题」准确表达了你的意图（如果没有，请直接手改 README）
- ✅ `wikis.json` 中新增了 `slug: "agent-eval"` 这一项
- ✅ `python scripts/lint.py` 仍然 `PASS`
- ✅ `topics/agent-eval/inbox/.placeholder` 存在

#### 🟢 场景 B：把新材料加入 wiki

**用例**：你下载了一篇关于 agent 评估的论文,想把它的结论沉淀进 wiki。

**第 1 步**：把材料丢进 inbox。任意形式都可以：

```bash
# PDF 文件
cp ~/Downloads/agent-eval-survey-2026.pdf topics/agent-eval/inbox/

# 纯文本笔记（直接编辑器写就行）
echo "我读了 ICLR 2026 的 X 论文，发现 ..." > topics/agent-eval/inbox/my-notes.md

# 只有一个 URL — 用文本文件保存即可
echo "https://arxiv.org/abs/2605.18490" > topics/agent-eval/inbox/url-2605-18490.txt
```

**第 2 步**：对 agent 说：

> 「用 wiki-ingest 处理 `topics/agent-eval/inbox/` 里所有新材料」

**agent 会做**：
1. 把每个 inbox 文件**规范化**为 Markdown 并归档到 `raw/<NN>-<slug>.md`
2. 在 `inventory/source-manifest.json` 中追加元数据
3. **判断**新声明应该写进哪几个 wiki 页面（或排队建新页面）
4. 在相应 wiki 页面**追加**带引用的声明
5. **清空** inbox 中已处理的文件（保留 `.placeholder`）
6. 在受影响页面跑一次 lint

**你需要确认**：
- ✅ `inbox/` 已清空（除 `.placeholder`）
- ✅ `raw/` 多了对应的 `.md` 文件
- ✅ 某些 wiki 页面内容有所增长，新增声明都带引用

> 💡 **争议话题特别提示**：若新材料触及有争议的主题（例如某种方法的优劣），明确告诉 agent：「请同时在 wiki 里呈现反方证据」。否则 wiki 容易形成确认偏差——这条规则在 [AGENTS.md](AGENTS.md) 中是强制要求。

#### 🟢 场景 C：从 wiki 中找答案

**用例**：你想知道之前调研过的某件事。

**对 agent 说**：

> 「wiki 里关于『LLM-as-judge 的可靠性』是怎么说的？」

或更明确地：

> 「用 wiki-query 回答：LLM-as-judge 主要的可靠性问题有哪些？」

**agent 会做**：
1. 从该 topic 的 `_index.md` 出发找到候选页面
2. 顺着 `[[wikilink]]` 跳转聚合
3. 给出**带引用**的回答（引用形如 `[wiki: <page>]` 或 `[source: raw/...]`）
4. **仅当** wiki 中已记录缺口时，才下钻到 `raw/`
5. 若答案过程暴露了新缺口，**自动排队**一个 `wiki-update` 任务

**你需要确认**：
- ✅ agent 给的每条结论都附带引用（不带引用的结论要警惕）
- ✅ 若 agent 说「wiki 中没有这部分内容」——这是正常信号，意味着你该用 `wiki-ingest` 加新材料了

#### 🟢 场景 D：检查 wiki 健康状态

| 工具 | 检查层次 | 速度 | 何时做 |
|------|---------|------|--------|
| `lint.py` | **结构**：断链、orphan 页面、引用格式 | 秒级 | 每次 commit 前 |
| `wiki-audit` | **语义**：每条声明都能追到 raw 源 | 分钟级 | 月度 / 发布前 |

**结构性检查**（秒级、每次 commit 前必做）：

```bash
python scripts/lint.py
python scripts/validate-skills.py
```

**语义性检查**（分钟级、月度或发布前做一次）：

> 「请对 `topics/agent-eval/` 跑一次 wiki-audit」

---

### 周期性维护清单

| 频率 | 做什么 | 用什么 |
|------|--------|--------|
| **每次 commit 之前** | 结构 lint + skill 校验 | `python scripts/lint.py && python scripts/validate-skills.py` |
| **每周一次** | 检查 inbox 有无遗留 | 查看各 topic 的 `inbox/`，超过 7 天的文件要么处理要么删除 |
| **新增材料堆积后** | 反方扫描 | 对 agent 说：「请扫一遍 raw/ 里有没有反方证据被遗漏」 |
| **每月一次** | 校准 `wikis.json` 的 `stats` 字段 | 手数 `raw/` 和 `wiki/` 文件数后更新（**不会自动同步**） |
| **每季度一次** | 对生产 topic 跑 `wiki-audit` | 让 agent 验证每条声明仍可追溯到 raw 源 |

---

### 与 agent 对话的措辞模板

agent 能否正确触发对应 skill，跟措辞密切相关。下面是经过验证的句式：

| 你想做的事 | 推荐措辞 |
|-----------|---------|
| 建新 topic | 「**新建一个 topic**，主题是 X，slug 用 Y，研究问题是 Z」 |
| 加新材料 | 「**用 wiki-ingest 处理** `topics/<slug>/inbox/` 里的材料」 |
| 找答案 | 「**wiki 里**关于 X 是怎么说的？」 或 「**用 wiki-query** 回答：X」 |
| 改页面 | 「**用 wiki-update** 修复 `wiki/<page>.md` 中的 <issue>」 |
| 健康检查 | 「**跑一次 wiki-lint**」 或终端直接 `python scripts/lint.py` |
| 引用审计 | 「**对 `<topic>` 跑一次 wiki-audit**」 |

**反面例子**：避免模糊的「帮我整理一下知识库」——agent 不知道你要的是 `wiki-init` 还是 `wiki-update` 还是 `wiki-ingest`。**永远指明动词**。

---

### 何时手动改，何时让 agent 改？

| 操作 | 推荐方式 | 原因 |
|------|---------|------|
| 加新 topic 的 README 与 `_index.md` | **让 agent 做** | 涉及 `wikis.json` 注册、目录结构、模板填充——手动易漏 |
| 摄取一篇新论文 | **让 agent 做** | 规范化、归档命名、跨页面分发——agent 更稳 |
| 改一个错别字 | **手动改** | 性价比最高 |
| 重写或大改一整页 wiki | **让 agent 做** | 涉及引用、wikilink 重连——手动易漏 |
| 改 `wikis.json` 的 `stats` 字段 | **手动改** | 单纯数值 |
| 改 `AGENTS.md` 或 `CLAUDE.md` | **手动改** | 这是给 agent 看的规约，需要你斟酌字句 |

> 手动改 wiki 页面之后**务必**跑 `python scripts/lint.py`。  
> 切记：手写 `[source: this wiki, ...]` 这种**自引用**形式会被 lint 拒绝。若想表达「这是 wiki 综合」或「这是已知缺口」，请用引用块 `> **Known gap (YYYY-MM-DD):** ...` 代替（YYYY-MM-DD 用今天的日期）。

---

### <a id="faq"></a>常见问题排查（FAQ）

<details>
<summary><b>Q1：手动改了一个 wiki 页面，会有什么后果？</b></summary>

可以改，但**不推荐**。改完务必 `python scripts/lint.py`。常见踩坑：
- 写了引用但 raw 文件不存在 → `MISSING_RAW`
- 写了 `[[wikilink]]` 但目标页面不存在 → `BROKEN_WIKILINK`
- 写了 `[source: this wiki, ...]` 这种自引用形式 → **被 lint 拒绝**；改成 `> **Known gap (YYYY-MM-DD):** ...` 引用块

</details>

<details>
<summary><b>Q2：lint 报 <code>INBOX_STALE</code> 怎么办？</b></summary>

inbox 里有文件超过 7 天没处理。要么用 `wiki-ingest` 摄取，要么直接删除。`inbox/` 不是停车场。

</details>

<details>
<summary><b>Q3：lint 报 <code>UNREGISTERED_TOPIC</code> 怎么办？</b></summary>

磁盘上有 `topics/<slug>/` 目录，但 `wikis.json` 中没注册。在 `wikis.json` 的 `wikis` 数组里追加该 slug 的注册项。最简单的做法：复制一个已有条目，改 `slug` 和 `title` 即可。

</details>

<details>
<summary><b>Q4：lint 报 <code>REGISTERED_BUT_MISSING</code> 怎么办？</b></summary>

`wikis.json` 中注册了一个 slug，但磁盘上没有对应的 `topics/<slug>/` 目录。两种处理：①补创建目录（让 agent 跑 `wiki-init`）；②从 `wikis.json` 中删除该项。

</details>

<details>
<summary><b>Q5：<code>wikis.json</code> 中的 stats 数字看上去不对？</b></summary>

`stats` 字段（`raw_sources`、`wiki_pages`、`verified_claims`、`refuted_claims`）是**手动维护**的——它不会自动跟着 `raw/` 和 `wiki/` 同步。新增 / 删除材料后请记得手动更新数字（这条规则之前在 `flash-attention` topic 上踩过坑）。

</details>

<details>
<summary><b>Q6：agent 说「读不到 raw/xxx.md」？</b></summary>

很可能是 raw 文件名拼错了，或被 `wiki-ingest` 重命名了（agent 会按 `<NN>-<slug>.md` 规范重命名）。让 agent 执行 `ls topics/<slug>/raw/` 看一下实际文件名。

</details>

<details>
<summary><b>Q7：要从头搭一个新仓库，怎么把这套架子搬过去？</b></summary>

复制以下文件到新仓库根目录：

- `AGENTS.md`（核心规约）
- `CLAUDE.md`（如果你用 Claude Code）
- `scripts/lint.py` + `scripts/validate-skills.py` + `scripts/README.md`
- `.claude/skills/wiki-*/`（六个 skill 目录）

再写一个空的 `wikis.json`：

```json
{
  "hub": ".",
  "schema_version": 1,
  "wikis": []
}
```

然后对 agent 说：「新建第一个 topic，主题是 X」——它会从这里接管。

</details>

<details>
<summary><b>Q8：每次跑 lint 都看到那 8 条 warning，要消吗？</b></summary>

**不要消**。那 8 条是已知「预期警告」——把非正式评注写进了 `[source: ...]` 括号里（例如 `[source: project READMEs, surveyed 2026-06-10]`）。这是有意保留的写法。

判断标准：若新出现的 warning **数量超过 8 条**，说明真的出现了回归，要修；若仍是 8 条，就不要碰。

</details>

<details>
<summary><b>Q9：我不用 Claude Code，可以用别的 agent 跑这套吗？</b></summary>

可以。`AGENTS.md` 是 agent 中立的规约；`.claude/skills/wiki-*/SKILL.md` 遵循 [agentskills.io 开放标准](https://agentskills.io/specification)。OpenAI Codex、OpenCode、Goose、Cursor 等 30+ 工具都可以读取。详见下方 [兼容性](#兼容性) 一节。

</details>

<details>
<summary><b>Q10：能不能让 agent 自动定时维护 wiki？</b></summary>

可以，但目前需要你显式触发——本仓库不内置定时任务。可行的做法：
- 在 CI（如 GitHub Actions）里跑 `python scripts/lint.py --json`，失败时阻断 PR
- 用你 agent 客户端自带的「定时执行」功能（如 Claude Code 的 `/loop` 命令）触发 `wiki-audit`

</details>

---

读到这里，你已经掌握 95% 的日常工作流。剩下的 5% 进阶用法（lint 错误码全集、CLI 标志、agentskills.io frontmatter 字段……）见下方的 [使用指南](#使用指南) 和 [CLI 参考](#cli-参考)。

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