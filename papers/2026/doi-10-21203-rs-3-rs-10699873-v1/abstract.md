---
title: Variational multivariate data assimilation improves sea-ice analysis and forecasting
authors:
- Vasily Ivanov
- Liubov Antiufrieva
- Vladimir Vanovskiy
- Evgeny Vladimirovich Burnaev
venue: Research Square
doi: 10.21203/rs.3.rs-10699873/v1
source: OpenAlex
paper_url: https://doi.org/10.21203/rs.3.rs-10699873/v1
published_date: '2026-09-03'
arXiv: ''
year: 2026
method_tags: &id001
- assimilation-methods
- generative-probabilistic
application_tags: &id002
- cryosphere-deep-ocean
- regional-coastal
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
- OpenAlex/coastal
---

# Variational multivariate data assimilation improves sea-ice analysis and forecasting

[论文原文](https://doi.org/10.21203/rs.3.rs-10699873/v1)

## 一句话总结（TL;DR）

提出VAE-MDA联合同化海冰相关多变量，仅用稀疏轨道观测降低海冰浓度误差，并改善72小时预报技巧。

## 摘要解读（MiniMax-M4 自动生成）

- 方法：共享VAE联合处理多物理场，同化沿SRAL轨道采样的AMSR2海冰浓度；背景为NEMO/SI3，并作有物理边界的上层海洋重启调整。
- 结果：同化稀疏轨道观测后，海冰浓度相对密集AMSR2和稀疏SRAL条件AMSR2验证目标的误差均降低；加入上层海洋调整显著提升72小时预报技巧。
- 局限：摘要未说明误差幅度、与3D-VAR的定量比较、区域外验证及更长时效预报。
