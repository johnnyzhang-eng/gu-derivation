# 阶段一 · 六卷对照与设定核验

[分工 #9](https://github.com/johnnyzhang-eng/gu-derivation/issues/9) · [逐章差异和行号](editions.csv) · [102 条候选逐条回查](claims.md) · [六处章题 #31](https://github.com/johnnyzhang-eng/gu-derivation/issues/31) · [异文核对 #32](https://github.com/johnnyzhang-eng/gu-derivation/issues/32) · [资料馆](../../../library/README.md)

[两轮盲读与纠错](trial/README.md) · [万军蚁穴规则样例](trial/ant.md) · [图谱排查清单](triage.md) · [24,390 处引用与反例](graph-check.md) · [214 条引文缺口](gaps.md) · [581 处未匹配引用的分章回查](segments.md) · [十二类可选任务](../../phase-one/README.md)

![双向核对、酒虫反例和换段查漏](phase-one.png)

2026-12-29 快照。原作作者为蛊真人。底本固定在本仓 [30d1bdc](https://github.com/johnnyzhang-eng/gu-derivation/tree/30d1bdc087c14e40a91e89be39f7a37f7f65daa9/library)，保留原文件名、首行题号和字节。下文是可复查的机器比对和候选解释，尚未由其他成员签认。

## 哪些数据现在就能用

| 对象 | 已经做到 | 仍需核对 |
| --- | --- | --- |
| 六卷和序 | 2,334 章和序符合随库清单。卷内文件号连续，剔除标题和空白后没有两章完全相同 | 未拿到首发全本，无法排除两份传本同时缺字或同源改动 |
| [旧库结构化候选](../../../library/src/knowledge/candidate-packs/kx2/candidates.json) | 57 个实体、102 条判断，166 次引用落到 125 个不同片段。证据表共 159 段，来自 64 章，均校验了位置和摘要值 | 102 条的人工状态均为未复核。34 段未被这批判断引用，不能据此判定无用 |
| [十二类首批判断](../../../library/notes/首批原文定位.csv) | 有 28 处本库定位和 1 处外部目录定位 | #9 记录为 0/12，另一个成员需按同一版本确认。和上面 102 条有重叠，不相加 |
| [97 个入口](../../../library/docs/research/sources.md) | 保留查找位置。按图谱、Wiki、时间线等来源分别回查 | 网址数量不能说明独立证据数量。未逐站复查，暂不估计全书总缺口 |

旧候选的原分类为修炼体系 40、蛊虫 30、人物 16、时间线 13、杀招与传承 3。原著版本、地理、势力、种族与生灵、流派与道痕、资源与经济、天地法则这七类在这批里没有单列。已有的笔记和图仍可用来找材料。

## 正文有差异的 1,070 章该怎么看

对照 [OborozukiNoYume 收录的读者修订本](https://github.com/OborozukiNoYume/reverend-insanity-knowledge-graph/tree/0cb8be293e87e1c4e7956c7382424ec89bdaa372/source)。按卷和卷内顺序配对，去掉七个无更标题，另排除序、卷名、末尾“未完”“待续”和附录。两边各有 2,334 章，2,329 章完整题名一致，五个异题见下表。先去掉正文空白再比较，1,264 章相同，1,068 章文字或数字不同，2 章仅符号不同。差异章节中 879 章等长、191 章不等长。一个字也可能改变事件，篇幅差不能用于判断哪版正确。

[逐章表](editions.csv)中左边是本库文件内行号，右边是对照本整文件行号，均从 1 开始。每组是按非空行对齐后的一段差异，“在某行后”代表这一侧没有相应行。表内保留首行题名，正文和外部全文都不另存进仓库。

| 卷 / 文件 | 对照本行 | 为什么先看 |
| --- | --- | --- |
| [二 / 27](../../../library/data/raw/gu-zhen-ren-main/第2卷：魔子出山/第27章.txt#L89-L130) | 19692–19699、19701–19702 | 本库 97 行称兄妹被传走，130 行又提及尸骸。另一传本给出不同经过。两版去空白字数相差 132 |
| [二 / 32](../../../library/data/raw/gu-zhen-ren-main/第2卷：魔子出山/第32章.txt#L79-L81) | 20287 后 | 前世回忆与此世去向分开读。对照本少了本库 80–81 行对应的说明，全章净差 131 |
| [四 / 348，原题 349](../../../library/data/raw/gu-zhen-ren-main/第4卷：魔君纵横/第348章.txt#L80-L87) | 89891 | 两版均 3,033 字符。83 行报讯目标分别为战仙宗、天莲派，87 行实际抵达天莲派。分别记人物说法和行动 |
| [六 / 75](../../../library/data/raw/gu-zhen-ren-main/第6卷：魔尊永生/第75章.txt#L1-L3) | 186715 后 | 相差 15 字符，先区分内嵌篇标题和故事正文。不能只按长度补文 |

## 章题如何检索

比对底本、上面的修订本及 [SherlockLiu140 的目录](https://github.com/SherlockLiu140/gu-zhen-ren-wiki/blob/5500d11450eda40df38a8c13ceeddf3bbefc2ca6/corpus/index.json)，合计六个不同位置。下表可以按任一题号或别字找到同一文件。原始编号暂不改写。[BookLink](https://booklink.me/catalog-1-2527417.html) 的 12 月 28 日留存目录在这六处均与底本整题一致，今天访问只到验证页。它是历史线索，不能替代作者校订。

| 卷 / 文件 | 题名线索 | 底本题号或写法 | 修订本 | Wiki 目录 | BookLink cid |
| --- | --- | --- | --- | --- | --- |
| 五 / 320 | 紫血先河陷武庸 | 323 | 321 | 321 | 313853417 |
| [五 / 331](../../../library/data/raw/gu-zhen-ren-main/第5卷：魔王雄霸/第331章.txt#L1-L2) | 方源战黑莬 | 332，题中莬，正文菟 | 菟 | 莬 | 314846539 |
| 五 / 518 | 感化方源 | 523 | 521 | 521 | 346332868 |
| 五 / 736 | 恩将仇报！ | 745 | 741 | 741 | 383082488 |
| 六 / 366 | 天庭觉悟 | 含加更附注 | 无附注 | 无附注 | 467871812 |
| 六 / 368 | 方源、巨阳战星宿 | 无句号 | 无句号 | 有句号 | 468269396 |

[旧目录的 14 处差异](../../../library/notes/目录差异14处.csv)含三处题号、两处附注或句末标点、七处无更和两篇另列。新增“莬 / 菟”来自正文修订本，不能把两张表的数量直接相加。目录末尾的《狂与蛮》和《剑下败将——厉煌传》先列为疑似番外，未确认首发、篇幅与版本，暂不计入主线缺章。

## 前人整理的材料能信到哪一步

- [外部图谱](https://github.com/OborozukiNoYume/reverend-insanity-knowledge-graph/tree/0cb8be293e87e1c4e7956c7382424ec89bdaa372/data)按固定提交的 15 张实体表逐一计数为 3,681 项。12,168 条关系里，严格按两端名称和类名匹配为 5,942 条。沿用旧索引把“势力”映成“势力组织”、“蛊阵”映成“阵法”后为 7,227 条。余下 4,941 条有名称或类别缺口。即使对上，也没有验证归属、发生时间或因果。
- 从卷一开始扫描底本正文，按名称逐字检索，严格按底本完整题名匹配图谱所报首章时，首个字面命中与所报首章同章 2,560 项、早于该章 966 项、晚于该章 82 项、无法直接比 73 项。这里先不合并异题。例如“墙角虎”因卷五文件 331 的“莬 / 菟”落在无法直接比一组。若仅补这个别名，第 57 行能对上，同章增至 2,561 项，仍有 72 项待查。例子是[图谱角色表第一项](https://github.com/OborozukiNoYume/reverend-insanity-knowledge-graph/blob/0cb8be293e87e1c4e7956c7382424ec89bdaa372/data/角色.json)填了第一百一十一节，方源二字在[卷一第一节第 2 行](../../../library/data/raw/gu-zhen-ren-main/第1卷：魔性不改/第1章.txt#L2)已出现。子串、重名、别名和讲述往事都影响结果，字面命中不能当出场时间。
- [Wiki](https://github.com/SherlockLiu140/gu-zhen-ren-wiki/tree/5500d11450eda40df38a8c13ceeddf3bbefc2ca6/wiki/entities) 281 项按所属卷分为 210、61、10，后面三卷没有单列条目。544 条事实或关系引用的章都能映射到本库，但仍有下文的反例。[资料说明](https://github.com/SherlockLiu140/gu-zhen-ren-wiki/blob/5500d11450eda40df38a8c13ceeddf3bbefc2ca6/NOTICE.md)分开规定代码和资料的使用范围。本仓只留定位和自己的核查结论。
- [InkSoul 时间线](https://github.com/heruixii/InkSoul-/tree/62d3cb47c02c44f2c71a38f7e7550778076ec229/data/novels/gu_zhen_ren___gu_zhen_ren)的 1,878 条记录逐字段均能在 6,374 条事件内找到，已按重复次数比对。与 [#30](https://github.com/johnnyzhang-eng/gu-derivation/pull/30) 所述一致，两表只计一个来源。

## 用一个错例检验流程

[酒虫条目的第三条事实](https://github.com/SherlockLiu140/gu-zhen-ren-wiki/blob/5500d11450eda40df38a8c13ceeddf3bbefc2ca6/wiki/entities/gu/jiu-chong.json#L29-L35)把方源的计划写成了结果，所标两章都能找到。

| 记录 | 本库证据 | 处理 |
| --- | --- | --- |
| 方源打算把酒虫炼成本命蛊 | [卷一文件 17，题 17，行 47](../../../library/data/raw/gu-zhen-ren-main/第1卷：魔性不改/第17章.txt#L47) | 按当时意图记录 |
| 方源在这一世的本命蛊是春秋蝉 | [文件 19，题 19，行 51–61](../../../library/data/raw/gu-zhen-ren-main/第1卷：魔性不改/第19章.txt#L51-L61) | 有人物自述和叙述支持。排除“酒虫已成为方源本命蛊”这一读法，待另一位成员回查 |
| 酒虫和花酒行者的关系 | [文件 17，题 17，行 64–66](../../../library/data/raw/gu-zhen-ren-main/第1卷：魔性不改/第17章.txt#L64-L66) | 主人不同，另记一条 |

[两轮实际试验](trial/README.md)发现两个读者会一起把替身当真身、把旧情报当现状。常规检查交给独立 Agent，读全章、查前后反例、标明范围。身份、因果和版本分歧交给人，其他资料继续整理。旧库和首批表的人工字段保留原状。阶段扩大另走[阶段提议](../../../.github/ISSUE_TEMPLATE/03-stage.md)。

## 复算

从仓库根目录运行前三条即可检查本库与候选索引。其余步骤需要手头已有的固定版材料，脚本只读输入，不联网。对照结果写到新文件。Python 3.10 以上，无额外依赖。外部原件不要提交。

```sh
node library/scripts/check_shared_sources.mjs
python3 docs/notes/source-check/check.py
python3 docs/notes/source-check/claims.py | diff -u docs/notes/source-check/claims.md -
python3 docs/notes/source-check/compare.py "$SECOND_EDITION" /tmp/gu-editions-new.csv
diff -u docs/notes/source-check/editions.csv /tmp/gu-editions-new.csv
python3 docs/notes/source-check/crosscheck.py "$GRAPH/data" "$WIKI/src/data/wiki.json" "$WIKI/corpus/index.json"
python3 docs/notes/source-check/locate.py "$GRAPH/data" "$SECOND_EDITION"
python3 docs/notes/source-check/gaps.py "$SECOND_EDITION"
python3 docs/notes/source-check/crosscheck.py --ink "$INK/events.json" "$INK/timeline.json"
```

修订本 SHA-256 为 `98eaf6f1bfc32d8ecb5228e44a11765343d2a8daee17fe8a9c2079dc6639b497`。`$INK` 指向上述 InkSoul 项目的 `data/novels/gu_zhen_ren___gu_zhen_ren`。实体、关系、事件和 Wiki 的 Git 对象号见 [pins.json](pins.json)。[图源](phase-one.svg) 与统计均为本次快照，后续进度以各单和 PR 为准。
