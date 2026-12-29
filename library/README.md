# 《蛊真人》资料馆

[第一阶段关系图册](../docs/atlas/README.md) · [第一阶段任务](https://github.com/johnnyzhang-eng/gu-derivation/issues/9) · [十二类全景图](docs/research/map.png) · [可编辑图源](docs/research/map.svg) · [按类查缺口](docs/research/README.md)

| 想做什么 | 从这里进 |
| --- | --- |
| 核对原文和资料 | [怎样交叉验证](../docs/notes/source-check/README.md) · [逐章比对](../docs/notes/source-check/editions.csv) · [按 102 条旧判断查原文](../docs/notes/source-check/claims.md) |
| 按卷读原著 | [卷一](data/raw/gu-zhen-ren-main/第1卷：魔性不改) · [卷二](data/raw/gu-zhen-ren-main/第2卷：魔子出山) · [卷三](data/raw/gu-zhen-ren-main/第3卷：魔头乱世) · [卷四](data/raw/gu-zhen-ren-main/第4卷：魔君纵横) · [卷五](data/raw/gu-zhen-ren-main/第5卷：魔王雄霸) · [卷六](data/raw/gu-zhen-ren-main/第6卷：魔尊永生) · [序](data/raw/gu-zhen-ren-main/·序/序.txt) |
| 按题名找章节 | [六卷目录](docs/chapter_index.csv) · [JSON](docs/chapter_index.json) · [逐行对照](notes/六卷目录逐行对照.csv) · [目录差异](notes/目录差异14处.csv) · [衔接](docs/CHAPTER_CONTINUITY_REVIEW.md) · [异文](docs/CHAPTER_VARIANTS.md) |
| 练习核对 | [第一批原文定位](notes/首批原文定位.csv) · [喂养与传承](docs/research/evidence.md) · [青茅山规则卡](docs/QINGMAO_RULE_CARDS.md) · [三人共研手册](docs/三人共研手册.md) |
| 找其他线索 | [97 个外部入口](docs/research/sources.md) · [入口核对](notes/已有97个入口核对.csv) · [现有覆盖](docs/research/coverage.md) · [候选材料](src/knowledge/candidate-packs/kx2) · [旧资料讨论](notes/discussions.md) |
| 查原件 | [底本说明](data/raw/gu-zhen-ren-main/README.md) · [考据说明](docs/资料与考据.md) · [审计](docs/source_audit.md) · [文件校验](docs/source_files.json) · [迁入清单](manifest.csv) |

## 版本与署名

仅供本私库小组内部查证。小说作者为蛊真人。Gu World 的 Hansen233sb 在 8757efe 整理并提交旧项目资料，johnnyzhang-eng 在 c35778a 补充了十二类图、入口和考据。清单按文件列原提交、整理者和两侧校验值。历史整理者与原著作者分列。新增的目录对照来自本小组第一阶段，外部目录仅作比对，保留第三方来源。

底本含 2,334 个编号章节、序和来源说明。原件、索引、图和证据表保留原字节。用文件号定位，题号不同就并列写明。下载本分支后在仓库根目录运行 `node library/scripts/check_shared_sources.mjs` 可验证底本和索引。核对文件一致性无法排除原版本身的缺字和错号。

## 如何阅读旧材料

这份归档保留旧版笔记、设计记录和测试报告的历史语境。资料图和考据引用的旧原型片段以只读文本保存，旧项目其他开发路径仅供追溯。旧记录的命令、阶段、协作要求和模拟数值仅描述当时情况。当前工作以 [#9](https://github.com/johnnyzhang-eng/gu-derivation/issues/9) 为准。新考据分单写进仓库根目录的 `docs/notes/`，不改原件。
