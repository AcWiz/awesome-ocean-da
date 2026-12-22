# 采集与发布维护

- 公共站点由 `Collect Papers` 构建。每天北京时间 06:17（UTC 前一天 22:17）计划执行，实际启动时间可能延迟。推送到 `master` 只构建和发布。定时运行仅更新 `_data/radar.json`、`_data/collection.json` 与主页，不会自动审批、改写论文笔记或强推。仓库 Pages 的发布源应设为 GitHub Actions。
- 从 Actions → Collect Papers → Run workflow 可手动补跑；`limit=0` 只采集。步骤摘要列出各查询扫描数、增量和错误。更多参数见 [脚本说明](scripts/README.md)。如定时任务被 GitHub 自动停用，先点 Enable workflow，再手动补跑。
- 主密钥是仓库 Actions Secret `MINIMAX_API_KEY`，请勿写入仓库、变量或日志。轮换时同步替换备份机项目目录外的 `minimax.key`，文件权限 600，父目录权限 700。默认动态选型；删除仓库变量 `MINIMAX_MODEL` 可取消手动锁定。
- Athena 上的副本为私有独立导出，不在开发目录中运行，不持有 GitHub 写入凭证。每天北京时间 08:40 下载 Pages 的 `mirror.json`，检查最近 16 小时是否有成功发布的定时或手动采集。有则镜像同一批数据并离线构建；否则独立采集及分析，保存 `fallback-YYYYMMDD.json`。应急结果只留在服务器，不会自行覆盖公共站点。恢复后先手动补跑，再比对快照是否仍有漏项。
- 在备份部署根目录查看 `last-success.json`、`standby.log` 和 `index.html`。更新程序时，导出经过验证的版本到独立 `service/`，保留密钥、虚拟环境和应急快照；不从远端自动下载执行代码。手动验收：`cd service && ../venv/bin/python -m scripts.collection.standby`。定时入口使用 `flock` 防重入。
- 人工审核见 [贡献指南](CONTRIBUTING.md)。`papers/` 为馆藏唯一正文来源，候选不会计入正式馆藏。模型仅阅读题名和摘要，缺少摘要或模型服务异常时仍保留元数据，后续轮询可重试。
