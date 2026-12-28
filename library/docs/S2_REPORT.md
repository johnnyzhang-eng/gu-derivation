# 第二阶段首轮 · 青茅山凡人生计

> 历史资料的团队阅读副本。未随仓库提供的证据和旧包仅保留名称。[当前复验说明](REVIEW_CURRENT.md)

2026-12-24　[工作单](../ROADMAP.md) · [代码与规则](TECHNICAL_ARCHITECTURE.md) · GPT 复审入口 · 运行记录

## 当前判定

S2-01 至 S2-05 的首轮功能在本机通过。S1 基线的五项问题另有 [S1R 复审报告](S1R_REPORT.md)与最终包独立解压实测。用户明确要求修复并开始第二阶段，因此分成前后两个快照。两个阶段的外审结论及用户验收都待回填。本轮止于 S2，保留原有修炼与蛊虫内容。

| 验收点 | 本轮证据 | 适用边界 |
|---|---|---|
| 发现收入、付得起生活费 | 寨门招工牌、不开窍过一年 | 一个雇主，固定工价和饭价 |
| 工时、身体与中断 | 本机用例（旧项目路径 `../tests/livelihood-s2.test.mjs`）、重活预告、实际擦伤 | 疲劳、饱腹、掌伤、休息、探索和闭关。无完整疾病或死亡 |
| 资金门槛与失败后恢复 | 第一轮、第二轮、两条实机分支 | 14 条均衡档到五转初阶。未涉及首炼、喂养闭环或成尊 |
| 授权、交易、旧档、分支与读回 | 正式网页、前轮反例、双世界三线 | 本地确定性操作或模拟模型，未作真实模型评测 |
| 完整性与交付 | 主工程、便携、候选复跑 | 无原著环境只复核不依赖原书的路径。最终 ZIP 的解压实测另存同名 .verified.json |

## 游玩与规则

原项目用 `npm.cmd run web` 构建并启动。新游戏默认勾选“凡人生计”，可取消。旧世界或直接请求未传 `livelihood: true` 时保留原状。试行世界开局在山寨入口，可点“看看招工牌”，也可从行旅或随身册打开“生计”。试输入“我做三小时短工”，结算后输入“花一枚元石吃饭”。观察工钱、饭钱、工时、伤势与饱腹。身无分文又饥饿时可从入口去山径，输入“我在山径采野果充饥”，再回寨门。这里的整句短指令和按钮均可离线操作。普通自由推演仍按原模型配置。

所有以下数值为 C 类原创试行，版本 `qingmao-living-C/1`，不宣称原著设定。规则随建档头保存。既有元石、真元、酒虫价格、修炼倍率、冲关消耗及单次借用上限不变。

- 开局世界钟 06:00，粮仓有 64 枚元石和 8 份食材。每日 06:00 至 18:00 招工，每人每日最多 6 个整小时。晒谷每小时 1 枚、疲劳加 14，扛粮每小时 2 枚、疲劳加 26。重活使疲劳达到 70 会擦伤，预计超过 90 的工时无法开始。伤后累计休息满 7200 秒才恢复。
- 每工时耗去两小时饱腹余量，包含实际过去的一小时。只付完成的时数，零工时拒绝并保持原状态。工资由粮仓转给玩家，同时按劳动产量入库 1 或 2 份食材。饭钱回到粮仓，食材扣 1 份。等待不会凭空增加现金。雇主账户与普通商贩分开。
- 饱腹余时最多 6 小时可在寨门付 1 枚吃饭，耗时 900 秒，饭后可饱 12 小时。最多剩 2 小时可在山径采食，耗一小时、疲劳加 8、饱 6 小时，无可出售存货。探索、重活与闭关受身体状态约束，闭关因饥饿提前结束时不给后续动作默认授权。普通温养仍按原规则。
- 快捷动作和精确短句都受正式会话、地点、修订、幂等、权限、预算和事务约束。模型提议生计或把生计混进组合行动会被拒绝。非整句或含糊语句可能交还既有自由输入流程。指令解析不保证理解所有中文口语。

