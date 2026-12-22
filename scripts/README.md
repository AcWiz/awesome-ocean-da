# Scripts 目录

论文采集、内容生成、静态索引和仓库校验工具。

## 环境

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r scripts/requirements-core.txt
```

项目支持 Python 3.10+，CI 使用 3.12。MiniMax 只需核心依赖；可选 Claude 工具需要安装完整的
`scripts/requirements.txt`。

## 数据契约

每篇论文的唯一内容源是：

```text
papers/<年份>/<完整 arXiv ID>/abstract.md
```

`abstract.md` 必须包含 YAML front matter。`_data/papers.json`、根 README、
年份页、标签页和任务/方法/应用索引都是生成文件。项目不再使用 `summary.md`。

新条目使用 `review_status: pending`，审核通过后改为 `approved`。`task`、
`method_categories` 和 `application_categories` 是受控分类键；自由关键词继续放在
`method_tags` 和 `application_tags`。历史条目缺失这些新字段时由生成器兼容推断。

## 目录与工具

| 路径 | 作用 |
|------|------|
| `utils/` | arXiv、标签和 venue 规范化，以及论文数据模型 |
| `collection/collect_papers.py` | 聚合 arXiv 查询，评分、去重并生成待审核论文候选 |
| `collection/create_paper_from_issue.py` | 从 GitHub Issue Form event 创建论文条目 |
| `collection/review_candidate.py` | 批准或拒绝候选，并记录可审计的人工决策 |
| `collection/fetch_arxiv_metadata.py` | 补全指定论文的 arXiv 元数据 |
| `collection/fetch_venue_from_doi.py` | 通过 DOI/Crossref 补全正式 venue |
| `fetch_arxiv_content.py` | 下载 arXiv HTML 原文材料 |
| `site_generation/` | 生成 JSON、精简主页、年份、标签和任务/方法/应用索引 |
| `site_generation/build.py` | 按固定顺序运行全部静态生成器 |
| `ai_generation/generate_chinese_summary.py` | 使用 Claude 完善 `abstract.md` 正文 |
| `ai_generation/regenerate_abstracts.py` | 使用 MiniMax 完善 `abstract.md` 正文 |
| `repair/fill_section6.py` | 补全单篇论文的实验配置章节 |
| `repair/batch_fill_section6.py` | 批量补全实验配置章节 |
| `one_time/` | 历史数据迁移脚本，不属于日常流程 |
| `run_tests.py` | 仓库结构、元数据和链接校验 |

## 日常采集与发布

每天 UTC 22:17 由 GitHub Actions 运行，手动入口为 Actions → Collect Papers → Run workflow。普通推送只构建发布，不调用模型。

```bash
python -m scripts.collection.radar --days 45 --pages 2 --limit 8 --backfill
python scripts/site_generation/build.py
python scripts/site_generation/build_web.py
```

`_data/radar.json` 是独立待审区，不修改正式笔记。arXiv 分 7 组检索，OpenAlex 分 4 组检索，限定论文类型、排除撤稿。每组每页最多 100 条。`--until YYYY-MM-DD` 可回溯；`--backfill` 每天额外轮查一个 30 天区间，12 天循环。按 arXiv ID、DOI、规范化标题合并来源；不保证穷尽。全部检索失败或全部为空时保留上次结果并报错。部分失败在 Actions 运行摘要中逐组列出。

GitHub 仓库 Secret `MINIMAX_API_KEY` 只提供给采集步骤。使用 MiniMax 中国站 `/v1/models`，按数字版本优先选择 M 系列，标准版优先于同版本加速版；模型拒绝访问时切换，发现失败时尝试上次成功的型号。仓库变量 `MINIMAX_MODEL` 可手动锁定。只发送标题和摘要，结果须通过中文、字段和分类白名单校验。每天最多为 8 篇新旧候选生成解读（不含请求重试），失败或无摘要仍可入列，不覆盖现有解读。`--limit 0` 禁用 API。

`_site/index.html` 为独立静态站，可本地打开。线上由 GitHub Pages 的 GitHub Actions 模式发布，需保留工作流对 contents、pages、id-token 的分步权限。若定时任务因仓库不活跃停用，从 Actions 重新启用并手动运行一次。替换密钥时同步更新 Athena 备份实例的私有密钥文件。详见 [维护说明](../OPERATIONS.md)。

## 独立 arXiv 候选工具（可选）

```bash
python scripts/collection/collect_papers.py \
  --max-results 5 \
  --max-per-query 25 \
  --lookback-days 120 \
  --report workspace/collection-report.json \
  --dry-run

