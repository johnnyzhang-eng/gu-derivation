# 一件事，一张 Issue，一份能复核的结果

[回到首页](README.md) · [按创建顺序看任务](https://github.com/johnnyzhang-eng/gu-derivation/issues?q=is%3Aissue%20is%3Aopen%20sort%3Acreated-asc) · [提出新问题](https://github.com/johnnyzhang-eng/gu-derivation/issues/new/choose)

## 选一件事

**P0** 可以先做，**P1** 先看依赖，**P2** 是以后再讨论的想法。先读正文、评论和关联 PR。#1 留给原型作者，其他同学可以从 #2 或 #3 开始。选中一件没人接的事，把自己设为 Assignee。已有同学在做就先在原单交流。交接时留一句当前进展和分支。

有新想法，拿一个具体场景开提案。哪些已经确定、哪些还有分歧，写在原 Issue 里。影响玩法、架构或下一阶段的选择，讨论清楚再开始实现。现阶段只做资料、场景和方案。

## 提一份小 PR

用自己的账号提交。以 #2 的场景为例，先在项目目录执行下面两条命令。确认工作区干净，`origin` 指向 `johnnyzhang-eng/gu-derivation`。

```sh
git status --short --branch
git remote -v
```

首次接手时新建分支。已有同名分支先核实归属。做其他任务时换成对应编号和文件名。

```sh
git fetch origin
git switch --no-track -c docs/2-seven-days origin/main
mkdir -p docs/scenes
```

写好 `docs/scenes/seven-days.md`，检查差异与提交身份。确认只包含本单文件，作者使用自己的 GitHub 关联邮箱或 noreply 地址。

```sh
git add -- docs/scenes/seven-days.md
git diff --cached --check
git diff --cached
git var GIT_AUTHOR_IDENT
```

检查无误后提交，推送自己的分支。

```sh
git commit -m "docs: 对照闭关七天里的三种变化"
git push -u origin docs/2-seven-days
```

向 `main` 提 PR。还在讨论用 `Refs #2`，合并后整单即可完成才用 `Closes #2`。把能复查的步骤、结果和没验证的部分写在 PR 里。早期想法可以先发 Draft。

## 请另一人复核

换一位没参与这次撰写或实现的同学，在 PR 上对照最新提交，自己查一处来源或试一个反例，再给出批准或修改意见。比如「角色没有收到信，为什么知道是谁拿的？」追加提交后重新核对受影响的地方。

合并前确认没有未解决的阻断，差异里只有本单内容，复核对应最新提交。保留作者的原始提交，优先用 **Create a merge commit**。合并后回到 Issue 写下结论和仍未解决的问题。团队按此约定协作，当前没有自动强制审批。

## 哪些材料放进来

- 自己写的笔记、必要的出处和获准共享的成果可以提交。引用旧项目请留作者、版本和路径，原作者自己提交原始贡献。
- 原著、整站抓取、全文索引、私聊、密钥、个人配置和存档留在仓外。提交前看实际差异，忽略规则只能挡一部分文件。
- 需要 Agent 帮忙时，给它具体任务和范围，参见 [AGENTS.md](AGENTS.md)。不把私库或原著整包交给外部服务。
