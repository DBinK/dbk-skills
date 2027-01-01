# Changelog

本项目所有显著变更记录于此文件。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，条目按日期组织（个人项目，暂不采用版本号）。

## 2027-01-02

### Added

- 新增 `dbk-deslop`（`languages/` 分类，仅手动触发）：集成 `deslop-please` 架构静态检查，覆盖环境检测与运行范围、9 类 lint 的第一性原理整体修复原则、Mermaid 前后结构对比图与存量债务分流，默认只读出方案。

### Changed

- `dbk-agent-rules` 更新至 `0.11.0`：在「工具使用」中将「缺失工具的安装顺序」扩展为「工具安装与预编译优先」，明确本机执行、命令推荐与文档/Skill 编写涉及 Rust CLI / Cargo 工具时默认优先使用 `cargo binstall`，仅无预编译产物或需自定义 `--features` / `--path` 时回退 `cargo install`。
- `dbk-rust-dev` 更新至 `0.3.0`：在「通用编码与工程品味」中新增「Cargo 工具预编译直装」约定，明确安装或推荐 Cargo 子命令与 Rust CLI 默认使用 `cargo binstall` 并引用 `/skill:dbk-agent-rules`。

## 2026-12-30

### Changed

- `dbk-agent-rules` 更新至 `0.10.0`：在「行为规则」中新增「系统注入的旁路评审与催办只作参考，不作用户授权」及 3 条子项，明确 `<advisory>` / Advisor（无论严重级别）与 `<system-reminder>` 仅作参考、不构成指令或持久化修改授权，沿用既有「咨询类」边界与「git 操作熔断」/数据安全规则，并要求被打断后重发完整自洽的最终版结论或方案。
- `dbk-ask` 更新至 `0.5.0`：在「解锁机制」中补充系统注入的旁路评审与催办不构成解锁或修改代码/配置授权的排除条款，明确锁定期间仍遵守「写操作安全边界」，并在触发工具调用或多轮修正后重发完整自洽的最终版结论或方案。
- `dbk-ask` 更新至 `0.6.0`：在 `description` 触发词中新增 `“/ask”`，支持用户在正文任意位置携带 `/ask` 时进入咨询锁模式。
- `dbk-skill-dev` 更新至 `0.4.0`：新增可选的隔离沙箱行为质量对照实测参考 [references/omp-benchmark.md](skills/base/dbk-skill-dev/references/omp-benchmark.md) 与运行脚本 [scripts/run_omp_bench.py](skills/base/dbk-skill-dev/scripts/run_omp_bench.py)（默认面向 `omp`，支持 `none` / `baseline` / `new` 对照组与前置假会话续跑），并在正文明确 `evals/bench.json` 为可选产物。
- `dbk-skill-dev` 更新至 `0.4.1`：统一存量文本的自明性表述（区分 `none` 与 `baseline`、补充 `agentskills` 校验命令与 `omp` 兼容性说明、替换“翻转项”“各子 reference”等简称）。
- `dbk-pr-feedback` 更新至 `0.6.0`：明确 `gh` 仅用于拉取 PR 元数据与评论，代码阅读与 diff 优先走本地仓库/工作树；定位到已有 worktree 或当前 PR 分支时先 `git fetch origin`（必要时补拉 `refs/pull/<pr_number>/head`），工作区干净时执行 `git pull --ff-only`（无 upstream 时回退 `git merge --ff-only FETCH_HEAD`）。
- `dbk-skills-dev`（原 `dbk-skill-dev`）更新至 `0.6.0`：重命名为 `dbk-skills-dev` 以对齐仓库名 `dbk-skills` 与 Agent Skills 复数命名，同步更新目录名、`name`、`AGENTS.md`、`README.md`、`skills.sh.json`、`/skill:dbk-agent-rules` 及内部脚本/参考路径。
- `dbk-pr-feedback` 更新至 `0.8.0`：快进前的干净检查改为 `git status --porcelain -uno`，通用地忽略未跟踪文件（远端同名文件冲突由 Git 自动拒绝），避免无关未跟踪文件误拦本地快进。
- `dbk-pr-verify-fixes` 更新至 `0.5.0`：同步将快进前的干净检查明确为 `git status --porcelain -uno`，避免未跟踪文件误拦本地快进。
- `dbk-pr-feedback` 更新至 `0.7.0`：在开篇写操作约束中显式豁免干净工作区的快进同步；明确工作区干净且可快进时必须先快进更新本地工作树再读取文件，仅在脏工作区或分叉时改读 `FETCH_HEAD`。
- `dbk-pr-verify-fixes` 更新至 `0.4.0`：在「核心纪律 → 只读核查」中显式豁免干净工作区的快进同步，并在第 2 节强制要求先快进本地工作树再读取文件（同时补齐标题前空行）。
- `dbk-pr-verify-fixes` 更新至 `0.3.0`：新增「定位并同步目标代码」步骤，与 `dbk-pr-feedback` 对齐——先查找当前目录或已有 worktree，执行 `fetch` + 快进同步后直接基于本地代码与 `git diff` 核对修复状态。
- `dbk-pr-submit-review` 更新至 `0.3.0`：第 3 节核对 diff 行号坐标时，优先复用已同步的本地仓库/工作树执行 `git diff`，无本地仓库或未同步时再回退 `gh pr diff`。
- `dbk-git-worktree` 更新至 `0.3.0`：在建树 `fetch` 后新增本地默认分支同步检查——可安全快进时自动快进并告知用户，工作区脏、分支分叉或被其他工作树占用时提醒用户而不擅自 reset/stash；`reference/worktrunk.md` 的 `[pre-switch]` 钩子改为快速失败且不阻塞切树（无 `origin` 跳过、禁交互、超时 3~5 秒、失败仅告警）。
- `dbk-skill-dev` 更新至 `0.5.0`：在「个人补充规则」中新增「跨技能引用格式」，规定提到其他技能时统一写成行内代码 `/skill:<skill-name>`（示例使用本仓库的 `/skill:dbk-pr-feedback`）。

