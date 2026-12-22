---
title: Recovering Unobserved Ocean States from Atmospheric Observations with Latent
  Strongly Coupled Data Assimilation
authors:
- Yi Li
- Hao Liu
- Shouwen Zhang
- Feng Pan
venue: Atmosphere
doi: 10.3390/atmos17121206
source: OpenAlex
paper_url: https://doi.org/10.3390/atmos17121206
published_date: '2026-12-05'
arXiv: ''
year: 2026
method_tags: &id001
- assimilation-methods
- general-neural-learning
application_tags: &id002
- cross-domain
- general-ocean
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

# Recovering Unobserved Ocean States from Atmospheric Observations with Latent Strongly Coupled Data Assimilation

[论文原文](https://doi.org/10.3390/atmos17121206)

## 一句话总结（TL;DR）

针对海气时间尺度差异及海洋观测稀疏，潜空间强耦合同化利用大气观测历史改善未观测海洋状态估计。

## 摘要解读（MiniMax-M4 自动生成）

- 方法：用神经网络编码器将模型状态和大气观测历史映射到共同潜空间，并在概念海气模型中开展集合分析与观测系统模拟试验。
- 结果：强反馈下WCDA和物理空间SCDA技巧下降；LSCDA对慢、上层海洋状态的异常相关约0.76和0.74，优于LACC的0.69和0.13–0.24。
- 局限：仅以概念海气模型为受控试验平台，摘要未说明真实观测或业务系统验证。
