# 第一阶段独立验收整改与复测 · 2026-12-24

> 历史资料的团队阅读副本。未随仓库提供的证据和旧包仅保留名称。[当前复验说明](REVIEW_CURRENT.md)

本次冻结 S1R，保留独立审核所针对的 S1 包和全部历史证据。审核的原结论是修复后复审。用户随后明确要求整改并启动第二阶段，因此先单独修复和复验 S1，再以另一份快照承接 S2。此报告只给出维护者的复验结论，外审与用户验收均未代签。

## 范围和来源

| 材料 | SHA-256 |
|---|---|
| Gu_S1_20261223_50e1b0a6d369.zip | 5b26d23b5c60e30e66ded4a0d6c0db3d4248a54da4c9e11e8f44ebb071d7669d |
| Gu_S1_独立验收报告_20261224.md | f660a9890c62753b0a7499435cfb17467a25718b0d52773871a1846816185b9f |
| Gu_S1_Codex_整改清单_20261224.md | 41ebf3d379a471094d8c181a5cbd8e9cc9570129fdf65149f62edc0f0fc24e2b |
| Gu_S1_独立复验证据_20261224.zip | 50b24c4b11c265133053f3dfa8bdfdca80920d5f38231d436e1692dee00bb21e |

旧包 405 个工作树文件在修改前逐字节相同。独立证据 52 项通过 CRC、51 项摘要核对，两份报告内外相同。从附件 checks 逐份检查并原样保留三份独立用例（旧项目路径 `../tests/fixtures/s1-independent/`），不转发完整附件。审方 Linux Node 24.24.0 的结论在本机 Windows 锁定版 Node 24.18.0 上重新验证。见命令记录。日志将本机路径归一化，完整状态以合成档摘要比较。

## 对应发现

| 编号 | 复现 | 修改与验收结果 |
|---|---|---|
| P0-01 禁止花费 | 原测中合法 trade 仍使玩家 20→18，商贩 10→12，双方花瓣 8→10、100→98，tick 120→180。原对照 | 限制解析（旧项目路径 `../src/game/player-limits.ts`）从引号外取约束，确定的禁止支付按零元石处理，疑似约束无法判断则澄清。保留引号、记计划和条件处理。原四种表述均拒绝并无写入。补查“不能花一分钱”先失败后修正。合法限价仍能成交，重试只结算一次。 |
| P0-02 同义修炼 | 限用 1 份时 train 拒绝，cultivate 却用掉 13 份真元 | 授权（旧项目路径 `../src/game/authorization.ts`）和实际扣费共用预算分类，按类累加负分录，品质与总量都受约束。旧事件保留原动作。两者均拒绝 1 份上限，给 20 份时实际 9800→9787，时间增加 300 秒。原测 5/5及余额证据。 |
| P1-01 同回异线 | 替换为另一条真实分支与摘要曾误建子线。原主线未丢失 | 槽位（旧项目路径 `../src/web/save-slots.ts`）先独立发布 anchor，再发布菜单指针。在同一备份中同时验证槽、世界、分支、回合、时间、创建时间、备份字节摘要、物理状态和展开状态。新槽位缺锚点拒读，列表选择指纹在载入时复核。原反例返回 SAVE_SLOT_MISMATCH，单改、双改、丢失和旧槽位（旧项目路径 `../tests/slots-s1r.test.ts`）通过。 |
| P2-01 普通行动全史扫描 | 原读探针在 100/600 回求值 202/1202 次 | 事件上下文（旧项目路径 `../src/game/store.ts`）按分支及回合逆序取原始行，分支共用 64 条及最多 64 次分支访问预算。再按观察者筛选、取最近 3 条和至多 6 条相关记录。父线受分叉点限制。旧 instr 命中计数为 0仅代表旧 SQL 已移除。实际计数在 100/1000/10000 回各读 64 行、返回 3 条。显式手记查找独立处理，H0001 均回到第 10 回。 |
| P2-02 干净包入口 | 全新目录无 data，原命令失败 | 长测脚本自建系统临时合成目录，无需 data。10000 回通过，原生发布，验证重试、故障回滚、历史与分支重开。复跑器拒绝用诊断回退冒充原生。 |

## 正式界面与回归

- R-01　生产网页使用新上下文、空服务目录和空密钥。在 390 宽首次打开关闭弹窗后从菜单进考据，400 / KNOWLEDGE_UNAVAILABLE，中文提示、零命中、零新世界、无溢出。桌面输入原句，经正式 HTTP、模拟提案、规则和 SQLite，记录九次操作。拒绝时比对 revision、时间、随机状态、完整状态摘要、双方库存和七张表的逐表摘要。禁止付款 · 修炼限额。第一次脚本误以为刚开窍已有 9800 真元，实测为 195，改用界面休息 240 和 20 分钟补足，不改开窍规则。
- R-02　主工程 280/280、NPC 41/41、本机 KX2 14/14。便携 309 通过、0 失败，已含 41 NPC，2 条原文用例过滤，Node 标示另 10 条跳过。单独 KX2 无资料 12 通过、2 跳过。各套件独立报告，不合计。类型和生产构建通过。候选在离线缓存全新安装后复跑，详见候选记录，最终包还须按相同源码摘要复验。
- R-03　有索引双尺寸复核版本、校记和筛选，无页面错误、外部请求和新世界。双世界三线核对正向查询、历史与手记、丢响应重试、提交前取消、迟到列表及 SSE、切线、主题、窄屏和重启。考据不推进游戏。无资料的重跑明确使用 --without-index，此项不能代替正向考据。另有商贩三轮。
- 原生竞争及中断 6 组各 6 例通过。双手记（旧项目路径 `../tests/recall-s1.test.ts`）覆盖 512、513、1000。旧 v2 与 C/1、C/2 继续由主工程和便携入口复核。开发预设长线检查 305–307 和三条分支，补做第 306 回备份恢复后再提交第 307 回 NPC 并重试，原 307 恢复也保留。使用开发预设和 94 次显式压缩周期，不能据此判定普通开局成尊。

## 独立复跑

在隔离解压目录、锁定 Node 24.18.0 和可用的 npm 缓存下用 PowerShell 执行。缺依赖或浏览器时记录未测。浏览器脚本需要可用的 Edge 或 Chromium，输出目录须为新路径。不要运行正式启动器。

```powershell
$env:DEEPSEEK_API_KEY=''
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
```

校验命令为 `python -X utf8 -B scripts/package_cycle.py S1R --verify <原ZIP路径>`。白名单、前包和便携精确期待见 review_s1r.json。只有维护方需要完整工作树和前包来构建。包内清单核验逐项摘要，整包 SHA-256 由包外记录。源码变更对照见包根 WORKTREE_CHANGES.json 的 sincePrevious 和 CYCLE_CHANGES.patch，基线提交未变。

## 仍需关注

- R-04 尚未物理断电、真正写满磁盘或覆盖各文件系统。已验证进程中断、故障注入和本机争用。独立锚点防错配，不承诺抵抗同时重写全部文件。历史槽位只能校验现存资料，首次列表前不存在的原始选择不能事后还原。保留备份原件。
- 普通输入的上下文有界，远期原话请明确检索。显式精确检索最坏仍线性，未重测全书语义。中文预算仍有无法穷举的表达，继续保留真实反例。
- 正文和知识索引只读，未打包原书、数据库、个人存档、凭据或依赖。只用空密钥与合成服务，付费调用 0、费用 0 元，无外发、无推送。未验证真实模型文笔、现实破坏性故障及全阶段平衡。
