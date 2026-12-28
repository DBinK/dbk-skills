---
name: dbk-changelog-draft
description: 基于 PR diff、git log 或当前分支改动起草黑盒视角的对外更新日志（CHANGELOG 条目 / Release Notes）。当用户说「写更新日志」「起草 release notes」「给这个功能写对外公告」「本 PR 的 changelog 怎么写」时使用。默认过滤内部过渡包、临时机制、内部重构与实现细节，仅从用户可感知的行为变化出发，并将最终文案包裹在代码块中方便一键复制。不用于写 commit message、技术方案或内部评审笔记。
compatibility: 需要当前仓库可读取 git 历史（或已登录 gh CLI 以读取 PR diff）
license: MIT
metadata:
  author: DBinK
  version: "0.2.0"
---

# 起草对外更新日志

基于实际代码改动，起草面向最终用户的黑盒更新日志或 Release Notes。

## 核心规则

- **黑盒视角**：只写用户能感知到的新增能力、行为变化、修复的问题与使用影响；严禁暴露内部过渡包、临时兼容步骤、私有模块名、内部数据结构或重构过程。
- **以实际 diff 为准**：优先核对 PR diff 或 `git diff <base>...HEAD`，不凭空补写未合入的能力，不遗漏破坏性变更（Breaking Changes）。
- **语气克制、可复制**：每条一句话说清“改了什么 / 对用户有什么结果”，最终对外文案统一包裹在 ` ```markdown ` 代码块中。

## 工作流

### 1. 读取改动范围

- 指定 PR 时：用 `gh pr view` + `gh pr diff --stat`（按需读具体 diff 片段）确认改动。
- 未指定 PR 时：用 `git log <base>..HEAD --oneline` 与 `git diff <base>...HEAD --stat` 确认当前分支改动。
- 如项目已有 `CHANGELOG.md`，先读最近 1–2 个版本条目，沿用既有分组与语气。

### 2. 分类与过滤

优先沿用目标项目既有 `CHANGELOG.md` 的分组与语言；无既定格式时，按 [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) 6 类分组（并保留 `Breaking` 标注不兼容变更），命中即停：

| 改动类型 | 分组 |
| --- | --- |
| 不兼容变更（需用户调整用法或配置） | `Breaking`（破坏性变更） |
| 新命令 / 新功能 / 新配置项 | `Added`（新增） |
| 现有行为调整 / 体验优化 / 文案改进 | `Changed`（变更） |
| 即将移除的能力或参数 | `Deprecated`（废弃） |
| 已移除的功能、命令或选项 | `Removed`（移除） |
| 用户可见 Bug 修复 | `Fixed`（修复） |
| 漏洞修复或安全相关加固 | `Security`（安全） |
| 纯内部重构、过渡包、测试脚本、CI 调整、注释 | 默认不写入对外更新日志；如有疑问单列给用户确认 |

### 3. 输出草稿

按 `## [Unreleased]`（或指定 `## [x.y.z] - YYYY-MM-DD`）输出，仅保留有条目的分组（中文项目可沿用既有中文标题）：

```markdown
## [Unreleased]

### Breaking
- ...

### Added
- ...

### Changed
- ...

### Deprecated
- ...

### Removed
- ...

### Fixed
- ...

### Security
- ...
```

在代码块外简短列出被过滤掉但可能有争议的改动（如有），方便用户一眼确认是否补充。
