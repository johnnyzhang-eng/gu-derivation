# 项目交付偏好

2026-12-07 用户明确要求：本项目以后每轮完成交付时，附一个可发给GPT审核的ZIP压缩包，并给出下载链接。本轮先补交Phase 1/G1审核包。

审核包包含实际代码、设计/交付报告、机器结果及审核入口；排除密钥、用户存档、node_modules、Git内部目录、原著正文和含全文的派生数据库。黄金题/规则卡的直接原文段落以去引文副本提供，保留答案、证据位置和原hash；明确脱敏副本不能代替原文真实性核验，也不能直接使用原工件hash验证脱敏副本。

打包脚本：scripts/package_review.ps1。每轮更新审核说明，写清实际结果、失败/争议、未验证项；不把压缩包当完整游戏安装包。

Phase 3B 起使用完整源码快照，发布时执行 python scripts/package_3b.py --date YYYY-MM-DD，独立校验执行 python scripts/package_3b.py --verify <ZIP路径>。GIT_COMMIT.txt 与逐文件 SHA-256 随包；以实际解压复跑边界、原始运行证据和可直接打开的 ZIP 路径交付。