python scripts/collection/collect_papers.py --max-results 5
```

采集器会完整执行所选检索主题，再按相关性和更新时间统一排序，因此不会被
第一条查询长期占满名额。`--max-results` 控制最终候选数，`--max-per-query`
控制每个主题的拉取量，`--lookback-days 0` 可用于不限时间的历史补采，
`--min-score` 可调整相关性阈值；`--query-offset` 与 `--query-limit` 可组合为
分批检索，例如 `--query-offset 5 --query-limit 5` 只运行第 6-10 个主题。

去重直接扫描现有 `abstract.md`，同时会合并同一 arXiv 论文的不同版本和多条
查询命中。自动生成的条目标记为 `review_status: pending` 和
`discovery_source: automated_arxiv`，保留完整英文摘要、评分信号、arXiv 分类和
命中查询。JSON 报告包含每条查询的拉取、排除、去重、人工拒绝和失败统计。

候选进入主分支前必须人工审核。命令默认只预览，必须显式使用 `--apply`：

```bash
python scripts/collection/review_candidate.py approve 2608.00123 \
  --reviewer your-name \
  --summary "人工确认的一句话总结" \
  --apply

python scripts/collection/review_candidate.py reject 2608.00123 \
  --reviewer your-name \
  --reason "超出项目范围" \
  --apply
```

拒绝操作会删除候选目录，并写入 `_data/review_decisions.json`；采集器以后会跳过
该 arXiv ID。批准操作会写入审核人和日期，并把状态改为 `approved`。

全部查询失败时命令返回非零状态；查询成功但没有新论文是正常结果。部分查询
失败不会丢弃其他查询的有效候选，失败详情会写入报告。

## 生成索引

修改论文条目后运行统一生成入口：

```bash
python scripts/site_generation/build.py
```

生成过程在内容未变化时保留 `last_updated`，因此重复执行应当无差异。
主页展示最近入库或发表的论文，并明确标注日期依据；完整论文列表分别由 `papers/by-task.md`、
`papers/by-method.md`、`papers/by-application.md` 和年份页承载。任务分类互斥，
方法与应用分类允许重叠，三者共用 `site_generation/taxonomy.py` 的规则。

## AI 内容生成

两个生成脚本都默认不写文件，正式覆盖必须显式使用 `--apply`。脚本保留
原有 YAML front matter，只让模型生成正文。

```bash
export ANTHROPIC_API_KEY=...
python scripts/ai_generation/generate_chinese_summary.py --dry-run
python scripts/ai_generation/generate_chinese_summary.py --apply --limit 5

export MINIMAX_API_KEY=...
python scripts/ai_generation/regenerate_abstracts.py --dry-run
python scripts/ai_generation/regenerate_abstracts.py --apply --limit 5
```

## 校验

```bash
python -m compileall -q scripts
python -m unittest discover -s scripts/tests -v
python scripts/run_tests.py --offline
python scripts/run_tests.py
python scripts/run_tests.py -t T2
```

`--offline` 只跳过需要访问 arXiv 的 T3，其余结构和内容检查均会执行。

## GitHub Actions

- `validate.yml`：PR 和主分支的编译、离线测试及生成文件幂等检查。
- `collect.yml`：双源采集、校验、更新待审区和 README、发布 Pages。
- `paper_submission.yml`：处理带 `new paper` 标签的 Issue。创建 Draft PR 需要仓库允许 Actions 创建 PR。

主分支 `papers/` 下不能有待审文章。候选队列独立存放，未审核稿件不阻断后续采集。
