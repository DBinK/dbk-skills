---
name: dbk-skills-dev
description: Agent Skill 的全生命周期开发：从零创建新技能、把现有工作流沉淀为技能、修改或扩充已有技能、迭代改进技能行为与输出质量、修复不触发或误触发的技能、优化 description 触发准确率、评估与打包。当用户想创建、改动、迭代任何 skill，或反馈某个 skill 触发不准/效果不好时使用。不适用于只是调用或加载技能、不涉及创建与修改的任务。
license: MIT
compatibility: 需要网络访问 agentskills.io；评测脚本需 Python 3.10+（推荐 uv），触发实测以 pi CLI 为例、行为质量对照实测以 omp CLI 为例；校验可用 `uvx --from skills-ref agentskills`（也可本地安装）
metadata:
  author: DBinK
  version: "0.6.0"
---

# Skill Dev

Agent Skill 的全生命周期开发：创建、修改、迭代、评估与打包。

> 规则优先级：**个人补充规则 > 在线规范（llms.txt 及其页面） > 本文件其余内容**

> **写作哲学：自明性（Self-Explanatory）**
> 信息本身自带完整语义，不依赖前期对话或口头补充，Agent 仅凭技能正文即可准确理解概念、规则与边界；精简是去掉可推导细节与重复论述，而不是省略关键语义。

## 个人补充规则（优先级最高）

- **自明、简洁与正向写作**：
  - 用正向指示描述“在什么条件下做什么、做到什么标准”。
  - 只写 Agent 无法自行推导的契约、边界、实测踩坑与已确认需求；常规操作与可推导步骤留白。
  - 每条规则只在一处主述，其他位置用指针引用；多条件归类优先写成自上而下、命中即停的互斥决策表。
  - 涉及数值阈值或参数时，以实测结果定值。
- **版本号更新**：`metadata.version` 使用 semver。首次引入设为 `0.1.0`；影响 agent 行为的内容变更（description、规则、compatibility 等）bump minor（如 `0.1.0` → `0.2.0`）；纯格式/无行为变化 bump patch（如 `0.1.0` → `0.1.1`）。是否 bump 由用户决定，不强制。
- **跨技能引用格式**：正文中提到其他技能时统一写成行内代码 `/skill:<skill-name>`（例如 `/skill:dbk-pr-feedback`），不写裸名。
- **`evals/trigger-queries.json` 与 `evals/bench.json` 是可选产物**：不要因为"在做技能开发"就自动创建它们，也不要把创建它们当成开发流程的必做项。目标仓库没有时不要主动补建；仅在需要验证触发率、或做行为质量对照回归时按需创建与运行。

## 核心原则：llms.txt 是唯一事实标准

**https://agentskills.io/llms.txt 是本技能的唯一事实标准。** 它提供全部官方文档的活索引，所有格式规则都以它及其指向的页面为准。不要凭记忆或本文件里的示例写技能——永远先拉取 llms.txt 获取索引，再按需拉取对应页面。如果本文件内容与拉取的文档冲突，一律以拉取到的文档为准——个人补充规则除外。

## 工作流

### 1. 加载文档索引

先拉取 `https://agentskills.io/llms.txt`，确认当前可用页面列表。

### 2. 拉取需要的页面

根据任务拉取对应页面（具体 URL 以第 1 步的索引为准）：

| 任务                       | 拉取                                                                                                                  |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| 任何创建 / 编辑 / 格式问题 | `specification.md` —— 格式规范：SKILL.md frontmatter、name/description 约束、目录结构、可选目录、渐进式披露、文件引用 |
| 第一次做 / 最小示例        | `skill-creation/quickstart.md` —— 一个最小的可用技能                                                                  |
| 设计技能内容               | `skill-creation/best-practices.md` —— 范围界定、控制力度、指令模式、gotchas、模板                                     |
| 验证技能是否好用           | `skill-creation/evaluating-skills.md` —— 测试用例、evals/evals.json schema、对照组运行、评分、迭代循环             |
| 优化触发准确率             | `skill-creation/optimizing-descriptions.md` —— 触发评估查询、调优 `description`                                       |
| 打包可执行代码             | `skill-creation/using-scripts.md` —— 如何设计和打包脚本                                                               |
| 给 agent/客户端加支持      | `client-implementation/adding-skills-support.md` —— 仅当任务是关于客户端而非技能时                                    |

任何涉及 SKILL.md 格式本身的任务都要拉 `specification.md`。新建技能时至少要拉 `specification.md` 和 `best-practices.md`；任务需要时再拉其他页面。

