# 怎样交一批资料

[当前任务](https://github.com/johnnyzhang-eng/gu-derivation/milestone/1) · [给 Agent 的说明](AGENTS.md) · [首页](README.md)

先读 Issue 和已有讨论。原型作者从 [#1](https://github.com/johnnyzhang-eng/gu-derivation/issues/1) 开始，其他同学在 [#3](https://github.com/johnnyzhang-eng/gu-derivation/issues/3) 选一组说明自己在查什么。暂缓的任务先放着。

## 交什么

能共享的自整理文件直接交，附个简短目录。原著、第三方全文与不便转存的内容留在原处，给出版本和定位。个人存档、配置、密钥和私聊留在仓外。

| 材料 | 作者或来源 | 版本与位置 | 状态和缺口 |
| --- | --- | --- | --- |
| 章节校记（示例） | 青茅山原型 | [旧仓 8757efe 的审计记录](https://github.com/Hansen233sb/gu-world/blob/8757efe8ccb580ac648ed24b23a0ce5f7ebcbb61/docs/source_audit.md) | 仅有出处。题号有跳号，缺文与否还要逐处查证。 |

材料多可以分批，注明已交、只留出处、还没找到和手头没有的部分。别把旧库整体复制进新仓再删文件。

## 怎样提 PR

用自己的账号。从新仓的本地副本开始，确认工作区干净、`origin` 指向 `johnnyzhang-eng/gu-derivation`，再从最新 `main` 开分支。

```sh
git status --short --branch
git remote -v
```

以下示范 #3 的目录核对。换任务时改用自己的分支和文件名。#1 用 `docs/1-source-handoff` 和 `docs/sources/hansen/README.md`，该目录由原型作者维护。

```sh
git fetch origin
git switch --no-track -c docs/3-chapters origin/main
mkdir -p docs/sources
```

写好 `docs/sources/chapters.md` 后逐个添加本次文件，确认差异和作者信息。不要整包暂存。

```sh
git add -- docs/sources/chapters.md
git diff --cached --check
git diff --cached
git var GIT_AUTHOR_IDENT
```

核对无误后提交。

```sh
git commit -m "docs: 核对章节目录并记录差异"
git push -u origin docs/3-chapters
```

向 `main` 提 PR。分批整理用 `Refs #3` 或 `Refs #1`，只有整单都做完才用 `Closes`。写明来源、实际核对范围和缺项。

## 怎样复核

请未参与整理的同学按最新提交，自己找回一组材料，核对归属、版本、内容和缺项。追加提交后重新核对受影响的部分。确认无阻断后由有权限的成员合并，优先保留作者原始提交。团队按约定复核，当前没有自动强制审批。资料收齐后再讨论下一步。
