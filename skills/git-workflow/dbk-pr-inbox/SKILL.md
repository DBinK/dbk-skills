---
name: dbk-pr-inbox
description: 盘点当前 GitHub 账号的评审待办：别人请我评审的开放 PR，以及我提交的开放 PR 上还需要我处理的评审意见。当用户问「谁在等我 review」「我的 PR 还有哪些评审意见没处理」「列一下评审待办」时使用。支持跨仓库或按组织、仓库查询。只列清单。评估指定 PR 的意见是否属实或值不值得修时用 `/skill:dbk-pr-feedback`。
compatibility: 需要已安装并登录的 GitHub CLI（gh）。
license: MIT
metadata:
  author: DBinK
  version: "0.1.0"
---

# PR 评审待办

只读查询 GitHub，在对话中汇报。禁止修改文件、发布评审、回复评论或解决线程。

## 查询范围

1. 用 `gh api user --jq .login` 取得当前账号。
2. 默认搜索该账号可见的所有仓库。用户可重复指定 `--org <组织>` 或 `--repo <所有者>/<仓库>`。组织用 `gh search prs --owner`，仓库用 `--repo`。两类范围同时指定时分别查，按 PR 链接合并去重，取并集。
3. 分别搜索以下两组开放拉取请求（PR）。用户只问一组时，只查那一组。

```bash
login=$(gh api user --jq .login) || exit
fields=repository,number,title,url,author,isDraft,updatedAt

gh search prs user-review-requested:@me --state open --limit 100 --json "$fields"
gh search prs "team-review-requested-user:$login" --state open --limit 100 --json "$fields"
gh search prs --state open --author "$login" --limit 100 --json "$fields"
```

搜索触及条数上限时缩小查询范围（例如按创建日期分段）。查询失败或仍有截断时，列出已查到的待办并注明缺口。GitHub 通知的已读状态不参与判断。

## 别人等我评审

- 合并直接请求和团队请求，按 PR 链接去重。同一 PR 两组都命中时，标「直接请求」。排除自己创建的 PR。
- 按当前评审请求判断。收到复审请求时，即使以前评审过也列出。草稿标记为「草稿」，排在非草稿后面。

## 我的 PR 待处理意见

对自己创建的开放 PR，用 `gh api graphql` 读取 `pullRequest.reviewThreads`、`comments` 和 `reviews`。各连接按 `pageInfo` 翻页，线程评论也读到末尾。保留作者、正文、时间和链接。用 `author.__typename` 识别机器人，用 `reviewDecision` 标记仍需修改的 PR。

### 内联评审线程

1. 跳过已解决的线程。找到对方最近一条需要自己处理的意见。
2. 如果自己已经回复这条意见，不论回复在原线程还是 PR 评论区，都跳过。对方提出新的要求或追问时，重新列入。无法确认回复对应哪条意见时，保留该条。
3. 其余线程标「待处理」。如果 `isOutdated=true`，标「待确认是否仍适用」。行号过时不代表问题已修复。

### PR 评论区和整体评审

1. 从他人的 PR 评论和已提交、未撤销的评审正文中找具体修改要求或需要回答的问题。`@` 当前账号是线索，不是必需条件。批准正文中的具体要求也保留。
2. 如果自己的后续回复明确针对该意见，按已处理跳过。用意见直链或明确引用辨认对应关系。只有无关回复或无法确定对应关系时，保留该条。

### 去噪

- 跳过纯批准、致谢、状态通知和机器人模板。保留机器人提出的实质意见，标注来源。
- 整体评审重复内联意见时，只列内联条目。评审正文有独立问题时，附评审直链。
- PR 的 `reviewDecision=CHANGES_REQUESTED` 时标注「评审要求修改」，即使没有可单列的意见。这个状态不计入意见数量。

## 汇报

按「别人等我评审」「我的 PR 待处理意见」分组。请求组每个 PR 列标题、链接、作者和请求来源。意见组按 PR 汇总待处理和待确认数量，并为每条意见附来源、摘要和直链。只在该组查全且无匹配项时报告「无待办」。

需要核实某个 PR 的意见时，用 `/skill:dbk-pr-feedback`。