## 经济和成长对照

复跑脚本以原生 SQLite 逐条提交真实游戏指令，使用均衡预设、NPC v2 和固定随机种子。每笔生计指令立即同 ID 重放，比较回执。每条路线都检查粮仓两种资产、关闭重开后的完整状态摘要及生计投影。测试没有改已有存档，也未用模拟提案赠送资源。常规回归中另有故意构造的空钱包、稀缺库存和错误分录，用于查错。

### 未开窍角色

出发时有 20 枚元石，未启用任何修炼收益。每日尝试晒谷 4 小时、按饱腹余时买饭、休息至次日。第 1 天有开局饱腹，买 2 顿。此后每天买 3 顿。每个节点检查工资与饭钱、雇主余款与食材、跨天额度、休息后疲劳和饱腹。两个样本独立开局，在各自终点前往商贩处询价、按价买 1 只酒虫。

| 样本 | 截至第几天 | 工钱 | 饭钱 | 购前 | 购后 | 粮仓元石 / 食材 | 回合 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 月度 | 30 | 120 | 89 | 51 | 43 | 33 / 39 | 182 |
| 全年 | 365 | 1156 | 1094 | 82 | 74 | 2 / 70 | 2192 |

第 61 天粮仓首次在支付工钱后归零。当天随后两顿饭让账房收回 2 枚，次日早饭再收到 1 枚。第 62 天起，申请 4 小时实际只能做 3 小时。后续每天工资与饭钱相抵。角色能靠这个日程生活，单一雇主的净收入来源却会见底。仅以“活着”为指标会高估完成度，因为当前没有自然饿死机制。全年试验主动检查了饱腹与现金流。

### 七档资质的两轮对照

开局 20 枚，购买分组按当面报价先支付 8 枚。真实资质用万分数表示，例如 48.25% 为 4825。依次四次跨转开销为 5500、7000、9300、9500。理想资金下界是四次满海后各自非负缺口的总和除以 600，再向上取整。该数不计失败重试，未计单次十枚上限的操作安排。在 30.00% 至 59.99% 的 3000 个离散值中，不买时 1825 个开局缺钱，买后 3000 个都缺。向上继续查得两种方案下界首次可覆盖处分别为 48.25% 和 62.00%。

| 真实资质 | 买酒虫 | 购物后 | 公式下界 | 开局缺口 | 失败 | 工钱 | 饭钱 | 采食次数 | 修炼实耗 | 到五转余钱 | 回合 |
|---:|:---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 30% | 不买 | 20 | 33 | 13 | 2 | 28 | 6 | 2 | 42 | 0 | 1011 |
| 30% | 买 | 12 | 33 | 21 | 2 | 26 | 4 | 2 | 34 | 0 | 1008 |
| 40% | 不买 | 20 | 26 | 6 | 1 | 12 | 2 | 1 | 30 | 0 | 746 |
| 40% | 买 | 12 | 26 | 14 | 2 | 23 | 4 | 2 | 31 | 0 | 768 |
| 48.24% | 不买 | 20 | 21 | 1 | 1 | 10 | 2 | 1 | 28 | 0 | 624 |
| 48.24% | 买 | 12 | 21 | 9 | 2 | 21 | 5 | 2 | 28 | 0 | 647 |
| 48.25% | 不买 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 20 | 0 | 610 |
| 48.25% | 买 | 12 | 20 | 8 | 2 | 21 | 5 | 3 | 28 | 0 | 651 |
| 59.99% | 不买 | 20 | 14 | 0 | 0 | 0 | 0 | 0 | 14 | 6 | 506 |
| 59.99% | 买 | 12 | 14 | 2 | 1 | 8 | 2 | 1 | 18 | 0 | 527 |
| 62% | 不买 | 20 | 12 | 0 | 0 | 0 | 0 | 0 | 12 | 8 | 490 |
| 62% | 买 | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 494 |
| 98% | 不买 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 330 |
| 98% | 买 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 334 |

