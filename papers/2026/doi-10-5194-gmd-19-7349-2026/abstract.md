---
title: A continuous implicit neural representation framework with gradient regularization
  for sea surface height reconstruction from satellite altimetry
authors:
- Dongshuang Li
- L. Pan
- Zhaoyuan Yu
- Linwang Yuan
venue: Geoscientific model development
doi: 10.5194/gmd-19-7349-2026
source: OpenAlex
paper_url: https://doi.org/10.5194/gmd-19-7349-2026
published_date: '2026-08-07'
arXiv: ''
year: 2026
method_tags: &id001
- general-neural-learning
- other-methods
application_tags: &id002
- ssh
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

# A continuous implicit neural representation framework with gradient regularization for sea surface height reconstruction from satellite altimetry

[论文原文](https://doi.org/10.5194/gmd-19-7349-2026)

## 一句话总结（TL;DR）

针对卫星测高SSH采样稀疏、不规则且存在缺口的问题，提出连续隐式神经表示与梯度正则框架，可重建主要SSH变化和中尺度形态。

## 摘要解读（MiniMax-M4 自动生成）

- 方法：采用SIREN坐标网络学习SSH的连续时空表示，并以总变分空间梯度正则约束；使用多卫星任务测高观测和高分辨率数值模拟评估。
- 结果：相较现有插值和数据同化方法，整体精度相当，有效特征分辨率提高，并减少部分局部重建伪影。
- 局限：摘要未说明明确局限或额外验证信息。
