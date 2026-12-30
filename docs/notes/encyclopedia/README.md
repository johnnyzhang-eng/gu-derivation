# 同一份考据怎样进入百科

[三题考据](../three-questions.md) · [查阅方法 #35](https://github.com/johnnyzhang-eng/gu-derivation/issues/35) · [试读页 #39](https://github.com/johnnyzhang-eng/gu-derivation/pull/39)

读到卷一第 99 节，能查到方源合炼出白玉蛊。读到第 100 节才补上旧力仍在。第 105 节再补新蛊增强防御，不能继续增力。这三句话各有自己的证据和编号。修正其中一条，只改考据表里对应的一行，重新生成即可。

## 试一次撤回

从仓库根目录执行，使用 Python 3 和 Git。输出只含候选，原作和笔记都不会被改动。

```sh
python3 docs/notes/encyclopedia/build.py --through 1-23
python3 docs/notes/encyclopedia/build.py --through 1-23 --withdraw price.trade
python3 docs/notes/encyclopedia/build.py --through 1-23 --withdraw price.trade --withdraw price.mental
python3 docs/notes/encyclopedia/build.py --through 1-39 --withdraw price.trade --withdraw price.mental
```

| 保留的材料 | 能否说江牙交付了十片 | 能否按价折算五顿 | 能否说无存储手段只能放五天 |
| --- | --- | --- | --- |
| 卷一 23，完整 | 能 | 能，成交和食量 | 能 |
| 撤去成交 | 不能 | 能，心算和食量 | 能 |
| 再撤心算 | 不能 | 缺价量 | 能 |
| 仍撤这两项，读到 39 | 不能 | 能，比价和食量 | 能 |

`--withdraw` 模拟撤回一项判断。只影响本次生成。若要排除一段原文，用下方的 `--withdraw-lines`。每条判断的 `parents` 列出本次实际采用的前提，`refs` 连同这些前提的出处一起给出。查看 `price.five` 就能分清依据。控制章号使用卷号和文件号，不能按人物回想的天数倒推章节。

## 撤去同一段原文

```sh
python3 docs/notes/encyclopedia/build.py --through 1-23 --withdraw price.keep
python3 docs/notes/encyclopedia/build.py --through 1-23 --withdraw-lines 1.23.67
python3 docs/notes/encyclopedia/build.py --through 1-128 --withdraw-lines 1.23.67
python3 docs/notes/encyclopedia/build.py --through 1-39 --withdraw-lines 1.23.29-31 --withdraw-lines 1.23.47 --withdraw-lines 1.39.57
```

只撤回 `price.keep` 这条判断，同一行支持的“一次买一包”还在。若撤去卷一文件 23 第 67 行，两条都失去出处。读到文件 128 后只知道花瓣几天内枯萎，不能补回五天这个确数。

最后一条命令同时排除柜台交易、心算和配食。文件 39 第 58 行的比价和文件 23 第 36 行的单喂食量还能算出五顿，配食十顿和两种喂法何时同价都失去依据。

范围写成 `卷.文件.首行-末行`，含两端，单行省略末行。原文片段只要和撤回行有交集，整条引用就不能再用于推断。程序会寻找另一组完整依据。没有命中三题引文或超出底本范围时会报错。仅对本次生成的三题生效，不会修改原文或其余词条。

## 接入已有试读页

```sh
python3 docs/notes/encyclopedia/build.py --html > reader.html
python3 docs/notes/encyclopedia/build.py --html --withdraw notice.heard > without-message.html
python3 docs/notes/encyclopedia/test_build.py
```

打开生成的副本，点「试读待核词条」。选择卷一文件 21 搜“头名”，在第二份副本里仍能看见方正的疑问和日出后的榜单。仅凭心声，不能再说消息由谁传来。展开「AI 能读到什么」对照判断编号与原文坐标。这里只演示结构化检索，没有调用模型。

HTML 需要本地 Git 中有 [试读页固定提交](https://github.com/johnnyzhang-eng/gu-derivation/commit/5a277c527be25e0fe9696d9c1ceed5601673d43a)。程序替换副本里的三题材料，保留其余词条，给副本的检索补上当前可见判断的别名。可用“猪力”“喂养”和底本字形“黒豕蛊”试搜。后者随文件 111 和 120 的对应判断出现，不能提前到文件 110。HTML 包含全部试读材料，按章选择只影响页面展示。给外部程序提供限定范围时，使用带 `--through` 的 JSON。两种导出都需要[固定底本](https://github.com/johnnyzhang-eng/gu-derivation/tree/30d1bdc087c14e40a91e89be39f7a37f7f65daa9/library)。与固定提交不符时先复核差异。生成物不提交。原 PR 的页面、ZIP 和线上静态表不会随之更新。

## 怎样补一条判断

1. 在三题表中沿用对应词条的编号前缀。每行给出独立编号、材料性质、固定原文链接或前置判断、当时可说的话、限制。现有三题只使用文件号和原题号相同的章节。改动后重跑导出和测试。
2. 同一行用“、”或 ` + ` 连接缺一不可的依据。用“ 或 ”分隔完整的备选组合。前提先列，限于同一词条。程序选最早具备全部证据的组合，同章按列出顺序选择。人物自述与叙述确认应分行。
3. 检查前一章、本章、撤去关键依据后的概览与结构化内容。改动语义或引文后重新核对。字节位置和哈希只能验证出处，无法判断句意。旧稿的复核结论不自动沿用。

目前只处理这三张表。未证项单列，未获准采用的材料不进入默认回答。全文、图谱及其他笔记没有自动转成已复核知识。
