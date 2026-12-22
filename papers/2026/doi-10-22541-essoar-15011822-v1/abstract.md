---
title: Reconstructing the Global Ocean from the Historical Observing Record with Generative
  Data Assimilation
authors:
- Andrei Medvedev
- Vincent T. Cooper
- Georgy E. Manucharyan
venue: ESS Open Archive
doi: 10.22541/essoar.15011822/v1
source: OpenAlex
paper_url: https://doi.org/10.22541/essoar.15011822/v1
published_date: '2026-11-06'
arXiv: ''
year: 2026
method_tags: &id001
- generative-probabilistic
- assimilation-methods
application_tags: &id002
- global-climate
- sst
- cryosphere-deep-ocean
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
- OpenAlex/assimilation
---

# Reconstructing the Global Ocean from the Historical Observing Record with Generative Data Assimilation

[论文原文](https://doi.org/10.22541/essoar.15011822/v1)

## 一句话总结（TL;DR）

研究用扩散模型同化历史观测，重建1950—2020年全球海洋，发现上层及部分内部大尺度状态可被约束。

## 摘要解读（MiniMax-M4 自动生成）

- 方法：以MIROC6模拟训练基于得分的扩散模型，条件化海表温度、海平面气压及温盐剖面；不运行GCM，开展完美模式、跨模式和真实重建。
- 结果：模式试验恢复大尺度上层海洋及若干内部模态；未同化海面高度与高度计中位相关0.41，1990年后热含量与观测产品一致。
- 局限：三组集合均欠离散；观测变稀时趋近先验，跨模式出现热含量、海冰趋势偏差，并漏掉南极海冰下降。
