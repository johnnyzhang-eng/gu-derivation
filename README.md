# Gu Derivation · 蛊·衍化

Gu Derivation 的目标是构建一个以《蛊真人》为蓝本的修仙世界模拟器。玩家做出选择时，其他人物也会根据各自的目标、手中的资源和当时掌握的情报采取行动。一次交易、一条误传的消息，或一次未能兑现的承诺，都可能改变后续的局势。

## 当前阶段 · 原著考据与资料整理

**人物在当时知道什么？手上的资源允许他做什么？一项行动还需要哪些条件？** 第一阶段从原著中寻找这些问题的依据。

以[头名榜单](docs/notes/notice.md)为例，方正在张榜前就听侍卫说方源得了第一，当时并不相信。原文没有交代此前是否有人告诉过他。整理时间线时，需要分别记录消息传到、人物相信和结果公开的时间。把三者合成一个时间点，会改变对人物行为的解释。

目前的工作集中在资料库、原文核查和检索工具。模拟器尚未进入开发阶段。

### 已有成果与待核问题

| 方向 | 已有成果 | 仍需核查 |
| --- | --- | --- |
| [原著版本与检索](https://github.com/johnnyzhang-eng/gu-derivation/issues/31) | 六卷 2,334 章已与读者修订本[逐章对照](docs/notes/source-check/README.md)，可查[差异位置](docs/notes/source-check/editions.csv) | 异题、重号和异文的来源，哪些差异会改变原意 |
| [人物与事件](https://github.com/johnnyzhang-eng/gu-derivation/issues/32) | [关系图册](docs/atlas/README.md)整理人物与事件线索，[时间线样例](docs/notes/notice.md)区分亲历、转述和推断 | 同一人物在不同时间掌握的情报，前世与此世的事件差异 |
| [规则与全库核查](https://github.com/johnnyzhang-eng/gu-derivation/issues/34) | [六类规则](docs/notes/rules.md)覆盖修炼、蛊虫、流派与道痕、资源与经济、杀招与传承、天地法则 | 规则的前提、例外，以及修订一条结论会影响哪些记录 |

[图谱引文核查](docs/notes/source-check/graph-check.md)在 24,390 处引用中定位到 23,809 处，另有 581 处[待查](docs/notes/source-check/graph-lines.csv)。定位到原文后，还需结合上下文判断引文能否支持对应的关系。

## 查阅资料

- [资料馆](library/README.md)收录六卷底本、章节索引、旧笔记和[外部资料索引](library/docs/research/sources.md)。
- [三道考据示例](docs/notes/three-questions.md)从榜单、白豕蛊和月兰花瓣出发，展示如何从一个问题追到原文及其限制条件。
- [核查流程图](docs/notes/source-check/phase-one.png)和[两轮盲读记录](docs/notes/source-check/trial/README.md)说明如何对照全章寻找反例。[万军蚁穴](docs/notes/source-check/trial/ant.md)是区分准备时间与发动速度的例子。
- [旧库候选条目](docs/notes/source-check/claims.md)和[图谱排查清单](docs/notes/source-check/triage.md)保留待核线索。设定百科的查阅方式仍在[讨论与试读](https://github.com/johnnyzhang-eng/gu-derivation/issues/35)中。

## 参与项目

从[十二类考据问题](docs/phase-one/README.md)选择一个具体问题，在[任务总览 #9](https://github.com/johnnyzhang-eng/gu-derivation/issues/9)查看进度和相关 Issue。提交资料时注明版本、卷章、行号和仍待确认的内容。

[贡献指南](CONTRIBUTING.md) · [提出问题或勘误](https://github.com/johnnyzhang-eng/gu-derivation/issues/new/choose) · [补交已有材料](https://github.com/johnnyzhang-eng/gu-derivation/issues/1) · [阶段提议](.github/ISSUE_TEMPLATE/03-stage.md) · [Agent 指引](AGENTS.md)
