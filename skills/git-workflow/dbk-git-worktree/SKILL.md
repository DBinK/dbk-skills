---
name: dbk-git-worktree
description: 创建 git worktree 并行开发环境，只负责新建。当用户要开 worktree、为某个任务新开独立目录/分支干活、要并行处理两件事互不干扰时使用——即使用户没说出"worktree"这个词（比如"另开个环境改这个""开个分支处理一下"）。不适用于普通切分支（git checkout/switch）、在当前目录继续开发、clone 仓库到别的路径，以及查看、删除、清理已有 worktree。
license: MIT
metadata:
  author: DBinK
  version: "0.3.0"
---

# worktree 创建

为并行任务创建 git worktree。纪律：**先给分支名建议，用户确认后才创建**。

## 流程

### 1. 提议分支名

先看仓库现有分支了解命名风格：

```bash
git branch -a --format='%(refname:short)' | head -30
```

提议一个完整分支名，两段式或三段式均可，参考仓库现有分支风格选择：

- 三段式 `<类型>/<范围>/<名称>`：名称需要附加上下文时用（关联的任务、模块或问题），如 `feat/f-1354/add-login`、`fix/null-check/buffer-overrun`
- 两段式 `<类型>/<名称>`：无额外上下文时用，更简洁，如 `feat/add-login`、`fix/null-guard`

**最后一层命名规则**：一般控制在 2 个词以内，特殊情况最多不超过 3 个词，单词间用连字符。例：`fix/f-1354/fix-toml` 中最后一层是 `fix-toml`；两段式 `fix/fix-toml` 中最后一层是 `fix-toml`。

### 2. 等用户确认

把建议的分支名给用户确认。未确认前不要执行任何创建动作。

### 3. 同步远端并创建 worktree

除非用户明确要求基于当前分支或本地未推送提交创建，否则**必须先抓取远端最新提交，再基于远端默认分支建树**（避免本地默认分支落后）：

```bash
# 先拉取远端最新引用，并确认默认分支（例如 main / master）
# 若 origin/HEAD 未设置导致命令报错，改用 git remote show origin 或 gh repo view --json defaultBranchRef --jq .defaultBranchRef.name
git fetch --no-tags origin
default_branch=$(git symbolic-ref --short refs/remotes/origin/HEAD | sed 's|^origin/||')
```

抓取后顺手检查本地默认分支是否落后于 `origin/${default_branch}`：

- **可安全快进（无分叉、无本地独有提交）**：
  - 当前就在默认分支且工作区干净：直接 `git merge --ff-only "origin/${default_branch}"`，并告知用户已快进到最新。
  - 当前不在默认分支（且默认分支未被其他工作树检出）：直接 `git fetch --no-tags origin "${default_branch}:${default_branch}"` 无感快进本地默认分支引用。
- **不可安全快进（工作区有未提交改动、默认分支已分叉/有独有提交，或被其他工作树占用）**：
  - **绝不擅自 stash / reset / rebase**，直接提醒用户本地默认分支未同步及原因，并说明新建 worktree 仍会基于最新的 `origin/${default_branch}` 切出。

确认基线后创建到项目同级目录：

```bash
git worktree add ../<项目名>.worktrees/<分支名最后一层> -b <完整分支名> "origin/${default_branch}"
```

示例：

```bash
# 三段式
git worktree add ../my-app.worktrees/fix-toml -b fix/f-1354/fix-toml origin/main
# 两段式
git worktree add ../my-app.worktrees/add-login -b feat/add-login origin/main
```

- `<项目名>` 取当前仓库根目录名（`git rev-parse --show-toplevel` 的 basename）
- 目录用 `.worktrees`（复数）

### 4. 重名处理

目标目录已存在时，添加后缀等方式区分（如 `-2`），并把最终用的名字告诉用户。

### 5. 收尾

创建成功后告知用户 worktree 路径及进入方式（`cd <路径>`）。

## 注意事项

- worktree 与主仓库共享同一个 `.git`，在 worktree 内正常 add/commit 即可，但 commit/push 仍遵守"用户明确要求才做"的规则。
- 同一分支不能同时被两个 worktree 检出；如果分支已存在且被占用，提示用户换名或复用现有 worktree。
- 新建的 worktree 里需要重新构建（target/node_modules 等不共享），首次使用前提醒用户。

## 进阶：使用 Worktrunk 管理 (推荐)

如果系统已安装 [Worktrunk](https://worktrunk.dev)，建议优先使用 `wt` 替代原生的 `git worktree` 命令。相较于原生实现，`wt` 能够提供：

- **瞬间冷启动**：通过 APFS/btrfs 的 copy-on-write 机制，在新建工作区时立即同步已有的 `target/` 和 `node_modules/`，避免重复编译或安装。
- **自动化开发流程**：通过 `post-start` 钩子自动完成依赖安装、数据库迁移及服务 tether，确保工作区创建即用。
- **标准化管理**：提供结构化的列表展示、CI 状态追踪及分支合并管理，避免并行分支过多导致的维护困难。

### 1. 环境检测与推荐

在执行创建工作区任务前，先检测环境：

```bash
command -v wt
```

若检测到环境已就绪，直接启用 `wt` 流程即可，无需额外冗余说明。若未安装，保持原有的 `git worktree` 流程，并适时推荐 Worktrunk 以提高开发效率。

### 2. 使用方式

若用户确认使用 `wt`：

- 先确保已 `git fetch --no-tags origin`（即使配置了 `pre-switch` 钩子，显式确认成本低且更稳），再显式基于远端默认分支创建（新分支名与默认分支不同时默认无 upstream tracking，首次推送需 `git push -u` 或配置 `push.autoSetupRemote = true`）：
  ```bash
  wt switch --create <branch> --base origin/<default_branch>
  ```
- 仅当用户明确要求基于当前分支或本地未推送提交时，才改用 `--base @` 或本地分支名并提前说明。
- 首次使用前建议先参考 `reference/worktrunk.md` 进行配置对齐。

通过 `wt` 创建后，Worktrunk 会自动执行 `post-start` 钩子处理依赖（如 `target/` 共享），无需用户手动构建。
