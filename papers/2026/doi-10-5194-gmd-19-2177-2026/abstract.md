---
title: 'HIDRA-D: deep-learning model for dense sea level forecasting using sparse
  altimetry and tide gauge data'
authors:
- Marko Rus
- Matjaž Ličer
- Matej Kristan
venue: Geoscientific model development
doi: 10.5194/gmd-19-2177-2026
source: OpenAlex
paper_url: https://doi.org/10.5194/gmd-19-2177-2026
published_date: '2026-03-17'
arXiv: ''
year: 2026
method_tags: &id001
- general-neural-learning
- other-methods
application_tags: &id002
- ssh
- regional-coastal
method_categories: *id001
application_categories: *id002
task: forecast
reviewed_at: '2026-12-22'
reviewed_by: AcWiz
date_collected: '2026-12-22'
read_status: skim
discovery_source: manual
review_status: approved
collection_queries:
- OpenAlex/surface
---

# HIDRA-D: deep-learning model for dense sea level forecasting using sparse altimetry and tide gauge data

[论文原文](https://doi.org/10.5194/gmd-19-2177-2026)

## 一句话总结（TL;DR）

HIDRA-D利用稀疏卫星测高和潮位站资料预测盆尺度网格海平面，3天预报优于NEMO。

## 摘要解读（MiniMax-M4 自动生成）

- 方法：以卫星测高和潮位站为输入，整合HIDRA3与Dense解码器，在傅里叶域生成低频分量并反变换为3天逐时场。
- 结果：在亚得里亚海与卫星ADT比较，HIDRA-D较NEMO将3天预报平均绝对误差降低28.0%，且对潮位站覆盖有限较稳健。
- 局限：在复杂海底地形的狭窄海湾及卫星ADT稀疏区表现受限；摘要未说明跨区域验证。