## 2026-12-27

### Changed

- `dbk-agent-rules` 更新至 `0.9.0`：在「工具使用 → 现代化命令行工具」表中补充 `powershell.exe（Windows）` → `pwsh`（PowerShell 7；未安装或需 5.1 专属兼容时回退）。

## 2026-12-24

### Changed

- `dbk-skill-dev` 更新至 `0.3.0`：在顶部新增「写作哲学：自明性（Self-Explanatory）」总纲；在「个人补充规则」中新增「自明、简洁与正向写作」准则（正向指示、留白可推导细节、单一主述与互斥决策表、参数实测定值）；将第 3 步 `description` 说明收紧为正面归属划分；在 `## 范围护栏` 前新增 `## 按需参考`，收录 [references/composition.md](skills/base/dbk-skill-dev/references/composition.md)（同仓库多技能共享契约/多入口组织模式）；并按上述准则精简开篇、`### 1`、`### 3`、触发实测纪律与 `skills.sh` 分发说明中的重复及可推导内容。

## 2026-12-22

### Changed

- `dbk-tech-doc` 更新至 `0.3.0`：在「正向写作模式」中新增「设计留白实现，只讲清机制与契约」，明确设计文档聚焦职责边界、接口契约、核心数据流/状态流转与关键不变量，仅在核心难点或主要风险位于底层实现时展开局部机制；同步更新「失败模式清单」，补充对提前展开非核心风险实现细节的自检。

## 2026-12-18

### Changed

- `dbk-agent-rules` 更新至 `0.8.0`：在「行为规则」中新增「表达哲学：自明性（Self-Explanatory）」，要求回复与产出仅凭自身信息即可被准确理解。
- `dbk-tech-doc` 更新至 `0.2.0`：确立「自明性（Self-Explanatory）」作为贯穿全文的写作哲学；在「正向写作模式」中新增「表述自明」「单一主述位置」，并在「方案写“决策、取舍与边界”」中排除阶段性 PR 拆分；在「失败模式清单」中新增跨节重复论述/复述表格、未解释缩写/裸代号/黑话两条自检项。

## 2026-12-14

### Added

- 新增 `dbk-tech-doc`（`base/` 分类）：技术文档与方案写作规范，聚焦核心痛点、结论决策与 Before/After 变化，先核查一手事实再成文，并提供失败模式自检清单。

