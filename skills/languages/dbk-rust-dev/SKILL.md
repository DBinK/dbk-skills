---
name: dbk-rust-dev
description: 用户的 Rust 日常开发约定与工程实践。在 Rust/Cargo 项目里写代码、改依赖、做多仓库私有依赖本地快速联调（如用 `[patch]` 指向本地仓库或 worktree 路径）时使用，即使没有提到“规范”或“约定”。提交前与推送前的格式化/clippy/测试门禁走 `/skill:dbk-rust-gates`，不由本技能负责；非 Rust 项目不适用。
license: MIT
compatibility: 需要 cargo 工具链
metadata:
  author: DBinK
  version: "0.3.0"
---

# Rust 开发约定

用户的 Rust 日常开发约定与工程实践。提交与推送前的格式化、clippy 和测试门禁见 `/skill:dbk-rust-gates`。

## 通用编码与工程品味

- **可见性克制**：`pub(crate)` 优先于 `pub`。仅对外暴露的公共 API 用 `pub`，内部跨模块共享一律用 `pub(crate)`，不顺手把内部类型/函数写成 `pub`。
- **依赖与 feature 克制**：新增依赖时优先评估 `default-features = false` 并只开最小必须 feature，避免盲目 `features = ["full"]` 或引入重型大一统库；在 `Cargo.toml` 中为关键依赖与 feature 开关附简短注释说明理由。
- **库选型原则**：
  - **轻量与纯 Rust 优先**：简单同步场景优先选无异步运行时依赖的轻量库，不为了局部功能拉进重型异步栈；能用纯 Rust 生态（如 `rustls`）时优先于绑死系统库（如 OpenSSL）的方案。
  - **复用依赖图，避免外部命令替代**：新增依赖前先确认现有依赖图是否可通过开启小 feature 满足，避免引入功能重叠的同类库；不靠调用外部系统命令来替代成熟的 Rust crate。
- **错误处理与落盘安全**：应用/内部传播可用 `anyhow`，库 crate 或出口层收敛为语义清晰的显式错误类型（如 `thiserror`），生产路径避免裸 `unwrap()` / `expect()`；持久化落盘优先使用临时文件与原子替换，避免直接覆盖写穿。
- **中文注释与契约**：模块头（`//!`）和核心/对外项（`///`）用简练中文写清设计意图、边界条件和调用方契约；行内注释只解释“为什么”，不复述代码“做了什么”。
- **Cargo 工具预编译直装**：安装或推荐 Cargo 子命令与 Rust CLI 时默认使用 `cargo binstall`（非交互加 `-y`），仅在无预编译产物或需自定义 `--features` / `--path` 源码编译时回退 `cargo install`（全局工具安装顺序见 `/skill:dbk-agent-rules`）。

## 多仓库私有依赖本地快速联调

当项目通过 `rev` 或 `tag` 依赖其他私有 git 仓库，需要指向本地仓库或 worktree 做快速验证时，按以下规则处理：

1. **优先改根 `Cargo.toml`**：
   - 直接在仓库根目录 `Cargo.toml` 末尾添加 `[patch.'<source-url>']` 指向本地 crate 路径。
   - 保持联调状态在 `git status` 中显式可见（避免隐式配置被遗忘），同时确保 `rust-analyzer`、测试和脚本 100% 一致生效。
2. **URL 精确匹配**：
   - `<source-url>` 必须与依赖声明中的 `git = "..."` 字面完全一致（含 `ssh://` / `https://` 协议与 `.git` 后缀），否则 Cargo 会忽略该 patch。
3. **多 crate 仓库一并覆盖**：
   - 同一个 git 仓库包含多个相互依赖的 crate 时，将依赖链中需要联调的 crate 全部列入 `[patch]`，避免新旧版本混编导致类型不匹配。

```toml
[patch.'ssh://git@github.com/<org>/<repo>.git']
crate_a = { path = "/path/to/local-repo/crates/crate_a" }
crate_b = { path = "/path/to/local-repo/crates/crate_b" }
```

4. **备选方案（需保持工作区 `Cargo.toml` 干净时）**：
   - 在咨询期一次性验证等不希望改动 `Cargo.toml` 的场景下，可将 `[patch]` 写入 `/tmp/<唯一名>.toml` 并通过 `cargo --config /tmp/<唯一名>.toml ...` 运行，验证完后还原 `Cargo.lock` 并清理临时文件。
5. **收尾与防误提交**：
   - 联调通过准备提交前，删除根 `Cargo.toml` 中的临时 `[patch]`，把依赖更新为正式的 `rev` / `tag` 并同步刷新 `Cargo.lock`（`/skill:dbk-rust-gates` 会在提交/推送前拦截残留的本地路径 `[patch]`）。
