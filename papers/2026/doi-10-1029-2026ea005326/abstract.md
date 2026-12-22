---
title: Spatiotemporal Mapping of Sea Surface Height and Temperature Fields From Satellite
  Observations Using Score‐Based Data Assimilation
authors:
- Tatsu Monkman
- Dhruv Balwada
- C. Spencer Jones
- Scott A. Martin
- K. Shafer Smith
venue: Earth and Space Science
doi: 10.1029/2026ea005326
source: OpenAlex
paper_url: https://doi.org/10.1029/2026ea005326
published_date: '2026-11-01'
arXiv: ''
year: 2026
method_tags: &id001
- generative-probabilistic
- assimilation-methods
application_tags: &id002
- ssh
- sst
method_categories: *id001
application_categories: *id002
task: assimilation
reviewed_at: '2026-12-22'
reviewed_by: AcWiz
date_collected: '2026-12-22'
read_status: skim
discovery_source: manual
review_status: approved
collection_queries:
- OpenAlex/surface
---

# Spatiotemporal Mapping of Sea Surface Height and Temperature Fields From Satellite Observations Using Score‐Based Data Assimilation

[论文原文](https://doi.org/10.1029/2026ea005326)

## 一句话总结（TL;DR）

针对卫星观测的时空缺口，扩散模型结合评分数据同化可生成合理的次中尺度SSHA与SST时间序列。

## 摘要解读（MiniMax-M4 自动生成）

- 方法：以MITgcm llc4320模拟场为先验训练无条件扩散模型，通过SDA后验采样并扩展长时序，生成稀疏观测约束的SSHA与SST演化。
- 结果：在理想化多种动力状态和观测条件下测试，并用于SWOT SSHA与ACSPO SST实际数据作概念验证；摘要未说明具体比较或定量结果。
- 局限：实际数据仅用于概念验证，摘要未说明定量精度、基线比较或长时序验证。