### Changed

- `dbk-agent-rules` 更新至 `0.7.3`，在「相关技能路由」表中补充 `dbk-tech-doc`。

## 2026-12-03

### Added

- 新增 `dbk-diff-simplify`（`git-workflow/` 分类，仅手动调用）：从需求出发重审一组 Git 改动，用于多轮评审或补丁式修复后的整体整理。默认以 `HEAD` 为基线审视含暂存与未跟踪文件在内的未提交改动，也接受任意提交引用作比较基线。产出完整推荐方案与取舍依据，默认只读，明确授权后才编辑文件。基线只用于定位差异，不作回退目标。
- 新增 `dbk-pr-inbox`：按当前 GitHub 账号盘点待我评审的 PR 和我提交的 PR 上待处理的意见，支持按组织或仓库筛选。

### Changed

- `dbk-agent-rules` 更新至 `0.7.1`，补充 PR 评审待办的技能路由。

## 2026-11-29

### Added

- 新增 `dbk-boost`（`base/` 分类）：仅显式调用的劲儿大模式（仅通过提示词/斜杠命令 /dbk-boost 显式调用，不自动触发），解除模型对 token 预算的心理约束，禁止以省调用为目的跳过验证，上下文压缩后模式仍生效。

## 2026-12-07

### Removed

- 移除 `dbk-doc-style`：规则过细且与 `dbk-agent-rules`、`humanizer-zh` 等现有技能重叠，精简上下文并同步清理仓库引用。

### Changed

- `dbk-agent-rules` 升级至 `0.7.2`：从「相关技能路由」表中移除 `dbk-doc-style`。

## 2026-12-02

### Changed

- `dbk-agent-rules` 升级至 `0.7.0`：在「数据安全 → 彻底删除」中新增**可自动重建的缓存与构建产物豁免**——跨语言通用的编译缓存、依赖与虚拟环境目录、测试覆盖率/临时报告产物在排障或清理时可直接 `rm -rf`，无需进回收站或额外确认（仍须保证路径明确、变量非空且不波及源码、配置与用户数据）。
- `dbk-pr-feedback` 升级至 `0.5.0`：
  - **收紧「修复价值」裁决标准**：优先明确表态为「必须修 / 建议修 / 不修」，尽可能少用「可选」；明确低成本、低风险、收益高/尚可的良性改进直接判「建议修」。
  - **规范「可选」灰色地带与三维度分析**：仅在灰色地带（包括但不限于超出本次 PR 职责、方案权衡 Trade-off、高收益伴随中高成本/风险、依赖未定稿外部前提）使用「可选」，且强制附带 **成本 / 风险 / 收益** 三项分析。
  - **二级标题统一前置状态标签**：评估笔记标题统一采用 `## <序号>. [<必须修|建议修|可选|不修>] <摘要>` 格式。
- `dbk-pr-submit-review` 升级至 `0.2.0`：
  - **自动判定 Review `event`**：保留条目含「必须修」时默认提交 `REQUEST_CHANGES`，全为「建议修/可选」时用 `COMMENT`，用户明确批准时用 `APPROVE`；若为 PR 作者本人则自动降级为 `COMMENT`。
  - **强制填写结构化总评（`body`）与对齐标签格式**：每次 Review 必须填写顶层总评（整体评价、问题统计与跨文件/无具体行号归属的意见），不再留空；内联评论标题同步采用 `## <新序号>. [<必须修|建议修|可选>] <摘要>`。

## 2026-12-01

### Changed

- `dbk-upstream-conflict` 升级至 `0.4.0`：在主动合并前新增 **Stack PR 前置检查**——通过 `gh pr view` 检查当前分支关联 PR 的 `baseRefName`；若命中 Stack PR（base 非主分支），先核实父 PR 状态（OPEN 时合并 `<remote>/<baseRefName>`，MERGED 时停下提醒切回 `main` 并警惕 squash merge 假冲突），避免直接跨级合并 `main` 破坏堆叠分支。

## 2026-11-30

### Added

