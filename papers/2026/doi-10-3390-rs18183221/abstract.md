---
title: Nonlinear Latent-Space Data Assimilation for Sea Surface Height Reconstruction
  from Sparse Observations
authors:
- Mengge Zhou
- Xiaoqun Cao
- Yan Chen
- Xiaoyong Li
venue: Remote Sensing
doi: 10.3390/rs18183221
source: OpenAlex
paper_url: https://doi.org/10.3390/rs18183221
published_date: '2026-09-19'
arXiv: ''
year: 2026
method_tags: &id001
- assimilation-methods
- convolutional-encoders
application_tags: &id002
- ssh
- regional-coastal
- cross-domain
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

# Nonlinear Latent-Space Data Assimilation for Sea Surface Height Reconstruction from Sparse Observations

[论文原文](https://doi.org/10.3390/rs18183221)

## 一句话总结（TL;DR）

提出潜空间局地加权集合变换卡尔曼滤波，用于由稀疏观测重建多尺度海表高度，并提高非线性后验估计精度。

## 摘要解读（MiniMax-M4 自动生成）

- 方法：卷积自编码器将SSH场映射为空间潜张量，分块进行非线性集合分析，并通过物理空间观测算子评估解码场似然。
- 结果：在Lorenz-63及吕宋海峡实验中，较局地粒子滤波改善边缘分布与低概率状态恢复；较4DVarNet-SSH的RMSE降低3.4%–12.6%。
- 局限：摘要未说明该方法在其他海区、其他观测类型或更大规模系统上的泛化验证。