### 3. 创建、编辑或迭代技能

按拉取到的实时规范执行，并遵守以下约束：

- `description` 只聚焦触发信号（技能**做什么**、**何时用**与用户真实会说的话）；执行规则与范围留在正文。
- 采用渐进式披露：主 `SKILL.md` 保持精简，低频或长细节拆入 `references/` 按需读取。
- 编辑已有技能时：保留原 `name`，不改父目录名；除非路径只读，否则在原位置修改。

### 4. 校验

查看刚拉取的 `specification.md` 中当前的校验工具（例如 `skills-ref validate ./my-skill`），可用则运行——本机没装时用 `uvx --from skills-ref agentskills validate ./my-skill`（旧版或本地安装为 `skills-ref validate ./my-skill`）免安装直接跑。它会检查 frontmatter 是否合法、是否符合命名约定。如果没有校验工具，就对照规范手工复核 frontmatter 约束。

### 5. 测试与迭代

**迭代是常态而非收尾**：技能第一次写完往往不是最终形态，要在真实使用中持续打磨。

- 用户反馈技能"没触发""误触发""效果不好"时，先定位问题类型：
  - 该触发没触发 / 不该触发却触发 → 按 `optimizing-descriptions.md` 调 `description`（触发评估查询 + train/validation 循环）
  - 触发了但输出质量差 → 按 `evaluating-skills.md` 的 eval 工作流：写 2-3 个真实测试提示词，带技能与不带技能（`none`）或旧版技能（`baseline`）对比运行，评分并迭代
- 每次用户纠正了技能的行为，把纠错沉淀回 SKILL.md 的注意事项或对应步骤，避免重复犯错。

#### 触发率实测

仓库里已有 `evals/trigger-queries.json` 时，用 `scripts/run_trigger_eval.py` 跑：

```bash
uv run scripts/run_trigger_eval.py <skill>/evals/trigger-queries.json <skill-name> --runs 1
```

`scripts/run_trigger_eval.py` 是一份可照抄的示例，以 pi 为例。脚本要求 Python 3.10+（`uv run` 会按脚本内的 PEP 723 元数据自动挑解释器，也可直接用任意 3.10+ 的 `python3`）。触发标志是"agent 真的读了技能正文"，换客户端要改的两处写在脚本开头的 docstring 里。

几条实测纪律：

- **先粗筛再确认**：`--runs 1` 只用于找可疑项；判定回归需对新旧两版同口径各跑多次，或至少对结果发生变化的条目补 `--runs 3`。
- **客户端之间不可比**：同一技能在不同客户端或模型下分数差异很大，前后对比必须固定同一客户端。
- **改完边界要复跑正例**：往“不适用”补误触发场景有时反而会吸引命中，每次改 `description` 后正负例都要重跑。
- **整批全 0 先查客户端报错**：常见原因是客户端未注入技能，或 API 报错（如额度不足）导致脚本输出状态标记为 `ERR`。

#### 行为质量对照实测（可选）

需要验证新 Skill 或规则迭代对 Agent 实际行为（工具调用、文件副作用、回复质量）的影响时，在独立临时沙箱中做对照组实测（无技能 `none` / 原版 `baseline` / 新版 `new` 按需组合）。默认参考实现面向 `omp` CLI，详见 [references/omp-benchmark.md](references/omp-benchmark.md) 与 [scripts/run_omp_bench.py](scripts/run_omp_bench.py)。

### 6. 打包与呈现

- **本地安装产物**：如果用户想要可安装的归档产物，查看规范中当前的打包约定（例如 `.skill` 文件），按约定产出。
- **GitHub 与 skills.sh 分发**：存在嵌套分类目录（如 `skills/<分类>/<skill名>`）的仓库，可在根目录配置 [`skills.sh.json`](https://www.skills.sh/docs/customize) 定义分组；已有该文件时，新增、改名或删除技能需同步更新。README 顶部可按需添加 `[![skills.sh](https://skills.sh/b/<owner>/<repo>)](https://skills.sh/<owner>/<repo>)` 徽章。

## 按需参考

- 在同一仓库开发多个相关技能、需要共享同一套规则或提供多个入口时，读取 [references/composition.md](references/composition.md)。

## 范围护栏

- 如果用户问的是**使用**技能（调用、加载），而不是**创建/修改/迭代**技能，本技能不适用。
- 如果用户问的是某个具体产品的技能系统（如 VS Code、Claude Code、Copilot），拉取的规范页面可能涵盖发现路径——但产物格式仍需符合标准 Agent Skills 规范。