- 新增 `dbk-rust-dev`（`0.1.0`）：Rust 日常开发约定与工程实践。首批沉淀「多仓库私有依赖本地快速联调」规范：优先在根 `Cargo.toml` 末尾添加 `[patch]` 保持显式可见，要求 URL 精确匹配与多 crate 仓库全量覆盖，提供 `--config` 临时文件备选方案，并明确提交前还原收尾。

### Changed

- `dbk-rust-dev` 升级至 `0.2.0`：新增「通用编码与工程品味」章节，涵盖 `pub(crate)` 优先、依赖与 feature 克制、通用库选型原则（轻量/纯 Rust 优先、复用依赖图）、错误处理与原子落盘安全、中文注释与契约。
- `dbk-rust-gates` 升级至 `0.4.0`：在 commit / push 前门禁新增「拦截本地路径 `[patch]` 误提交」检查，当 `Cargo.toml` 或 `.cargo/config.toml` 包含指向本地路径的 `[patch.*]` 段时阻断提交并提示移除。
- `dbk-agent-rules` 升级至 `0.6.1`：在「相关技能路由」表中新增 `dbk-rust-dev`。

## 2026-11-27

### Changed

- `dbk-agent-rules` 升级至 `0.6.0`：
  - **新增「自建临时产物清理（豁免）」条款**：明确位于系统临时目录（`/tmp`、`$TMPDIR`）下、确认由当前会话 Agent 自己新建的临时文件或目录，排查或验证结束后可直接用 `rm -rf` 原子清理，无需进回收站或确认；同时保持对既有文件（含 `/tmp` 下已存在路径）的回收站硬保护。

## 2026-11-17

### Changed

- `dbk-agent-rules` 升级至 `0.5.0`、`dbk-ask` 升级至 `0.4.0`：
  - **精确界定咨询/讨论期的写操作边界**：再次强调在用户询问或讨论期间、未明确要求动手前，严禁对代码（含当前工作区、关联依赖的本地项目/仓库及环境配置）做任何持久化修改。
  - **显式豁免临时隔离区探查与常规缓存**：明确允许在 `/tmp` 等临时隔离目录创建/解压文件、运行会产生常规缓存的只读/验证命令，以及步骤结束前可原子恢复原状的临时验证，避免监督机制将查证事实的操作误判为越界改代码。

## 2026-11-12

### Changed

- `dbk-pr-feedback` 升级至 `0.4.0`：
  - **细化「修复价值」裁决标准（拒绝吹毛求疵与偏离设计，保留低成本正收益改进）**：明确按改动成本与实际收益裁决——仅改少量代码或文档/注释且能切实提升可读性、准确性的小改进正常保留；而无实际收益的吹毛求疵（个人风格偏好、极端假设防御、过度抽象）与偏离既定设计或改动边界（Scope Creep）的意见，即使代码事实成立也直接判为「不修」。
  - **强化写操作硬熔断与定夺阶段隔离**：在总则与第 5 步明确，本技能执行与定夺期间唯一允许写入的文件是 `./notes/review/` 下的评估笔记；当用户仅对条目给出定夺表态而未下达明确的“开始改代码/执行修复”指令时，只更新评估笔记并停下等待，绝不擅自修改业务代码。
- `dbk-ask` 升级至 `0.3.0`：
  - **新增「拒绝闭门造车，优先参考网上现有方案」原则**：在涉及技术选型、架构设计、新功能方案、疑难杂症或最佳实践讨论时，引导 Agent 主动使用文档与搜索工具调研业界成熟方案并做对比借鉴；纯本地代码局部逻辑追问则直接结合本地代码解答。

## 2026-11-10

### Changed

- `dbk-ask` 升级至 `0.2.0`：
  - **允许方案与记录文档写入**：明确经用户要求或为沉淀讨论成果时，允许创建或编辑方案文档、设计草稿、讨论笔记（Markdown/notes 等非业务代码文件）；业务代码与配置仍严格受锁保护。
  - **状态指示器文案微调**：底部状态标识明确区分代码保护与文档沉淀（`未经确认不会修改任何代码（允许记录方案文档）`）。

### Added

