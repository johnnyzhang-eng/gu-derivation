# S23R · 团队复验入口

从[现行工作单](../ROADMAP.md)、[整改报告](S23R_REPORT.md)、[修炼现状](S23R_CULTIVATION.md)读起。S2 与 S3 原版外审均有条件通过。整改后仍需外部复审和用户验收。近期五项用例的原始脚本保留，三人副本无需封存的旧项目和个人数据即可走下列路径。

```powershell
$env:DEEPSEEK_API_KEY = ''
npm.cmd run typecheck
node --test "tests/*s23r.test.mjs"
npm.cmd run test:review
node scripts/try_s2b.mjs --check
node scripts/try_s3.mjs --check
node --test src/knowledge/candidate-packs/kx2/review.test.mjs
```

浏览器自检依赖可用的本机 Edge 或 Chromium，存档检查依赖支持硬链接的文件系统。用独立合成档测试。候选测试不设置 `KX_PROJECT` 时会跳过依赖本地发布资料的部分。便携回归含 NPC、合成检索和迁移样本，未覆盖所有真实原书路径。

- 真实原件一致性另用 `node scripts/check_shared_sources.mjs`。只适用于有底本的三人私有副本。外部审核本不附原书、完整章节元数据和索引，无法靠它鉴定原著或重现所有源证据。
- `npm.cmd test` 中部分检索与授知用例要求配套的本地发布资料。完整封存评估另有固定输入、旧基线和评审要求。未在新副本验证的专项包括 G1、精校版激活、旧包重建及付费模型。不要将这些脚本作为首次安装步骤。
- 旧报告中指向独立审核资料、截图和长期计时的链接，在本副本中按可用情况保留名称。历史日志、私人路径及 ZIP 不随库分发。报告中提到旧版“尚未外审”等结论，以最新交接和日期为准。
- 交付前按[交付要求](DELIVERY_POLICY.md)重新生成对外审核版。不要直接把这个仓库的全文打包发给外部服务。
