# AI 与海洋数据同化论文库

[**打开可搜索的论文库 →**](https://acwiz.github.io/awesome-ocean-da/) · [最新发现](https://acwiz.github.io/awesome-ocean-da/#radar) · [分类浏览](#分类浏览) · [按年份浏览](#按年份浏览) · [贡献指南](./CONTRIBUTING.md)

![Papers](https://img.shields.io/badge/Papers-116-blue.svg) ![2026](https://img.shields.io/badge/2026-15-green.svg) [![Collect](https://github.com/AcWiz/awesome-ocean-da/actions/workflows/collect.yml/badge.svg)](https://github.com/AcWiz/awesome-ocean-da/actions/workflows/collect.yml)

正式馆藏 **116** 篇，覆盖海洋状态重建、预报、同化与预报一体化及基础方法。点击论文标题读原文，点击笔记查看中文解读。

## 最新发现

arXiv 与 OpenAlex 自动筛选，**278** 篇待审核，含 **22** 篇 AI 摘要解读。以下内容不计入正式馆藏。

- 2026-12-21 · [Weakly Coupled Atmosphere–Ocean Data Assimilation in the KIM (Korean Integrated Model) Coupled Earth System](https://doi.org/10.1175/mwr-d-26-0125.1)
- 2026-12-21 · [PREDICTION OF SIGNIFICANT WAVE HEIGHT IN THE WESTERN PACIFIC OCEAN USING TRANSFORMER MODEL](https://doi.org/10.9753/icce.v39.waves.82)
- 2026-12-21 · [Uncertainty-aware prediction of breaking wave height: A comparative study of neural networks and deep ensembles](https://doi.org/10.1016/j.oceaneng.2026.130331)
- 2026-12-17 · [Four-dimensional North Pacific variability and regional impacts from a high-resolution ocean reanalysis](https://arxiv.org/abs/2612.29575)

[浏览全部候选与 AI 解读 →](https://acwiz.github.io/awesome-ocean-da/#radar)

---

## 最近论文

> 正式馆藏按收录时间排列；缺失时使用首次提交月份。

| 日期 | 论文与笔记 | 研究任务 |
|---|---|---|
| 2026-03 | [CNN-based forecasting of early winter NAO using sea surface temperature](https://arxiv.org/abs/2603.16312) · [笔记](./papers/2026/2603.16312/abstract.md) | 海洋预报与模拟 |
| 2026-03 | [Probabilistic reconstruction of global sea surface temperature using generative diffusion models](https://arxiv.org/abs/2603.16272) · [笔记](./papers/2026/2603.16272/abstract.md) | 数据同化与状态重建 |
| 2026-03 | [A Lagrangian Conditional Gaussian Koopman Network for Data Assimilation and Prediction](https://arxiv.org/abs/2603.14115) · [笔记](./papers/2026/2603.14115/abstract.md) | 同化与预报一体化 |
| 2026-03 | [Ensemble Graph Neural Networks for Probabilistic Sea Surface Temperature Forecasting via Input Perturbations](https://arxiv.org/abs/2603.06153) · [笔记](./papers/2026/2603.06153/abstract.md) | 海洋预报与模拟 |
| 2026-03 | [Two Localization Strategies for Sequential MCMC Data Assimilation with Applications to Nonlinear Non-Gaussian Geophysical Models](https://arxiv.org/abs/2603.05817) · [笔记](./papers/2026/2603.05817/abstract.md) | 数据同化与状态重建 |
| 2026-03 | [CT-KAE: Continuous-Time Koopman Autoencoder for Efficient and Stable Ocean State Forecasting](https://arxiv.org/abs/2603.05560) · [笔记](./papers/2026/2603.05560/abstract.md) | 海洋预报与模拟 |

---

## 分类浏览

任务是互斥主分类；技术路线和应用场景允许一篇论文同时属于多个类别。

### 按研究任务

> 每篇论文只分配一个主任务，四类合计等于论文总数。

| 研究任务 | 论文数 | 范围 |
|----------|-------:|------|
| [**数据同化与状态重建**](./papers/by-task.md#数据同化与状态重建) | 40 | 观测融合、状态估计、插值重建与反问题 |
| [**海洋预报与模拟**](./papers/by-task.md#海洋预报与模拟) | 66 | 未来状态预测、代理模拟、参数化与数字孪生 |
| [**同化与预报一体化**](./papers/by-task.md#同化与预报一体化) | 4 | 同时覆盖状态估计与动力演化预测 |
| [**基础方法与综述**](./papers/by-task.md#基础方法与综述) | 6 | 通用方法、基准、可解释性及领域综述 |

### 按技术路线

| 技术路线 | 论文数 | 技术路线 | 论文数 |
|----------|-------:|----------|-------:|
| [数据同化算法](./papers/by-method.md#数据同化算法) | 41 | [物理约束学习](./papers/by-method.md#物理约束学习) | 21 |
| [神经算子](./papers/by-method.md#神经算子) | 17 | [图神经网络](./papers/by-method.md#图神经网络) | 11 |
| [时序与注意力模型](./papers/by-method.md#时序与注意力模型) | 17 | [Koopman 与降阶模型](./papers/by-method.md#koopman-与降阶模型) | 16 |
| [生成式与概率方法](./papers/by-method.md#生成式与概率方法) | 15 | [卷积与编码器网络](./papers/by-method.md#卷积与编码器网络) | 30 |
| [通用神经网络与基础模型](./papers/by-method.md#通用神经网络与基础模型) | 15 | [其他数值与机器学习方法](./papers/by-method.md#其他数值与机器学习方法) | 1 |

### 按应用场景

| 应用场景 | 论文数 | 应用场景 | 论文数 |
|----------|-------:|----------|-------:|
| [海表温度与上层海洋](./papers/by-application.md#海表温度与上层海洋) | 29 | [海表高度与海平面](./papers/by-application.md#海表高度与海平面) | 20 |
| [海浪与潮汐](./papers/by-application.md#海浪与潮汐) | 12 | [ENSO 与气候变率](./papers/by-application.md#enso-与气候变率) | 17 |
| [环流、流场与涡旋](./papers/by-application.md#环流流场与涡旋) | 38 | [区域海洋与近岸](./papers/by-application.md#区域海洋与近岸) | 19 |
| [全球海洋与气候系统](./papers/by-application.md#全球海洋与气候系统) | 23 | [海冰与深海](./papers/by-application.md#海冰与深海) | 3 |
| [生物地球化学与环境](./papers/by-application.md#生物地球化学与环境) | 5 | [通用海洋建模与观测](./papers/by-application.md#通用海洋建模与观测) | 6 |
| [大气与天气系统](./papers/by-application.md#大气与天气系统) | 9 | [跨领域动力系统与方法验证](./papers/by-application.md#跨领域动力系统与方法验证) | 10 |

---

## 按年份浏览

| 年份 | 论文数 | 年份 | 论文数 |
|------|-------:|------|-------:|
| [2026](./papers/2026/index.md) | 15 | [2025](./papers/2025/index.md) | 35 |
| [2024](./papers/2024/index.md) | 22 | [2023](./papers/2023/index.md) | 14 |
| [2022](./papers/2022/index.md) | 13 | [2021](./papers/2021/index.md) | 7 |
| [2020](./papers/2020/index.md) | 2 | [2019](./papers/2019/index.md) | 2 |
| [2017](./papers/2017/index.md) | 1 | [2015](./papers/2015/index.md) | 1 |
| [2014](./papers/2014/index.md) | 1 | [2013](./papers/2013/index.md) | 1 |
| [2012](./papers/2012/index.md) | 1 | [2011](./papers/2011/index.md) | 1 |

[查看完整年份索引](./papers/README.md)

---

## 参与维护

- [提交新论文](./CONTRIBUTING.md)
- [按任务检查分类](./papers/by-task.md)
- [按方法检查分类](./papers/by-method.md)
- [按应用检查分类](./papers/by-application.md)

*最后更新: 2026-12-22*