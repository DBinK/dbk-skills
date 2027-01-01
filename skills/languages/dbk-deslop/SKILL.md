---
name: dbk-deslop
description: 运行 deslop-please 检查代码架构坏味道（深模块、窄接口），并从第一性原理给出整体重构方案。仅在用户显式调用 dbk-deslop（或 /dbk-deslop）时使用；不要从一般对话上下文自动触发。
license: MIT
compatibility: 需要本机已安装 deslop-please CLI
metadata:
  author: DBinK
  version: "0.1.0"
---

# 架构去臃肿（deslop-please）

遵循 **深模块、窄接口**（*A Philosophy of Software Design*），用 `deslop-please` 暴露结构坏味道，从第一性原理做整体设计修复，**禁止为了消告警而机械挪代码、拆碎函数或堆砌无意义的转发层**。

## 1. 环境检查与运行

1. 先检查 `deslop-please --version`。未安装时提示用户通过 `cargo binstall deslop-please` 安装并停止，不擅自安装。
2. 按用户指定的范围运行：
   - 支持指定单个 crate/包/模块（`deslop-please <crate_or_mod>`）、语言（`--lang`）、忽略项（`--ignore`）。
   - 仓库根目录存在 `.deslop-please.allow` 时，默认带上 `--allow .deslop-please.allow` 聚焦新增问题（用户要求全量排查时除外）。
   - Rust 项目如涉及非默认 feature 或目标平台，按需补充 `-F` / `--all-features` / `--target`。

## 2. 第一性原理诊断原则

- **`module-cycle`（模块循环依赖）与 `tangle`（跨模块纠缠）**：预期的抽象分层是什么？每个模块应该处于哪一层、依赖方向如何单向化？
- **`field-leak`（字段泄露）与 `shallow-module`（浅模块）**：这些字段与函数为什么存在？调用方的真实使用模式是什么？能否收拢到更窄的接口后面？不要逐个修补单处泄露，要整体重塑接口边界。
- **`wide-directory`（宽目录）与 `long-file`（超长文件）**：膨胀背后是否混杂了多个独立职责？按领域内聚重划边界，不要按行数机械切片。
- **`time-in-test`（测试依赖真实时间）**：测试真正在等什么？直接等待该条件/状态本身，或将时钟作为依赖注入、由测试控制时间推进。
- **`repeated-work`（重复计算）**：谁最先算出这个结果？接口该如何把结果往下传（例如校验函数直接返回解析后的值，下游辅助函数直接接收）？
- **`repeated-logic`（重复逻辑）**：这段代码表达的业务含义是什么？应该由哪个模块负责？按“含义”而非“步骤”命名；若已有对应实现，直接调用。

## 3. 输出与执行边界

- **默认只读出方案**：按主题归组输出「问题根因 → 重构取舍 → Before/After 结构对比（Mermaid 图）」，等用户拍板后再改代码。
- **债务分流**：对确属合理设计或暂不处理的告警，说明理由并建议纳入 `.deslop-please.allow`（`--update-allow`）或 `--ignore`，不强行重构。
- **显式执行与验证**：若用户在调用时明确要求直接修改，按上述原则重构，改完后重跑 `deslop-please` 与相关测试验证；不自动 commit / push。