每轮 14 条路线累计 8746 回，另有未开窍样本。8 条路线合计发生 13 次资金不足的冲关失败。上述“修炼实耗”含失败损失和提前化用。每条都符合 购物后余额 ＋ 工钱 − 饭钱 − 修炼实耗 ＝ 到五转余钱。两轮除世界摘要、文件字节和重开计时之外的记录逐项相同。不同世界有各自标识，跨世界不要求摘要相同，每个世界自身重开前后必须相同。此处将酒虫作为开局消费，仅验证既有成长路径，未依靠酒虫炼化提速。

### 30% 已购酒虫的实机恢复

这一路径两次在失败后需要 11 枚。原网页即使真元已满也建议先恢复，不能解决资金障碍。修正前和修正后取自同一节点。现在点“查看生计”可见短工和采食路径，筹齐后网页提示先化用 1 枚，再明确借用 10 枚。没有提高授权上限，也不自动借钱。

从直接路线第 1006 回备份恢复，保留该主线，在两次失败并休养后的历史点分开建线。以下仅所列区间逐步点击网页，前置长档由脚本提交正式回合构建。

| 分支 | 起点 | 劳动 / 饭钱 | 回到灵泉前 | 化用后 | 结果 |
|---|---|---|---|---|---|
| 三升四 | 第 529 回，0 枚 | 13 / 2 | 第 540 回，11 枚 | 剩 10 枚 | 第 543 回四转 |
| 四升五 | 第 993 回，0 枚 | 13 / 2 | 第 1004 回，11 枚 | 剩 10 枚 | 第 1007 回五转 |

两条线各 14 次实际提交。浏览器刷新并关闭服务重开，核对分支、生计投影、晋升与原主线摘要。逐步记录 · 操作日志。脚本路线在回到灵泉后另休息 16800 秒，两个节点分别在第 544 与 1008 回晋升，网页路径根据真元已满省去这一次休息。截图“筹齐”取在随后移动至灵泉时，资金节点与拍摄节点相差一回。

## 自审、纠正与回归

### 已修正的产品问题

1. 旧环境不能接工。最初五例先失败，再接入新规则、双向分录和生计投影。第一轮通过后扩到 13 个 S2 用例，见 主工程 TAP。包括支付方只剩一枚、无饭、疲劳余量、碎片休养最后一秒、饥饿截断后禁止追加支出、失败回滚、同号异文、分支和恢复。
2. 商贩报价在截止秒仍能成交，旧面板却已隐藏。原浏览器失败后修正界面比较、在场和售罄提示。实机截图及精确分录覆盖第 660 秒允许、分支第 661 秒拒绝。买方支付 8 枚，商贩从 12 到 20。另有其先前自主交易所得 2 枚，排除创世余额和无关流水。
3. 早期提案视图通过展开对象带上了新增面板。本地模拟检查失败后固定旧提案允许的字段列表，复验通过。完整工账、饱腹余时和掌伤字段不直接交给模型。原有玩家可见回合正文、背包与疲劳仍参与原上下文。此次没有向外发送真实请求。
4. 文字解析曾丢掉“在寨门”的条件，让山径上的角色能执行“我在寨门采野果”。原反例后按动作校验指定地点，网页按钮、Ctrl+Enter 及服务端分别拦截，避免付费推演或写入。服务端复验 · 390 宽冲突提示。正确的整句仍能提交。
5. 页面原先在满海且差额超单次十枚时建议恢复真元。改成显示现有余额与差额、直达生计、提前化用和借用上限，保留由玩家自己决定是否承担风险。两次长档分支均实际晋升并重开，操作记录见上文。

### 测试过程中的失败记录