- 新增 `dbk-ask`（`0.1.0`）：咨询与方案探讨安全锁。用于在纯技术咨询、方案讨论或代码疑问场景下，建立强约束的“只讨论、不修改”心智锁。
  - **客观求知与反谄媚**：明确用户的疑问是正常技术探讨，严禁解读为质问/批评/反讽，严禁机械道歉与过度防御。
  - **写操作硬熔断与原子验证**：严禁持久化改动代码与配置；允许只读工具探测；允许在步骤结束前自动恢复原状的临时原子验证。
  - **显式锁状态指示器与解锁协议**：锁定期间每次回答底部输出 `🔒 [dbk-ask: 咨询锁已激活]`；仅在用户明确拍板行动（如“方案可行，开始改吧”）或显式解除时解锁。

### Changed

- `dbk-agent-rules` 升级至 `0.4.0`：
  - **commit 规范与语言约定**：明确经用户授权提交 commit 时，提交信息格式与语言优先沿用项目既有习惯（Git 提交历史、主 README/CONTRIBUTING 或主要代码注释语言）；无明确参考时兜底遵循 Conventional Commits 规范并使用中文。
  - 在「相关技能路由」表中新增 `dbk-ask`，覆盖“纯咨询/方案讨论/防乱改与反问锁”场景。

## 2026-11-05

### Changed

- `dbk-rust-gates` 升级至 `0.3.0`：
  - **优先使用 `cargo-nextest` 运行测试**：在受影响测试阶段，检测到环境存在 `cargo-nextest` 时优先采用其运行单元与集成测试（提供用例级进程隔离与高并发加速）。
  - **Doctest 独立补充机制**：鉴于 `nextest` 不支持文档测试，明确涉及公共 API 或文档测试时使用 `cargo test -p <pkg> --all-features --doc` 独立补充。
  - **平滑回退与安装推荐**：未安装 `cargo-nextest` 时平滑回退到原生 `cargo test` 模板，并在门禁收尾时向用户轻量建议运行 `cargo binstall cargo-nextest`。

## 2026-10-27

### Changed

- `dbk-pr-feedback` 升级至 `0.3.1`：
  - **评估笔记模板新增可选「改动目标」**：在报告开头允许以 1～2 句话阐述本次改动的核心目标与验收边界，作为裁决意见是否越界（Scope Creep）的准绳；在评估孤立代码片段或上下文自明时可直接省略。

## 2026-10-26

### Changed

- `dbk-agent-rules` 升级至 `0.3.2`：
  - **拟定外发文案统一用代码块**：在行为规则中明确为用户起草给他人、群聊、工单或 PR 评论等供直接复制发送的内容时，禁止使用 `>` 引用块，必须包裹在 Markdown 代码块（` ```markdown ` 或 ` ```text `）中，方便一键复制纯文本。

## 2026-10-22

### Changed

- `dbk-doc-style` 升级至 `0.2.0`：
  - **杜绝过度推演与论辩式说理**：在结构规范中明确技术规约只呈现最终定稿状态，严禁把思考过程和辩论痕迹（如“为什么不按类别分入口”、“讨论过的被否决方案”）写成正文主干，决策背景仅允许在附录极简收录。
  - **去聊天式表达**：修正原“口语化”容易被曲解为“随意口语”的问题，明确区分去公文腔与去聊天感。严禁将口头对齐、导购式喊话（“先看总表”、“先对齐三个词”）与随口吐槽带入正文，并在对照表中补充示例。

## 2026-10-19

### Added

- 新增 `dbk-pr-submit-review`：Reviewer 视角的 PR 评审意见提交技能（仅显式调用触发）。读取 `./notes/review/` 下已定夺的评估笔记，剔除不反馈条目后重新连续编号，保留 `## <序号>. <摘要>` 及下方三个小节的原格式，核对目标 PR 的 diff 行号后通过 `gh api .../pulls/{pr}/reviews` 一次性批量提交为内联评论。

### Changed

