# 同一份考据怎样进入百科

[三题考据](../three-questions.md) · [察运](../12-luck.md) · [魂魄](../07-soul.md) · [查阅方法 #35](https://github.com/johnnyzhang-eng/gu-derivation/issues/35) · [试读页 #39](https://github.com/johnnyzhang-eng/gu-derivation/pull/39)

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

范围写成 `卷.文件.首行-末行`，含两端，单行省略末行。原文片段只要和撤回行有交集，整条引用就不能再用于推断。程序会寻找另一组完整依据。没有命中本次载入的考据引文或超出底本范围时会报错。只对本次生成的词条生效，不改原文或其他词条。

## 撤去依据后，哪些判断还在？

想查一次撤回会牵连哪些判断，可以直接比较十一题在同一截止章的两次结果。报告只列编号和依据。查原句时，按编号回到对应考据表。它不修改资料或复核状态。

```sh
python3 docs/notes/encyclopedia/impact.py --through 1-113 --withdraw-lines 1.113.51
python3 docs/notes/encyclopedia/impact.py --through 1-23 --withdraw price.trade
python3 docs/notes/encyclopedia/impact.py --through 1-23 --withdraw price.trade --withdraw price.mental
```

第一例取自[树屋竞价](../10-bid.md#L42-L44)。[卷一文件 113，原题 113，第 50–52 行](https://github.com/johnnyzhang-eng/gu-derivation/blob/30d1bdc087c14e40a91e89be39f7a37f7f65daa9/library/data/raw/gu-zhen-ren-main/第1卷：魔性不改/第113章.txt#L50-L52)中，贾富和方源都提到了三笔成交。只撤第 51 行，结果分两类。

| 字段 | 例子 | 复查时看什么 |
| --- | --- | --- |
| `removed` | `bid.missed`、`bid.motive` | 有意落空和招揽正合心意的依据不全。退出本次结果，仍不能据此断言相反的事。 |
| `changed` | `bid.bought` | 三笔成交仍在，出处由第 51 行换到第 50 行。比较该项的 `before` 和 `after`，可见两次所用的引文 `refs` 和前提 `parents`。 |

报告最外层的 `before` 和 `after` 是可见判断总数。后两例中，`price.five` 先改用心算，再因缺少价量而退出。两次都按卷一文件 23 截止，不会引用文件 39 的比价。撤回未被选用的备选依据时，两张清单都可能为空。范围仅含当前十一题的考据表，不涵盖独立试读页或库外笔记。

## 怎样检查切章时有没有多显示或漏掉判断？

```sh
python3 docs/notes/encyclopedia/test_preview_cutoffs.py
```

从仓库根目录运行，需要 Python 3、Node.js 和本地的[属性版模板](https://github.com/johnnyzhang-eng/gu-derivation/commit/d1e973c950e215025e1f6cfe6233a52ae6e66c7e)。测试分别生成完整副本和撤去一组依据的副本，按底本索引逐文件切章。两份都只在内存中生成。

- **十一题对照**　每到有引文的章节，按截止位置重新生成结构化候选。没有新引文的章节沿用上次结果。按考据编号和所选引文对照页面，只有人物经历或疑点的词条不单列。
- **全部可见词条**　核对名称和题问的前提、检索别名、机器试读的出处和默认答复。原文索引关闭时，仍保留属性判断直接依赖的出处。另八个词条沿用模板，只做这些检查。
- **怎样读报错**　例如 `1-20 notice` 指卷一文件 20 的头名榜单。先核对出现得太早或没有出现的编号，再查它的父判断和原文。测试检查既有数据间能否对上。即使引文都在截止章内，措辞是否带入后文仍须对照原著。

## 加载察运和魂魄两篇考据

默认载入三题。加 `--extended` 时，另载入两篇笔记，生成五题候选。每项的 `note` 可定位到笔记行，`note_hashes` 给出各笔记摘要。

```sh
python3 docs/notes/encyclopedia/build.py --extended --through 3-206 --withdraw-lines 3.206.7
python3 docs/notes/encyclopedia/build.py --extended --through 4-111
python3 docs/notes/encyclopedia/build.py --extended --through 3-96 --withdraw-lines 3.96.52
python3 docs/notes/encyclopedia/build.py --extended --through 3-103 --withdraw-lines 3.88.63
python3 docs/notes/encyclopedia/build.py --extended --html > reader-five.html
```

- **察运**　卷三文件 206，撤第 7 行，方源看见红运再次减少的记录还在，至于为何减少、还剩几成，失去此处依据。卷四文件 25 另有仙僵自察无果的经历。到文件 111，才有方源放弃竞拍时对仙人的一般说法。打开“争议、反例与未知”对照 `luck.conflict` 和卷三的观察。通用规则待核。
- **魂魄**　卷三文件 90 已写千人魂还要继续凝练。文件 96 撤第 52 行，先前狼形为何消退的解释退出。第 53–54 行仍支持狼耳刚长出一点，负担已减轻。两条记录各自有编号。
- **五转狼魂蛊**　文件 88 记购入十八只，文件 96 记方源当时手中没有。文件 103 第 16 行写实际用过的最高为四转，第 17 行另记追寻五转未果。十八只保留为第 88 节的采购记载，不计库存和用量。实际取得和去向交成员复核。撤去文件 88 第 63 行，`soul.purchase` 和 `soul.whereabouts` 一起撤下，其余三项仍可查。只撤文件 96 第 56 行，到文件 103 还可以对读采购和使用记录，疑问仍保留。

争议只在展开时进入页面的争议示例。JSON 保留其 `verdict`，不会将它加入概览或当成下一条推论的有效前提。没有一项由此获得正式采用资格。

## 接入已有试读页

```sh
python3 docs/notes/encyclopedia/build.py --html > reader.html
python3 docs/notes/encyclopedia/build.py --html --withdraw notice.heard > without-message.html
python3 docs/notes/encyclopedia/test_build.py
```

打开生成的副本，点「试读待核词条」。选择卷一文件 21 搜“头名”，在第二份副本里仍能看见方正的疑问和日出后的榜单。仅凭心声，不能再说消息由谁传来。展开「AI 能读到什么」对照判断编号与原文坐标。这里只演示结构化检索，没有调用模型。

HTML 需要本地 Git 中有 [试读页固定提交](https://github.com/johnnyzhang-eng/gu-derivation/commit/5a277c527be25e0fe9696d9c1ceed5601673d43a)。程序替换副本里选中的考据材料，保留其余词条，给副本的检索补上当前可见判断的别名。可用“猪力”“喂养”和底本字形“黒豕蛊”试搜。底本写法“黒豕蛊”在卷一文件 62 的市价和文件 64 的齐名记录中已经出现。撤去这两处，叠加和实得记录到文件 111 和 120 才补上这一写法。HTML 包含全部试读材料，按章选择只影响页面展示。给外部程序提供限定范围时，使用带 `--through` 的 JSON。两种导出都需要[固定底本](https://github.com/johnnyzhang-eng/gu-derivation/tree/30d1bdc087c14e40a91e89be39f7a37f7f65daa9/library)。与固定提交不符时先复核差异。生成物不提交。原 PR 的页面、ZIP 和线上静态表不会随之更新。

## 怎样补一条判断

1. 在对应的考据表中沿用对应词条的编号前缀。每行给出独立编号、材料性质、固定原文链接或前置判断、当时可说的话、限制。文件号与原题号不同的章节须写清两者，例如“卷4 文件347 题348 行76”。改动后重跑导出和测试。
2. 同一行用“、”或 ` + ` 连接缺一不可的依据。用“ 或 ”分隔完整的备选组合。前提先列，限于同一词条。程序选最早具备全部证据的组合，同章按列出顺序选择。人物自述与叙述确认应分行。
3. 检查前一章、本章、撤去关键依据后的概览与结构化内容。改动语义或引文后重新核对。字节位置和哈希只能验证出处，无法判断句意。旧稿的复核结论不自动沿用。

加上后文的六篇考据，目前共支持十一题。未证、冲突和排除项单列，未获准采用的材料不进入默认回答。全文、图谱及其他笔记没有自动转成已复核知识。

## 把道痕、竞价和力量传承放在同一份试读里

`--all-notes` 读取[道痕与疗伤](../09-marks.md)、[树屋竞价](../10-bid.md)、[花酒行者的力量传承](../11-inheritance.md)、[真元与修为](../07-essence.md)、[重生与记忆](../12-memory.md)、[断粮与唤醒](../08-sleep.md)及前五题。默认三题和 `--extended` 五题的范围不变。原试读页的另外八个词条仍用原材料。限章、撤回和导出处理考据表中的判断，笔记的导言与表后讨论供复核时阅读。

```sh
python3 docs/notes/encyclopedia/build.py --all-notes --html > reader-eight.html
python3 docs/notes/encyclopedia/build.py --all-notes --through 4-69 --withdraw-lines 4.69.7
python3 docs/notes/encyclopedia/build.py --all-notes --through 1-111 --withdraw-lines 1.111.47
python3 docs/notes/encyclopedia/build.py --all-notes --through 1-113 --withdraw-lines 1.113.51
python3 docs/notes/encyclopedia/build.py --all-notes --through 1-123 --withdraw-lines 1.123.66
```

| 撤去哪一处 | 还能查到什么 | 少了什么 |
| --- | --- | --- |
| 卷四 69 行 7 | 催促时已处理大半，出发前经检查已无伤势 | 先消去道痕、再用蛊治疗的顺序 |
| 卷一 111 行 47 | 方源估计自己多出约二十块元石 | 少女听完管事报数后说出的价差 |
| 卷一 113 行 51 | 三笔成交可改据贾富的说法 | 方源多数出价故意落空的直接叙述 |
| 卷一 123 行 66 | 第 121 节实际合炼与第 123 节当面拒售 | 青书登门时方源已拿不出原蛊的明说 |

卷五 76 的自身道痕和 120 的伤口残痕要分别看。卷一 111 的调货提议与 147 的既往购买也各自保留，能否对应同一只酒虫仍待查。打开争议栏可以逐条复读。若指定的概览项全部退出，原试读模板会在概览显示其余仍有依据的候选。试读页只用这份材料预览，默认已核答复仍为空。

## 在栏目版里查同一批考据

[栏目版模板 7052cd6](https://github.com/johnnyzhang-eng/gu-derivation/commit/7052cd609565f2a8e8de169206323b85ba4b71b3) 与上面的试读页格式名相同，但检索词和出处字段的用法不同。用本地已有的固定提交生成另一份 HTML。加上 `--extended` 载入五题，加上 `--all-notes` 载入十一题。原来的 `--html` 仍使用先前的模板。

```sh
python3 docs/notes/encyclopedia/build.py --all-notes --html-v2 > /tmp/gu-columns.html
python3 docs/notes/encyclopedia/build.py --all-notes --html-v2 --withdraw price.trade > /tmp/gu-columns-no-sale.html
```

打开副本，启用待核试读。卷一 23 搜“月兰花瓣”，第二份里应能根据心算和食量折算五顿，模拟购买栏随成交退出。切到卷一 63 搜“花酒”，两份都可查到取蛊。按章限制机器输入仍用 `--through` 导出 JSON。

十一题副本更新原有八个词条，另加「真元与修为」「重生与记忆」和「断粮与唤醒」。其余八个词条和检索引擎保持原样。副本里的按章跳转只列本批有出处的项目。口粮随食量判断出现，保质期随保存判断出现。所选词条的形貌示意和转数标签随考据判断出现，模板独有的材料不会自动补入考据表。魂魄与修炼归入修炼体系，避免将整个修炼问题列为一只待查转数的蛊虫。

栏目版里 `note` 用于底本校记。来自考据表的记录用 `notePath` 保留笔记位置，用 `noteId` 回查和撤项。以下两项与模板已有编号含义不同，限本副本换用独立编号。原考据和原模板均不改号。

| 考据编号 | 栏目副本编号 | 考据内容 | 模板原编号所指 |
| --- | --- | --- | --- |
| `soul.power` | `soul.commandBasis` | 魂魄底蕴对驭兽的影响 | 胆识蛊壮魂 |
| `bid.motive` | `bid.recruitment` | 招揽正合方源心意 | 有意让部分报价落空 |

## 白豕蛊的形貌和转数怎样分开查

卷一文件 62 只凭列名、罕见与增力说明，还不能确定白豕蛊的长相和转数。文件 63 第 87–92 行写出形貌，末行点名。文件 64 第 27 行才明说一转。栏目副本选白豕蛊，打开待核试读，在这三章之间来回切换，形貌示意和转数标签应各随自己的出处出现或收起。

```sh
python3 docs/notes/encyclopedia/build.py --through 1-70 --withdraw-lines 1.63.92
python3 docs/notes/encyclopedia/build.py --through 1-71 --withdraw-lines 1.64.27
python3 docs/notes/encyclopedia/build.py --through 2-63 --withdraw-lines 1.64.27 --withdraw-lines 1.71.49
python3 docs/notes/encyclopedia/build.py --through 2-63 --withdraw boar.rank
```

第一例仍能查到飞行和进食后的体形，详细形貌缺少点名依据。第二例改引文件 71 第 49 行。第三例再改引卷二文件 63 第 4 行。这里写的是“黑白豕蛊”，须同时保留 `boar.series` 的分列依据。卷一文件 62 第 57–58 行和卷二文件 31 第 55 行都列出黑豕蛊和白豕蛊，撤尽两处后不能再单靠并称恢复转数。最后一例撤回判断本身，即使有后文，转数也不再显示。三种转数出处均不需要从二转白玉蛊倒推。

## 胆识蛊和气囊蛊分别能查到什么

[魂魄考据](../07-soul.md)将出石时的灰光和外层容器的形状分开。卷三文件 5 第 42 行点明前一颗，第 44 行写又得八只，合计九只。撤掉 42 后，出石示意和总数退出，第 44 行的伤愈记录仍在。不能据总数定出最低用量。

卷四文件 52 展示气囊蛊里有一只胆识蛊。文件 58 第 59 行才给出容量上限。撤掉这句，读到文件 176 时仍能查到一只配一只出售和容器本身为一次性。第 159 节捏碎内外两蛊的是方源，得到滋养的是东方长凡。

### 搜魂以后，胆识蛊治好了谁？

在属性版副本里，卷三文件 5 能搜到就地采集，读到卷四文件 52 才能用“储存”找到胆识蛊。卷四文件 159 试搜“被搜魂者”和“浮躁”。[搜魂记录](../07-soul.md#L57-L60)把受损、用蛊、修复和施术者自己的情形分开。

```sh
python3 docs/notes/encyclopedia/impact.py --through 4-159 --withdraw-lines 4.159.35
python3 docs/notes/encyclopedia/impact.py --through 4-159 --withdraw-lines 4.159.58
```

只撤第 35 行，能查到第 25 行所写的滋养，不能再靠这条记录确认修复完成和继续搜魂。只撤第 58 行，施术者要休息的说明退出，修复这一次魂伤的依据仍在。两个结果都不能用来断定搜魂所得的消息有价值。

```sh
python3 docs/notes/encyclopedia/build.py --extended --through 3-5 --withdraw-lines 3.5.42
python3 docs/notes/encyclopedia/build.py --extended --through 4-176 --withdraw-lines 4.58.59
python3 docs/notes/encyclopedia/build.py --extended --through 4-347
```

最后一例按文件号截止。文件 347 的原题为 348，能查到气囊蛊包装出售。再读一个文件才有本表所引的“胆识蛊是凡蛊”。“三转”属于气囊蛊，不给胆识蛊补转数。

## 五天用量与两笔差额

[三题账目](../three-questions.md#方源点钱时为什么和支出表差了三块)沿用[第 23 节的两本账](../10-expenses.md#第-23-节的两本账)。同一行可以支撑几件事。撤去第 50 行，列账、重算和三块差额一起退出，头名题中的方源自述也退出，点钱仍在。

```sh
python3 docs/notes/encyclopedia/build.py --through 1-23 --withdraw-lines 1.23.43
python3 docs/notes/encyclopedia/build.py --through 1-23 --withdraw-lines 1.23.47
python3 docs/notes/encyclopedia/build.py --through 1-23 --withdraw-lines 1.23.50
python3 docs/notes/encyclopedia/build.py --through 1-39 --withdraw-lines 1.23.36 --withdraw-lines 1.23.47
```

- 第 43 行只影响预付款及其能否解释差额的问题。只扣原文列项仍算得 23 块，实点仍是 20 块。三块去向待核。
- 第 47 行同属花瓣心算和青竹酒日耗。撤后不再给出按此次心算折出的 14.4 块。第 49 行仍记十六天花了 14.5 块。
- 最后一例在第 39 节仍能按单喂每顿两片换算出五顿。两处日食量均已撤回，不再给出喂五天要二十片的说法。保存期另查第 67 行。

结构化候选用 `amounts` 区分成交量和实付、单喂食量、折算顿数及五日用量。原模板的 `price.five.amounts.quantityForFiveDays` 移至 `price.fivedays.amounts.quantityForFiveDays`，只随日食量依据出现。人审标记沿用原模板的五处判断边界，包括方源当时的估计与回忆。所有记录仍为候选。

两版试读副本都用五日用量作为模拟价的前提。只撤 `price.fivedays`，模拟价退出，已有成交、五顿换算和无存储手段时的保存期限仍能分别核对。

## 从推石经过查到传承布置

[第 71 节](../11-inheritance.md)写方源这一次推不动巨石。石头至少有五六头野猪那么重，是他的估量。第 79 节才读到他回想上周推了四十五步，这回到第五十步时巨石已上台阶。再推几步，绕过去才到密室。不能从中算出推石所需的最低气力、尝试总次数或走完全程的准确步数。

```sh
python3 docs/notes/encyclopedia/build.py --all-notes --through 1-71
python3 docs/notes/encyclopedia/build.py --all-notes --through 1-79 --withdraw-lines 1.79.12
python3 docs/notes/encyclopedia/build.py --all-notes --through 1-79 --withdraw-lines 1.79.22
python3 docs/notes/encyclopedia/build.py --all-notes --through 1-79 --withdraw-lines 1.79.32
python3 docs/notes/encyclopedia/build.py --all-notes --html-v3 > reader-attributes.html
python3 -m unittest discover -s docs/notes/encyclopedia
```

| 撤去哪一行 | 随之退出 | 仍可单独查到 |
| --- | --- | --- |
| 卷一文件 79 第 12 行 | 上周推了四十五步和依赖这段回忆的起推条件讨论 | 这次滚动和上台阶的步数 |
| 卷一文件 79 第 22 行 | 第五十步这个确数 | 第 23 行写巨石上台阶，第 24 行写绕石抵达密室 |
| 卷一文件 79 第 32 行 | 当场炼化玉皮蛊及包含炼化的先后顺序 | 第二朵花里藏的蛊虫、后来推开石门的动作 |

[属性版模板 d1e973c](https://github.com/johnnyzhang-eng/gu-derivation/commit/d1e973c950e215025e1f6cfe6233a52ae6e66c7e)把词条属性和人物经历分开。生成副本需本地有该提交，三份模板都按文件摘要识别。默认三题和五题不替换力量传承，载入十一题时沿用试读版四个编号并补入其他出处。不同版本的措辞和用途有变，用 `noteId`、`notePath` 及对应版本定位，不能按编号沿用审核结论。

在属性版选「试读待核词条」，查花酒行者。正文可见甬道、圆石、台阶及两朵花里藏的蛊虫。先读卷一文件 71，展开「原文索引」查估重，在文件 79 查上周的尝试。人物经过只提供定位，展开索引后可在「AI 能读到什么」看到 `source_locators`，需要完整经过和证据边界时用上面的限章 JSON。若限定范围内仅余人物出处，属性版不单列词条。未证、冲突仍须单独展开，默认答复为空。属性版沿用胆识蛊词头，栏目版用魂魄与修炼，两者均可回查原考据。

## 真元与修为

第 17 节的一丝真元和方源自述可从原酒虫词条回查。本题从第 29 节的半成写起，方源当时还是初阶。第 35 节高碗看到月刃断骨，旁白再次给出方源的实际修为。读到第 43 节还能追问，整片元海都精炼过，是否已经晋阶？查[真元与修为](../07-essence.md)的 `cultivation.full`。三版试读副本均保留酒虫原条目，修炼体系下另列这道题。

```sh
python3 docs/notes/encyclopedia/build.py --all-notes --through 1-35 --withdraw-lines 1.29.29
python3 docs/notes/encyclopedia/build.py --all-notes --through 1-43 --withdraw-lines 1.29.29 --withdraw-lines 1.35.17
python3 docs/notes/encyclopedia/build.py --all-notes --through 1-52 --withdraw-lines 1.50.87
python3 docs/notes/encyclopedia/build.py --all-notes --html-v3 > nine.html
python3 -m unittest discover -s docs/notes/encyclopedia
```

- 第一条命令下，`cultivation.quality` 依据第 35 节的 `actual`。第二条再撤这处，改用第 43 节的 `full`。若连第 43 节第 10 行也撤去，下一条直接对照两种品阶的依据在第 70 节第 71 行。此处只列可独立支撑的几组原文。
- 第三条撤去晋阶自述，现场发言与破门的先后关系及相应冲突随之退出。光膜转成水膜、当堂答辩、家老确认仍各有依据。撤第 52 节第 27 行，关于家老看见水膜的记录退出，口头确认仍在。用「家老验窍」和「家老确认修为」分开查，注意「家老确认」也可能命中头名奖励。
- 属性版先列真元与修为的区别、小境界次序和两种窍壁的形貌。原文索引保留个人经历。纠误栏另列高碗据以判断的伤势和旁白的反证。考据表中排除项用 `<br>纠正　` 分开被排除的说法和改正说明，输出为 `statement` 和 `correction`，两者一起撤回。仅供试读，默认答案为空。

## 重生与记忆

[同一轮重生的三处去向](../12-memory.md)接续[两次重生对照](../12-rebirth.md)。以下均用卷四**文件号**，例如 323 对应原题 324。候选的 `life` 标明本轮回溯，叙述里的前事仍按各行标注。上一次出世的缘由、方源当时的猜测和知情范围分别存放。人物认知、跨世比较、动机和归纳继续待人核对。

| 读到哪里 | 此时可以查什么 | 试撤一处 |
| --- | --- | --- |
| 322 → 323 | 从下探到未见台。另在地沟循记忆拾材，十八块全部到手 | 撤 323 行 24，总数和带数量的两地对读退出，拾取动作仍在。只撤 `rebirth.memory` 这条归纳，两地的现场记录仍能独立对读 |
| 323 → 324 | 到村见树，次章交代缺什么、如何护树 | 撤 324 行 22，失去不能移栽的直接记载，行 28–29 仍可查采果所需的蛊 |
| 327 → 330 → 331 | 渡劫前大量采果，渡劫后采果，战后回福地一个多月后摘尽 | 逐次撤 327 行 82、330 行 3、331 行 83。`rebirth.fruit` 依次改用后两处，最后退出。没有从后文倒推出第一颗的日期 |
| 348 → 349 → 352 | 收到消息、叙述确认出世、夜里炼化、开始接管 | 撤 348 行 53，消息仍在。352 的题名不足以证明已经完成 |
| 353 → 354 | 彻底接管、实际催动、入台执掌 | 撤 353 行 33，无法再定位该句完成时点。行 31、34 可证归属，行 59 可另证接管，最后还有 354 的入台记录 |
| 357 → 359 → 360 | 他人代操、方源再用、台已瓦解 | 撤 359 行 99，360 行 62 仍能确认瓦解，无法代证残蛊去向。历史上已接管的记录依然有效 |

```sh
python3 docs/notes/encyclopedia/build.py --all-notes --through 4-323 --withdraw-lines 4.323.24
python3 docs/notes/encyclopedia/build.py --all-notes --through 4-331 --withdraw-lines 4.327.82 --withdraw-lines 4.330.3
python3 docs/notes/encyclopedia/build.py --all-notes --through 4-353 --withdraw-lines 4.353.33-34
python3 docs/notes/encyclopedia/build.py --all-notes --html-v3 > attributes.html
```

栏目版保留逐条经过。属性版从 323 起有可见属性，较早的经历只列出处。试搜「十八块」「大量采摘」「摘尽」「开始接管」「正式执掌」。按别名可以定位到出处，不因此把个人经历写成通用属性。十一题副本共选入 19 个词条，目录数量随章节和撤回变化。三个模板仍需各自的固定提交。

## 断粮与唤醒

[从自封的可能查到唤醒的现场](../08-sleep.md)。卷一第 40 节举了酒虫结茧的例子。第 42 节亲眼能看到醒来的是蟾蛊。到第 56 节，方源却说末石里有酒虫。把三个问题分别检索，才看得出店员能为哪件事作证。

| 卷一文件 | 可以查到什么 | 撤回哪一处试试 |
| --- | --- | --- |
| 40、63、91 | 断粮通常会饿死。少数蛊能自封，还需要特定条件 | 撤 40 行 22，常态仍见行 17。再撤 17，可到 63 行 78 查常态与罕见性。再撤 78，91 行 29 只补饿死风险 |
| 41、42 | 第四块引出误杀警告，第五块开出蟾蛊 | 撤 42 行 44，唤醒动作及其与炼化的先后退出，注入真元、炼化和旁人喊活蛊仍有出处。撤 41 行 72，第五块的现场串联退出，55、56 的店员证词仍按对话查阅 |
| 43、46、55、56 | 私解结果、预想托辞、给贾金生的回答、当众说法、店员证词各自可查 | 先撤 43 行 30，再撤 24。两处都撤后，口述没有了空石反证，店员仍不能证明末石的结果 |
| 61、63、105 | 前世曾有蛊饿死。花液能模拟封印。另有一只蒙汗蝶因缺食退化 | 撤 105 行 25，个体经历退出，青书提到的合炼路线和自封的白色蚕茧仍能分别查到 |

```sh
python3 docs/notes/encyclopedia/build.py --all-notes --through 1-56 --withdraw-lines 1.43.30
python3 docs/notes/encyclopedia/build.py --all-notes --through 1-56 --withdraw-lines 1.43.30 --withdraw-lines 1.43.24
python3 docs/notes/encyclopedia/build.py --all-notes --html-v3 > reader.html
```

试查「自封」「唤醒蟾蛊」「店员证词」「模拟封印」「退化还原」。属性版只把条件与一般说明放进正文，经历由原文索引定位。在栏目版或结构化候选里读完整经过。转数跟具体蛊虫走。第 105 节第 25 行的归属仍待成员判断。旧喂养笔记、力量传承的取蛊记录和原有酒虫词条保持原样。