- 初始夹具把原生 SQLite 的无原型行交给普通对象摘要，先修正快照取值。首次恢复测试重复打开已由恢复函数返回的库，导致临时清理失败。改用返回的句柄并关闭，已复测。未变更正式存储协议。
- 主工程和便携各一次 7 例失败。模板测试沙箱漏装新组件和帮助函数，补回真实依赖后两组 24 例通过。迟到列表断言未放宽，另独立重复 5 轮，再经正式浏览器、全量和便携入口检查。未将当次列表失败归因为已证实的生产缺陷。
- 移动浏览器建档夹具误以为一定首开，改为明确新建世界。商贩测试曾把既有自主收入漏掉，又重复计算创世入账，改按实际交易分录与前后余额分别核对。双分支脚本起初误以为只有一次超限，修正为两处各走一遍。
- 共享类型收紧时触发工牌可能为空，改用同一份已检查局部引用，重新做类型检查和生产构建。release 目录是最后一版 v7 的实机证据。peak 截图使用 v6 和修改提示前的 v3 对照，v7 追加地点冲突检查。隔离复跑以新构建重走两条分支，无须这些旧构建。

### 第一阶段回归与实测边界

| 检查 | 结果 |
|---|---|
| npm test 与 TAP | 各 293 通过，0 失败，0 跳过。两次是同一套 |
| NPC、KX2 | 41/41 和本机 14/14。无原书 KX2 另跑时有两项依赖资料 |
| 便携 | 322 通过，0 失败。已包含 NPC 41，过滤原文项 2，Node 标示另跳过 10。不能叠加成总数 |
| 审核方原始脚本 | 预算 5/5、完整对照、同回异线拒绝、普通事件旧 SQL 未调用 |
| 混合万回合 | 100、1000、10000 回均读 64 个普通事件候选，返回 3 条。H0001 均回到第 10 回。两分支重开摘要一致 |
| 原生中断和竞争、旧开发预设 | 6 组各 6 例，305 至 307 回、306 恢复再提交并重试通过。原预设不用于判定均衡档成长 |
| 九次网页授权操作、考据、商贩 | 390 宽无世界无索引明确报错，0 命中、0 新世界。本机有索引两尺寸通过。三轮模拟商贩通过 |
| 生计网页 | 6 项。含无密钥输入、SSE 提交、伤停恢复、窄屏、历史隔离、关闭开关、面交与售罄。外部请求 0，页面错误 0 |

实际试验覆盖 Windows 本机回环与原生文件发布。真实断电、存储介质物理写满、跨文件系统仍属 R-04 未测。未进行付费调用或外发，费用 0 元。本机知识库相关测试只读既有资料，未更改原文、既有索引、个人存档或密钥。旧槽位缺少当年的独立锚点，无法追溯保证历史文件未被同时修改。

## 性能与后续工作

以下为同机合成样本，计时包含打开世界的完整校验，受并行测试和缓存状态影响。数据库字节不含外部备份和证据图片。

| 路线 | 进度 | 数据库字节 | 打开用时 |
|---|---:|---:|---:|
| 30 天后买酒虫 | 182 回 | 16,429,056 | 491 ms |
| 365 天后买酒虫 | 2,192 回 | 199,094,272 | 7,102 ms |
| 30% 已买酒虫，直达五转初阶 | 1,008 回 | 244,998,144 | 10,595 ms |
| 旧混合动作，无生计开关 | 10,000 回 | 125,829,120 | 3,647 ms |

合成档诊断只读临时库计数以及表和索引占用，不导出记忆正文。低资质路线第 1006 回备份分叉样本有 364,012 条记忆，其中 NPC 记忆 239,081 条、NPC 信念 119,538 条。记忆表与索引合计 221,171,712 字节，占该样本 241,455,104 字节的 91.6%。同一万回合对照只推进约 89 个游戏日，记忆 71,953 条。低资质均衡档推进超过 550 个游戏日。不能只看回合数估计存储成本。普通事件读取已有限额，冷启动仍要核验不可变记录。

下一轮先区分游戏天数、NPC 活动和真实提交次数对增量的影响，评估保留全部可追溯记录的存储方案，先在副本比较摘要、体积、冷开、备份和恢复。当前没有删除、折叠或跳过历史核验。单一雇主、固定工资和饭价、饥饿不导致自然死亡、普通温养无新增进食门槛、无完整重伤与治疗、寿命和身份机制均为本轮限制。闭关时钟尚不能代表完整仙窍时间差。详见[后续验收](../ROADMAP.md)。