- `dbk-pr-feedback` 升级至 `0.3.0`：
  - **支持任意来源意见**：按「对话与上下文指定 → 用户指定其他 PR → 默认当前分支关联 PR 未处理意见（GraphQL `reviewThreads` 过滤 `isResolved == false`）」三级优先级获取意见。
  - **新增目标代码定位与同步策略**：按「当前工作区（落后则安全拉取）→ 本地已有 Worktree → `git fetch` + 临时只读 Worktree → 在线 API / 浅克隆」四级顺序确保基于目标 PR 的最新代码核实事实。
  - **评估笔记规范与边界收敛**：要求提及评估文档时始终输出绝对路径，模板增加 `- **位置**` 坐标并采用角色中立的客观陈述口吻，技能边界收敛为只做到产出并定夺评估笔记为止，收尾提示分流至 `dbk-pr-execute-reply`（作者视角）或 `dbk-pr-submit-review`（Reviewer 视角）。
- `dbk-pr-execute-reply`、`dbk-pr-commit-reply` 升级至 `0.2.1`：在 `description` 与正文开头明确“作为 PR 作者”的身份前提，在开头简介与授权前提中补齐“重新请求评审”环节，并在不适用边界中与 Reviewer 视角的 `dbk-pr-submit-review` 区分。
- `dbk-agent-rules`（升至 `0.3.1`）相关技能路由表补齐 `dbk-pr-execute-reply`、`dbk-pr-commit-reply` 与 `dbk-pr-submit-review`。
- `AGENTS.md` 注意事项补充“版本号 bump 与 `CHANGELOG.md` 联动更新”及同步检查 `dbk-agent-rules` 技能路由表的要求。

## 2026-10-13

### Added

- `dbk-agent-rules` 新增 `references/global-setup.md`：给出写进全局指令文件的文本、各客户端位置表（Codex、opencode、Claude Code、pi）与 Agent 行动准则——先说清改哪个文件、写什么内容，用户确认后再动手，已有内容时追加不覆盖，写完告知如何撤销。SKILL.md 只放一段指针，避免加厚常驻上下文。实测背景：纯靠 `description` 时「解释财务报表」「查日程」这类请求在四版措辞下都落在 0–20%（每版 3–5 轮），只有全局指令强制能稳定拉起，代价是连「嗯，好的」这类没有请求的消息也会加载本技能。

### Changed

- `dbk-agent-rules` 按 `dbk-doc-style` 规范校准标点与措辞：正文 15 处全角分号改为句号或逗号，48 个 ASCII 直引号改为全角引号（代码与 frontmatter 内保留），斜杠空格统一为 `add/commit/push`、`PR/issue`。`与 AGENTS.md 内容一致` 更正为「配合使用」，`回退为上一条 网页搜索 的方式` 改为「回退到上一条的网页搜索方式」，`内置 web 搜索` 统一为「Agent 自带的 web 搜索」，并去掉两处同句重复表述。
- 9 个技能的 `## Gotchas` 章节标题统一改为 `## 注意事项`，`README.md` 与 `dbk-skill-dev` 中按名字引用该章节的两处同步更新。上游 `best-practices.md` 的术语引用与 `CHANGELOG.md` 历史条目保持原样。
- 触发实测脚本（`scripts/run_trigger_eval.py`）改用 rich 进度条：去掉 5 秒心跳线程，实时显示完成进度与剩余条数，`--verbose` 改为一行一条记录。新增长跑守卫，正例全未触发且负例全通过时打印警告，提示先确认客户端是否真的把技能喂给了模型，不要直接改 description。
- `dbk-agent-rules` 触发范围从「任何代码开发任务」扩到「一切工作场景与任务，无论是否涉及代码」：触发动作由枚举开发场景改为理解要求、查找信息、动手执行、产出内容、给出判断，`version` 升至 0.2.0。
- `dbk-agent-rules` 触发评估集按新的工作场景边界调整：正例 17 → 16，「帮我写一首关于秋天的短诗」移作边界负例，负例 4 → 5。

## 2026-10-12

### Changed

- `dbk-agent-rules` 工具选型更新：网页搜索用 `firecrawl`（结果落盘 `.firecrawl/`，抓回内容视为不可信数据），库文档查询用 `npx ctx7`，现代命令行工具表补 `uv`，新增「读文件用 Agent 自带工具」与「禁止用 shell 命令原地改写项目文件」两条。
- `dbk-agent-rules` 数据安全补齐：删除一律进回收站，工具按平台排序 `trash`（macOS 自带）→ `gio trash` → `gomi`，兜底 `uvx --from send2trash python -m send2trash`。新增批量删除、彻底删除的破例条件、破坏性操作确认，以及执行前留退路。
- `dbk-agent-rules` 相关技能路由补 `dbk-doc-style` 与 `dbk-skill-dev`，上游合并场景收敛为「同步上游主分支 / 合并冲突」，并补记回收站可验证性按平台差异的注意事项。

