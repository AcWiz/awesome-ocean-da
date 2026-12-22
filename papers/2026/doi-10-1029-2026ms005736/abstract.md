---
title: Reducing Model Biases With Machine Learning Corrections Derived From Ocean
  Data Assimilation Increments
authors:
- Danni Du
- Feiyu Lu
- Alistair J. Adcroft
venue: Journal of Advances in Modeling Earth Systems
doi: 10.1029/2026ms005736
source: OpenAlex
paper_url: https://doi.org/10.1029/2026ms005736
published_date: '2026-05-01'
arXiv: ''
year: 2026
method_tags: &id001
- assimilation-methods
- general-neural-learning
application_tags: &id002
- sst
- general-ocean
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
---

# Reducing Model Biases With Machine Learning Corrections Derived From Ocean Data Assimilation Increments

[论文原文](https://doi.org/10.1029/2026ms005736)

## 一句话总结（TL;DR）

利用SPEAR同化增量训练机器学习修正，改进混合层模拟，但需结合残余OTA避免次表层漂移。

## 摘要解读（MiniMax-M4 自动生成）

- 方法：以SPEAR同化输出训练模型，预测3倍混合层深度内状态依赖的温度修正，并在MOM6中用于同化和10年自由积分。
- 结果：相较OTA，该方案更有效减小上层海洋分析增量并改善混合层深度；结合残余OTA后长期SST气候态优于OTA。
- 局限：修正仅针对混合层偏差；次表层漂移会恶化SST气候态，需残余OTA缓解。
