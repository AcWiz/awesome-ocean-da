---
title: A Variationally Constrained Attention Model for Sea Surface Height Reconstruction
  With Multisource Observations
authors:
- Xuerong Cui
- Yuanhao Fang
- Juan Li
- Yu Zhang
- Lei Li
- Bin Jiang
venue: IEEE Sensors Letters
doi: 10.1109/lsens.2026.3721340
source: OpenAlex
paper_url: https://doi.org/10.1109/lsens.2026.3721340
published_date: '2026-08-06'
arXiv: ''
year: 2026
method_tags: &id001
- assimilation-methods
- physics-informed
- sequence-models
application_tags: &id002
- ssh
- regional-coastal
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

# A Variationally Constrained Attention Model for Sea Surface Height Reconstruction With Multisource Observations

[论文原文](https://doi.org/10.1109/lsens.2026.3721340)

## 一句话总结（TL;DR）

针对稀疏卫星观测下高分辨率SSH重建难题，提出物理约束4DVar Attention并联合多源观测，提升重建精度与时空连续性。

## 摘要解读（MiniMax-M4 自动生成）

- 方法：基于4DVar，以神经网络近似梯度更新，联合卫星高度计和PIES观测，并用双尺度U-Net与Vision Transformer建模时空依赖。
- 结果：墨西哥湾实验显示，该模型在重建精度和时空连续性上优于多种代表方法，加入PIES显著提高重建SSH场分辨率。
- 局限：摘要仅报告墨西哥湾实验，未验证在更广海域的适用性。