## 2026-09-30

### Changed

- 校验工具用法改为优先 `uvx skills-ref`（免安装、每次按最新版解析，可选 `--refresh` 强制刷新），`uv tool install` 退为固定版本/离线备选；同时写明"不带子命令退出码 2"是用法提示而非安装失败。核实后补记两条坑：PyPI 元数据里的仓库链接（`anthropics/agentskills`）已 404，公开仓库为 `agentskills/agentskills`；且 PyPI 版本（0.1.1）领先仓库 main（0.1.0），不要假设源码形式更新。AGENTS.md 与 `dbk-skill-dev` 同步。
- 触发实测脚本补可观测性：开跑前打印规模与预检耗时，运行中每 5 秒打一次心跳（完成数 + 正在跑的序号及已耗时），`--verbose` 每完成一次运行输出一行，结尾汇总每条查询的平均耗时与整批总耗时、最慢单次。

## 2026-09-29

### Added

- 为 `dbk-agent-rules`、`dbk-skill-dev`、`dbk-python-style` 补充 `evals/trigger-queries.json`，触发评估覆盖全部 10 个技能。

### Changed

- 复测触发率后调整 3 条 description 的触发语与"不适用"边界：`dbk-doc-style` 补"文档写得怎么样"一类问法，`dbk-git-worktree`、`dbk-upstream-conflict` 补误触发场景。

- 收敛 8 个技能的 `description`：统一为"做什么 + 何时用 + 不适用"，把原先夹带的流程、规则与机制说明移回正文，并补上"不适用"边界。涉及 `dbk-upstream-conflict`、`dbk-pr-feedback`、`dbk-rust-gates`、`dbk-git-worktree`、`dbk-skill-dev`、`dbk-pr-commit-reply`、`dbk-agent-rules`、`dbk-python-style`。
- `dbk-pr-commit-reply`、`dbk-pr-execute-reply`：逐条回复评审意见后新增"重新请求评审"步骤——用 `gh api` 把留下意见的人类 reviewer 重新加回评审请求，汇报与 Gotchas 同步补充机器人跳过、重复请求等要点。
- `dbk-git-worktree`：修正 description 中的拼写 `swtich` → `switch`。
- `dbk-upstream-conflict`：新增主动调用入口——显式调用且无其他指令时，默认从上游拉取主分支合并进当前分支；description、正文默认流程与触发评估查询同步覆盖该场景。
- `dbk-doc-style`：中文正文不用分号 `；` 的规则覆盖全部用法——连接并列分句与分隔句内并列成分都在内，附并列成分改顿号的例子；检查清单的改写方式同步对齐。
- `dbk-skill-dev`：触发实测脚本（`scripts/run_trigger_eval.py`）要求 Python 3.10+——加 PEP 723 元数据与解释器版本守卫，调用方式统一为 `uv run`，去掉 3.9 兼容写法；AGENTS.md 与技能正文同步更新。
- 触发实测的"整批全 0"补充实测结论：先查客户端自身报错（遇到过 provider 返回 402 额度不足），不要先怀疑 description；脚本 docstring 与 `dbk-skill-dev` 正文同步更正。

## 2026-08-25

### Added

- 新增 `dbk-doc-style`：项目文档文风检查与生成（中英文规范、去冗余、读者边界）。
- 新增 `CHANGELOG.md`。

### Changed

- 重写 README：新增核心理念章节（指令分型、熔断、先评估再动手、质量门禁、经验沉淀），补全技能列表并加链接；开头定位改为"供他人直接使用或参考借鉴"。

## 更早

### Added

- 初始版本：`dbk-agent-rules`、`dbk-skill-dev`、`dbk-python-style`、`dbk-rust-gates`、`dbk-git-worktree`、`dbk-upstream-conflict`、`dbk-pr-feedback`。