## 文件与复跑方法

- 状态、指令和版本在 livelihood.ts（旧项目路径 `../src/game/livelihood.ts`）、living-orders.ts（旧项目路径 `../src/game/living-orders.ts`）、[domain.ts](../src/game/domain.ts.txt)、[qingmao.ts](../src/game/qingmao.ts.txt)、store.ts（旧项目路径 `../src/game/store.ts`）。authorization.ts（旧项目路径 `../src/game/authorization.ts`）、turns.ts（旧项目路径 `../src/web/turns.ts`）和server.ts（旧项目路径 `../src/web/server.ts`）负责入口与权限，local-story.ts（旧项目路径 `../src/game/local-story.ts`）给出本地回合正文。
- 正式网页见 App.vue（旧项目路径 `../frontend/App.vue`）、StatePanel.vue（旧项目路径 `../frontend/StatePanel.vue`）、LivingPanel.vue（旧项目路径 `../frontend/LivingPanel.vue`）、livingAdvice.ts（旧项目路径 `../frontend/livingAdvice.ts`）与 reader.css（旧项目路径 `../frontend/reader.css`）。专项复跑入口见下列命令。全部路径、对照 SHA 和未提交代码差异由 ZIP 内 WORKTREE_CHANGES.json、CYCLE_CHANGES.patch、REVIEW_MANIFEST.json 提供。
- 旧 S1R 包整包 SHA-256 为 `92f5de36d85f3f246a8055857aa3ae8c7c29add884123b3fef850991f70f127b`。S2 候选覆盖前包 460 个工作树文件。新增脚本 package_cycle.py 已支持 S2，白名单与 S1R 分开。源码摘要覆盖 src、frontend、tests、scripts、包配置、锁与根 TypeScript 配置。候选后仅补充报告、交接、路线和复跑证据，正式包重验源码摘要。整包校验另见随 ZIP 交付的 .verified.json。
- 解压到全新本地目录，在 Node 24.18.0、Python 3、离线 npm 缓存与已安装的 Edge 或 Chromium 下执行。无缓存请如实记录未测，勿接入个人环境或以替身替代正式依赖。下列 tmp 目录必须是新路径。不要在个人项目中执行 npm ci。已解压时可将验证路径替换为实际 ZIP 路径。

```powershell
$env:DEEPSEEK_API_KEY=''
python -X utf8 -B scripts/package_cycle.py S2 --verify <本次ZIP路径>
npm.cmd ci --offline --ignore-scripts --no-audit --no-fund
npm.cmd run typecheck
npm.cmd run web:build
node scripts/test_review.mjs
node --test --test-reporter=tap src/knowledge/candidate-packs/kx2/review.test.mjs
$env:GU_AUDIT_PROJECT=(Get-Location).Path
node --test --test-reporter=tap tests/fixtures/s1-independent/budget-contract.test.mjs
node tests/fixtures/s1-independent/slot-branch-substitution.mjs
node tests/fixtures/s1-independent/event-scan-probe.mjs
node scripts/audit_long_play.mjs 10000
node scripts/s1_browser.mjs tmp-ui --without-index
node scripts/s1r_browser.mjs tmp-guard
node scripts/play_npc_4a.ts tmp-merchant
node scripts/verify_path.mjs
node --test --test-reporter=tap tests/livelihood-s2.test.mjs
node scripts/s2_browser.mjs tmp-living
node scripts/verify_s2.mjs --survival
node scripts/verify_s2.mjs --year
node scripts/verify_s2.mjs
node scripts/s2_peak_browser.mjs tmp-peak
```

`verify_s2.mjs` 不传参数为 30 天及 14 路完整对照，顺序跑完需十余分钟，留足临时磁盘空间。可用 `--hardest` 单独核验 30% 已购路线。两轮全表为工作树直接实测，第二轮增加文件大小和重开计时。后续脚本增加整年核对及工时断言。压缩包独立复跑验收 30 天、365 天、30% 已购路线与两条真实网页分支，核对打包的两份全表，范围以复跑 JSON 的命令数组为准。无书环境不运行依赖正式资料的本机正向全量入口。脱敏记录不能代替原文真实性检查。

