---
title: 'LFS-SEnDA: a global ocean forecast system with an efficient Sliding-Ensemble-based
  Data Assimilation scheme'
authors:
- Yanzhi Zhou
- Zipeng Yu
- Tao Zhang
- Jiangfeng Yu
- Maoxue Yu
- Kai Xu
- Weipeng Zheng
- Hailong Liu
- Pengfei Lin
venue: DOI
doi: 10.5194/egusphere-2026-4602
source: OpenAlex
paper_url: https://doi.org/10.5194/egusphere-2026-4602
published_date: '2026-10-30'
arXiv: ''
year: 2026
method_tags: &id001
- assimilation-methods
application_tags: &id002
- global-climate
- sst
- ssh
method_categories: *id001
application_categories: *id002
task: assimilation-forecast
reviewed_at: '2026-12-22'
reviewed_by: AcWiz
date_collected: '2026-12-22'
read_status: skim
discovery_source: manual
review_status: approved
collection_queries:
- OpenAlex/assimilation
- OpenAlex/forecast
---

# LFS-SEnDA: a global ocean forecast system with an efficient Sliding-Ensemble-based Data Assimilation scheme

[论文原文](https://doi.org/10.5194/egusphere-2026-4602)

## 一句话总结（TL;DR）

研究构建LFS-SEnDA全球海洋预报系统，以滑动集合同化提升状态估计、预报质量与计算效率。

## 摘要解读（MiniMax-M4 自动生成）

- 方法：在LICOM中以时变滑动集合表示背景误差协方差，结合并行分析流程和加速求解器；评估SST、海平面异常及上层温盐。
- 结果：相较集合最优插值，SEnDA分析更优且涡旋区改善明显，分析约加速30倍；IV-TT综合评分最高，1天SST和SLA全球RMSE约0.38°C、0.06 m。
- 局限：摘要未说明研究局限及更长预报时效的验证信息。