## 附录 · 整小时边界独立核算

补充用下方算式对照引擎，而非复制逐小时循环。取 9 个时刻、6 种饱腹余量、9 种疲劳、3 种已做工时、5 种账房余额、2 个工种和 3 种请求时长。合成状态仅含结算所需字段。总计 43,740 组，拒绝 39,612，部分 2,686，全额 1,442。594 组发生擦伤，128 组可做多个小时，逐小时与整段执行所得局部状态全部相同。伤停、错地点、过往回合和 NPC 调度另有正式档测试。本项未计算数据库读写、NPC 或界面耗时。

在解压根目录用 `node --input-type=module -` 从标准输入运行以下内容。

```javascript
import assert from 'node:assert/strict';
import {componentKey,key} from './src/game/domain.ts';
import {livingRules as rules,livingView,actOnLiving,validateLivelihood,checkLivingLedger} from './src/game/livelihood.ts';
const H=3600,who='player',bk=componentKey(who,'living.body'),fk=componentKey(who,'actor.fatigue');
const totals={tested:0,blocked:0,partial:0,complete:0,injured:0,split:0};
for(const tod of [0,6*H-1,6*H,12*H,17*H-1,17*H,17*H+1,18*H,24*H-1])
for(const fed of [0,7199,7200,14399,14400,43200])
for(const fatigue of [0,20,43,44,64,65,76,77,90])
for(const used of [0,5,6])
for(const cash of [0,1,2,5,64])
for(const job of ['light','heavy']){
 const tick=18*H+tod,earned=64-cash+used;
 const initial={meta:{tick},entities:{player:{location:'gate'},gate:{kind:'location'},ration:{kind:'item'}},
  balances:{[key('gate','coin')]:{amount:cash},[key('gate','ration')]:{amount:72-cash},
   [key(who,'coin')]:{amount:84-cash}},
  components:{[fk]:{value:fatigue},[bk]:{visibility:'secret',value:{version:rules.version,
   fedUntil:tick+fed,injurySeconds:0,workDay:1,dayHours:used,hours:earned,heavyHours:0,
   earned,spent:used,gathered:0}}}};
 validateLivelihood(initial,who);
 const rate=job==='heavy'?2:1,cost=rate===2?26:14;
 const window=tod<6*H?0:Math.max(0,Math.floor((18*H-tod)/H));
 const injury=rate===2?Math.max(1,Math.ceil((70-fatigue)/cost)):Infinity;
 const cap=Math.min(window,6-used,Math.floor(fed/(2*H)),Math.floor((90-fatigue)/cost),
  Math.floor(cash/rate),injury);
 const quote=livingView(initial,who).board[job];
 assert.deepEqual([quote.hours,quote.amount,quote.injured],[cap,cap*rate,cap===injury]);
 function apply(before,hours){
  const after=structuredClone(before),posts=[];
  const result=actOnLiving(after,who,{kind:'living',op:'work',job,hours},posts);
  after.meta.tick+=result.seconds;
  validateLivelihood(after,who);checkLivingLedger(before,after,who,posts);
  return after;
 }
 for(const hours of [1,2,6]){
  totals.tested++;
  if(!cap){
   assert.throws(()=>apply(initial,hours),err=>err.message===quote.reason);totals.blocked++;continue;
  }
  const k=Math.min(cap,hours),after=apply(initial,hours);
  assert.equal(after.meta.tick-tick,k*H);
  assert.equal(after.balances[key(who,'coin')].amount,84-cash+k*rate);
  assert.equal(after.components[bk].value.injurySeconds,k===injury?7200:0);
  if(k===injury)totals.injured++;
  if(k===hours)totals.complete++;else totals.partial++;
  if(k>1){
   let split=initial;for(let i=0;i<k;i++)split=apply(split,1);
   assert.deepEqual(split,after);totals.split++;
  }
 }
}
console.log(JSON.stringify(totals));
```
