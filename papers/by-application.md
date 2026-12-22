# 按应用场景分类索引

> 应用分类允许重叠；一篇论文可覆盖多个海洋变量或区域。

[返回主页](../README.md) · [按任务](./by-task.md) · [按方法](./by-method.md)

## 分类概览

| 应用场景 | 论文数 | 范围 |
|----------|-------:|------|
| [海表温度与上层海洋](#海表温度与上层海洋) | 40 | SST、海洋热浪与上层海洋热状态 |
| [海表高度与海平面](#海表高度与海平面) | 28 | SSH、卫星高度计、海平面及 SWOT 应用 |
| [海浪与潮汐](#海浪与潮汐) | 12 | 海浪重建和预报、波高、潮汐与近岸工程 |
| [ENSO 与气候变率](#enso-与气候变率) | 17 | ENSO、PDO、NAO 及海气耦合气候预测 |
| [环流、流场与涡旋](#环流流场与涡旋) | 41 | 海洋环流、流速、锋面、涡旋及多尺度动力过程 |
| [区域海洋与近岸](#区域海洋与近岸) | 29 | 区域海洋、沿岸、边缘海及特定海盆应用 |
| [全球海洋与气候系统](#全球海洋与气候系统) | 26 | 全球海洋模式、耦合气候与地球系统模拟 |
| [海冰与深海](#海冰与深海) | 5 | 海冰、深海、次表层与深渊过程 |
| [生物地球化学与环境](#生物地球化学与环境) | 5 | 碳循环、海洋生态、缺氧及污染物输运 |
| [通用海洋建模与观测](#通用海洋建模与观测) | 10 | 未限定变量的海洋建模、观测、同化与预报任务 |
| [大气与天气系统](#大气与天气系统) | 10 | 数值天气预报、大气科学及可迁移的地球系统任务 |
| [跨领域动力系统与方法验证](#跨领域动力系统与方法验证) | 13 | 通用动力系统、反问题、控制及跨领域基准 |

---

## 海表温度与上层海洋

> SST、海洋热浪与上层海洋热状态，共 40 篇。

| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |
|------|------|-------|--------|----------|------|
| 2026 | [High-resolution probabilistic estimation of three-dimensional regional ocean dynamics from sparse surface observations](https://arxiv.org/abs/2604.02850) | arXiv | 数据同化与状态重建 | 生成式与概率方法 | [笔记](./2026/2604.02850/abstract.md) |
| 2026 | [Four-dimensional variational ocean reanalysis for the seas around Japan over 60 years (FORA-JPN60):Part I - system configuration and basic performance](https://doi.org/10.1007/s10872-026-00795-x) | Journal of Oceanography | 数据同化与状态重建 | 数据同化算法 | [笔记](./2026/doi-10-1007-s10872-026-00795-x/abstract.md) |
| 2026 | [Impact of the Individual Satellite Sea Surface Temperature Observations in the Global Ocean Reanalysis GODAPS2-RA: an Observing System Experiment Approach](https://doi.org/10.1007/s13143-026-00465-4) | Asia-Pacific Journal of Atmospheric Sciences | 数据同化与状态重建 | 数据同化算法 | [笔记](./2026/doi-10-1007-s13143-026-00465-4/abstract.md) |
| 2026 | [Data Driven Reconstruction of Upper Ocean Profiles for Improved State Estimation in the Philippine Sea](https://doi.org/10.1029/2025ms005679) | Journal of Advances in Modeling Earth Systems | 同化与预报一体化 | 数据同化算法 / 时序与注意力模型 | [笔记](./2026/doi-10-1029-2025ms005679/abstract.md) |
| 2026 | [Spatiotemporal Mapping of Sea Surface Height and Temperature Fields From Satellite Observations Using Score‐Based Data Assimilation](https://doi.org/10.1029/2026ea005326) | Earth and Space Science | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2026/doi-10-1029-2026ea005326/abstract.md) |
| 2026 | [Specialized SWOT SSH Data Assimilation Improves the Representation of Multiscale Variability in the Ocean Model](https://doi.org/10.1029/2026gl124606) | Geophysical Research Letters | 数据同化与状态重建 | 数据同化算法 | [笔记](./2026/doi-10-1029-2026gl124606/abstract.md) |
| 2026 | [Reducing Model Biases With Machine Learning Corrections Derived From Ocean Data Assimilation Increments](https://doi.org/10.1029/2026ms005736) | Journal of Advances in Modeling Earth Systems | 同化与预报一体化 | 数据同化算法 / 通用神经网络与基础模型 | [笔记](./2026/doi-10-1029-2026ms005736/abstract.md) |
| 2026 | [Reconstructing the Global Ocean from the Historical Observing Record with Generative Data Assimilation](https://doi.org/10.22541/essoar.15011822/v1) | ESS Open Archive | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2026/doi-10-22541-essoar-15011822-v1/abstract.md) |
| 2026 | [Three-Dimensional Thermohaline Field Forecast Using a Numerical Model Assimilating AI-Reconstructed Parameters in the Western Indian Ocean](https://doi.org/10.3390/jmse14131214) | Journal of Marine Science and Engineering | 同化与预报一体化 | 数据同化算法 / 通用神经网络与基础模型 | [笔记](./2026/doi-10-3390-jmse14131214/abstract.md) |
| 2026 | [LFS-SEnDA: a global ocean forecast system with an efficient Sliding-Ensemble-based Data Assimilation scheme](https://doi.org/10.5194/egusphere-2026-4602) | DOI | 同化与预报一体化 | 数据同化算法 | [笔记](./2026/doi-10-5194-egusphere-2026-4602/abstract.md) |
| 2026 | [LETKF-based Ocean Research Analysis version 2.0 for a quasi-global domain (LORA-QG): validation and intercomparison with eddy-permitting global ocean reanalysis datasets](https://doi.org/10.5194/os-22-2915-2026) | Ocean science | 数据同化与状态重建 | 数据同化算法 | [笔记](./2026/doi-10-5194-os-22-2915-2026/abstract.md) |
| 2026 | [CNN-based forecasting of early winter NAO using sea surface temperature](https://arxiv.org/abs/2603.16312) | arXiv | 海洋预报与模拟 | 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2026/2603.16312/abstract.md) |
| 2026 | [Probabilistic reconstruction of global sea surface temperature using generative diffusion models](https://arxiv.org/abs/2603.16272) | arXiv | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2026/2603.16272/abstract.md) |
| 2026 | [Ensemble Graph Neural Networks for Probabilistic Sea Surface Temperature Forecasting via Input Perturbations](https://arxiv.org/abs/2603.06153) | NeurIPS | 海洋预报与模拟 | 图神经网络 / 生成式与概率方法 | [笔记](./2026/2603.06153/abstract.md) |
| 2026 | [Large-Ensemble Simulations Reveal Links Between Atmospheric Blocking Frequency and Sea Surface Temperature Variability](https://arxiv.org/abs/2602.05083) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2026/2602.05083/abstract.md) |
| 2026 | [Extending SST Anomaly Forecasts Through Simultaneous Decomposition of Seasonal and PDO Modes](https://arxiv.org/abs/2601.01864) | arXiv | 海洋预报与模拟 | Koopman 与降阶模型 | [笔记](./2026/2601.01864/abstract.md) |
| 2026 | [Spatio-temporal modeling and forecasting with Fourier neural operators](https://arxiv.org/abs/2601.01813) | arXiv | 海洋预报与模拟 | 神经算子 / 生成式与概率方法 | [笔记](./2026/2601.01813/abstract.md) |
| 2025 | [NeuralOGCM: Differentiable Ocean Modeling with Learnable Physics](https://arxiv.org/abs/2512.11525) | NeurIPS | 海洋预报与模拟 | 物理约束学习 | [笔记](./2025/2512.11525/abstract.md) |
| 2025 | [Extratropical Atmospheric Circulation Response to ENSO in Deep Learning Pacific Pacemaker Experiments](https://arxiv.org/abs/2511.20899) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2511.20899/abstract.md) |
| 2025 | [OceanForecastBench: A Benchmark Dataset for Data-Driven Global Ocean Forecasting](https://arxiv.org/abs/2511.18732) | JGR: Machine Learning and Computation | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2511.18732/abstract.md) |
| 2025 | [SSTODE: Ocean-Atmosphere Physics-Informed Neural ODEs for Sea Surface Temperature Prediction](https://arxiv.org/abs/2511.05629) | NeurIPS | 海洋预报与模拟 | 物理约束学习 / 生成式与概率方法 | [笔记](./2025/2511.05629/abstract.md) |
| 2025 | [Leveraging an Atmospheric Foundational Model for Subregional Sea Surface Temperature Forecasting](https://arxiv.org/abs/2510.25563) | NeurIPS | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2510.25563/abstract.md) |
| 2025 | [SeaCast: Accurate Mediterranean Sea Forecasting via Graph-Based Deep Learning](https://arxiv.org/abs/2506.23900) | arXiv | 海洋预报与模拟 | 图神经网络 | [笔记](./2025/2506.23900/abstract.md) |
| 2025 | [CTP: A hybrid CNN-Transformer-PINN model for ocean front](https://arxiv.org/abs/2505.10894) | arXiv | 海洋预报与模拟 | 物理约束学习 / 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2025/2505.10894/abstract.md) |
| 2025 | [LanTu: Dynamics-Enhanced Deep Learning for Eddy-Resolving Ocean Forecasting](https://arxiv.org/abs/2505.10191) | arXiv | 海洋预报与模拟 | 神经算子 / 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2025/2505.10191/abstract.md) |
| 2024 | [LangYa: Revolutionizing Cross-Spatiotemporal Ocean Forecasting](https://arxiv.org/abs/2412.18097) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2024/2412.18097/abstract.md) |
| 2024 | [Deep Learning for Sea Surface Temperature Reconstruction under Cloud Occlusion](https://arxiv.org/abs/2412.03413) | arXiv | 数据同化与状态重建 | 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2024/2412.03413/abstract.md) |
| 2024 | [Regional Ocean Forecasting with Hierarchical Graph Neural Networks](https://arxiv.org/abs/2410.11807) | NeurIPS | 海洋预报与模拟 | 图神经网络 | [笔记](./2024/2410.11807/abstract.md) |
| 2024 | [CAS-C ANGLONG: A SKILLFUL 3D TRANSFORMER MODEL FOR SUB-SEASONAL TO SEASONAL GLOBAL SEA SURFACE TEMPERATURE PREDICTION](https://arxiv.org/abs/2409.05369) | arXiv | 海洋预报与模拟 | 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2024/2409.05369/abstract.md) |
| 2024 | [DUNE: A MACHINE LEARNING DEEPUNET++BASED ENSEMBLE APPROACH TO MONTHLY, SEASONAL AND ANNUAL CLIMATE FORECASTING](https://arxiv.org/abs/2408.06262) | ICML | 海洋预报与模拟 | 卷积与编码器网络 | [笔记](./2024/2408.06262/abstract.md) |
| 2024 | [SST: Multi-Scale Hybrid Mamba-Transformer Experts for Time Series Forecasting](https://arxiv.org/abs/2404.14757) | CIKM | 海洋预报与模拟 | 时序与注意力模型 | [笔记](./2024/2404.14757/abstract.md) |
| 2024 | [STREAMLINING OCEAN DYNAMICS MODELING WITH FOURIER NEURAL OPERATORS: A MULTIOBJECTIVE HYPERPARAMETER AND ARCHITECTURE OPTIMIZATION APPROACH](https://arxiv.org/abs/2404.05768) | arXiv | 海洋预报与模拟 | 神经算子 / 生成式与概率方法 | [笔记](./2024/2404.05768/abstract.md) |
| 2023 | [Graph-Based Deep Learning for Sea Surface Temperature Forecasts](https://arxiv.org/abs/2305.09468) | ICLR Workshop | 海洋预报与模拟 | 图神经网络 | [笔记](./2023/2305.09468/abstract.md) |
| 2023 | [On the Relative Role of East and West Pacific Sea Surface Temperature (SST) Gradients in the Prediction Skill of Central Pacific NINO3.4 SST](https://arxiv.org/abs/2302.11357) | Ocean Dynamics | 海洋预报与模拟 | 卷积与编码器网络 | [笔记](./2023/2302.11357/abstract.md) |
| 2022 | [Eigenvalue Initialisation and Regularisation for Koopman Autoencoders](https://arxiv.org/abs/2212.12086) | arXiv | 海洋预报与模拟 | Koopman 与降阶模型 / 卷积与编码器网络 | [笔记](./2022/2212.12086/abstract.md) |
| 2022 | [Equation-Free Surrogate Modeling of Geophysical Flows at the Intersection of Machine Learning and Data Assimilation](https://arxiv.org/abs/2205.13410) | Journal of Advances in Modeling Earth Systems (JAMES) | 同化与预报一体化 | 数据同化算法 / 时序与注意力模型 / Koopman 与降阶模型 | [笔记](./2022/2205.13410/abstract.md) |
| 2022 | [A Deep Learning Model for Forecasting Global Monthly Mean Sea Surface Temperature Anomalies](https://arxiv.org/abs/2202.09967) | arXiv | 海洋预报与模拟 | 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2022/2202.09967/abstract.md) |
| 2020 | [Analyzing Koopman approaches to physics-informed machine learning for long-term sea-surface temperature forecasting](https://arxiv.org/abs/2010.00399) | arXiv | 海洋预报与模拟 | 物理约束学习 / Koopman 与降阶模型 / 卷积与编码器网络 | [笔记](./2020/2010.00399/abstract.md) |
| 2019 | [Statistical and Machine Learning Ensemble Modelling to Forecast Sea Surface Temperature](https://arxiv.org/abs/1909.08573) | Journal of Marine Systems | 海洋预报与模拟 | 生成式与概率方法 | [笔记](./2019/1909.08573/abstract.md) |
| 2025 | [OceanBench: A Benchmark for Data-Driven Global Ocean Forecasting systems](https://openreview.net/forum?id=wZGe1Kqs8G) | NeurIPS 2025 Track on Datasets and Benchmarks | 基础方法与综述 | 物理约束学习 | [笔记](./2025/oceanbench-a-benchmark-for-data-driven-global-ocea/abstract.md) |

---

## 海表高度与海平面

> SSH、卫星高度计、海平面及 SWOT 应用，共 28 篇。

| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |
|------|------|-------|--------|----------|------|
| 2026 | [Four-dimensional variational ocean reanalysis for the seas around Japan over 60 years (FORA-JPN60):Part I - system configuration and basic performance](https://doi.org/10.1007/s10872-026-00795-x) | Journal of Oceanography | 数据同化与状态重建 | 数据同化算法 | [笔记](./2026/doi-10-1007-s10872-026-00795-x/abstract.md) |
| 2026 | [Spatiotemporal Mapping of Sea Surface Height and Temperature Fields From Satellite Observations Using Score‐Based Data Assimilation](https://doi.org/10.1029/2026ea005326) | Earth and Space Science | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2026/doi-10-1029-2026ea005326/abstract.md) |
| 2026 | [Specialized SWOT SSH Data Assimilation Improves the Representation of Multiscale Variability in the Ocean Model](https://doi.org/10.1029/2026gl124606) | Geophysical Research Letters | 数据同化与状态重建 | 数据同化算法 | [笔记](./2026/doi-10-1029-2026gl124606/abstract.md) |
| 2026 | [A Variationally Constrained Attention Model for Sea Surface Height Reconstruction With Multisource Observations](https://doi.org/10.1109/lsens.2026.3721340) | IEEE Sensors Letters | 数据同化与状态重建 | 数据同化算法 / 物理约束学习 / 时序与注意力模型 | [笔记](./2026/doi-10-1109-lsens-2026-3721340/abstract.md) |
| 2026 | [Nonlinear Latent-Space Data Assimilation for Sea Surface Height Reconstruction from Sparse Observations](https://doi.org/10.3390/rs18183221) | Remote Sensing | 数据同化与状态重建 | 数据同化算法 / 卷积与编码器网络 | [笔记](./2026/doi-10-3390-rs18183221/abstract.md) |
| 2026 | [LFS-SEnDA: a global ocean forecast system with an efficient Sliding-Ensemble-based Data Assimilation scheme](https://doi.org/10.5194/egusphere-2026-4602) | DOI | 同化与预报一体化 | 数据同化算法 | [笔记](./2026/doi-10-5194-egusphere-2026-4602/abstract.md) |
| 2026 | [HIDRA-D: deep-learning model for dense sea level forecasting using sparse altimetry and tide gauge data](https://doi.org/10.5194/gmd-19-2177-2026) | Geoscientific model development | 海洋预报与模拟 | 通用神经网络与基础模型 / 其他数值与机器学习方法 | [笔记](./2026/doi-10-5194-gmd-19-2177-2026/abstract.md) |
| 2026 | [A continuous implicit neural representation framework with gradient regularization for sea surface height reconstruction from satellite altimetry](https://doi.org/10.5194/gmd-19-7349-2026) | Geoscientific model development | 数据同化与状态重建 | 通用神经网络与基础模型 / 其他数值与机器学习方法 | [笔记](./2026/doi-10-5194-gmd-19-7349-2026/abstract.md) |
| 2026 | [Two Localization Strategies for Sequential MCMC Data Assimilation with Applications to Nonlinear Non-Gaussian Geophysical Models](https://arxiv.org/abs/2603.05817) | arXiv | 数据同化与状态重建 | 数据同化算法 | [笔记](./2026/2603.05817/abstract.md) |
| 2026 | [Reduced-Order Surrogates for Forced Flexible Mesh Coastal-Ocean Models](https://arxiv.org/abs/2602.05416) | arXiv | 海洋预报与模拟 | Koopman 与降阶模型 / 卷积与编码器网络 | [笔记](./2026/2602.05416/abstract.md) |
| 2025 | [Neural ocean forecasting from sparse satellite-derived observations: a case-study for SSH dynamics and altimetry data](https://arxiv.org/abs/2512.22152) | arXiv | 海洋预报与模拟 | 数据同化算法 / 卷积与编码器网络 | [笔记](./2025/2512.22152/abstract.md) |
| 2025 | [NeuralOGCM: Differentiable Ocean Modeling with Learnable Physics](https://arxiv.org/abs/2512.11525) | NeurIPS | 海洋预报与模拟 | 物理约束学习 | [笔记](./2025/2512.11525/abstract.md) |
| 2025 | [OceanForecastBench: A Benchmark Dataset for Data-Driven Global Ocean Forecasting](https://arxiv.org/abs/2511.18732) | JGR: Machine Learning and Computation | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2511.18732/abstract.md) |
| 2025 | [Advancing Ocean State Estimation with efficient and scalable AI](https://arxiv.org/abs/2511.06041) | arXiv | 数据同化与状态重建 | 数据同化算法 / 卷积与编码器网络 | [笔记](./2025/2511.06041/abstract.md) |
| 2025 | [Digestible Pieces: comparing three options for partitioning the Northeast Pacific Coast for S2S sea surface height prediction](https://arxiv.org/abs/2510.18133) | arXiv | 海洋预报与模拟 | 卷积与编码器网络 | [笔记](./2025/2510.18133/abstract.md) |
| 2025 | [Principled Operator Learning in Ocean Dynamics: The Role of Temporal Structure](https://arxiv.org/abs/2510.09792) | NeurIPS | 海洋预报与模拟 | 物理约束学习 / 神经算子 | [笔记](./2025/2510.09792/abstract.md) |
| 2025 | [GTS_Forecaster: a novel deep learning based geodetic time series forecasting toolbox with python](https://arxiv.org/abs/2509.10560) | arXiv | 海洋预报与模拟 | 图神经网络 / 时序与注意力模型 | [笔记](./2025/2509.10560/abstract.md) |
| 2025 | [Generative Lagrangian Data Assimilation for Ocean Dynamics under Extreme Sparsity](https://arxiv.org/abs/2507.06479) | arXiv | 数据同化与状态重建 | 数据同化算法 / 神经算子 / 生成式与概率方法 / +1 | [笔记](./2025/2507.06479/abstract.md) |
| 2025 | [SeaCast: Accurate Mediterranean Sea Forecasting via Graph-Based Deep Learning](https://arxiv.org/abs/2506.23900) | arXiv | 海洋预报与模拟 | 图神经网络 | [笔记](./2025/2506.23900/abstract.md) |
| 2025 | [LanTu: Dynamics-Enhanced Deep Learning for Eddy-Resolving Ocean Forecasting](https://arxiv.org/abs/2505.10191) | arXiv | 海洋预报与模拟 | 神经算子 / 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2025/2505.10191/abstract.md) |
| 2025 | [Deep learning in the abyss: a stratified Physics Informed Neural Network for data assimilation](https://arxiv.org/abs/2503.19160) | JGR (Journal of Geophysical Research) | 数据同化与状态重建 | 数据同化算法 / 物理约束学习 / 卷积与编码器网络 | [笔记](./2025/2503.19160/abstract.md) |
| 2025 | [ORCAst: Operational High-Resolution Current Forecasts](https://arxiv.org/abs/2501.12054) | arXiv | 海洋预报与模拟 | 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2025/2501.12054/abstract.md) |
| 2023 | [Multi-decadal Sea Level Prediction using Neural Networks and Spectral Clustering on Climate Model Large Ensembles and Satellite Altimeter Data](https://arxiv.org/abs/2310.04540) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2023/2310.04540/abstract.md) |
| 2023 | [OceanNet: A Principled Neural Operator-Based Digital Twin for Regional Oceans](https://arxiv.org/abs/2310.00813) | arXiv | 海洋预报与模拟 | 神经算子 | [笔记](./2023/2310.00813/abstract.md) |
| 2022 | [4DVarNet-SSH: End-to-End Learning of Variational Interpolation Schemes for Nadir and Wide-Swath Satellite Altimetry](https://arxiv.org/abs/2211.05904) | arXiv | 数据同化与状态重建 | 数据同化算法 | [笔记](./2022/2211.05904/abstract.md) |
| 2022 | [Modeling Oceanic Variables with Dynamic Graph Neural Networks](https://arxiv.org/abs/2206.12746) | arXiv | 海洋预报与模拟 | 图神经网络 / 时序与注意力模型 | [笔记](./2022/2206.12746/abstract.md) |
| 2020 | [Filtering Internal Tides from Wide-Swath Altimeter Data Using Convolutional Neural Networks](https://arxiv.org/abs/2005.01090) | arXiv | 数据同化与状态重建 | 卷积与编码器网络 | [笔记](./2020/2005.01090/abstract.md) |
| 2025 | [OceanBench: A Benchmark for Data-Driven Global Ocean Forecasting systems](https://openreview.net/forum?id=wZGe1Kqs8G) | NeurIPS 2025 Track on Datasets and Benchmarks | 基础方法与综述 | 物理约束学习 | [笔记](./2025/oceanbench-a-benchmark-for-data-driven-global-ocea/abstract.md) |

---

## 海浪与潮汐

> 海浪重建和预报、波高、潮汐与近岸工程，共 12 篇。

| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |
|------|------|-------|--------|----------|------|
| 2026 | [Data Driven Air Entrainment Velocity Parameterization by Breaking Waves](https://arxiv.org/abs/2602.04067) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2026/2602.04067/abstract.md) |
| 2025 | [SWR-Viz: AI-assisted Interactive Visual Analytics Framework for Ship Weather Routing](https://arxiv.org/abs/2511.15182) | arXiv | 海洋预报与模拟 | 物理约束学习 / 神经算子 | [笔记](./2025/2511.15182/abstract.md) |
| 2025 | [Small Ensemble-based Data Assimilation: A Machine Learning-Enhanced Data Assimilation Method with Limited Ensemble Size](https://arxiv.org/abs/2510.15284) | arXiv | 数据同化与状态重建 | 数据同化算法 | [笔记](./2025/2510.15284/abstract.md) |
| 2025 | [Data-Driven Reconstruction of Significant Wave Heights from Sparse Observations](https://arxiv.org/abs/2509.19384) | arXiv | 数据同化与状态重建 | 时序与注意力模型 / 生成式与概率方法 / 卷积与编码器网络 | [笔记](./2025/2509.19384/abstract.md) |
| 2025 | [GTS_Forecaster: a novel deep learning based geodetic time series forecasting toolbox with python](https://arxiv.org/abs/2509.10560) | arXiv | 海洋预报与模拟 | 图神经网络 / 时序与注意力模型 | [笔记](./2025/2509.10560/abstract.md) |
| 2025 | [Bridging Ocean Wave Physics and Deep Learning: Physics-Informed Neural Operators for Nonlinear Wavefield Reconstruction in Real-Time](https://arxiv.org/abs/2508.03315) | arXiv | 数据同化与状态重建 | 物理约束学习 / 神经算子 | [笔记](./2025/2508.03315/abstract.md) |
| 2025 | [Physics-informed neural networks for phase-resolved data assimilation and prediction of nonlinear ocean waves](https://arxiv.org/abs/2501.08430) | Physics of Fluids | 同化与预报一体化 | 数据同化算法 / 物理约束学习 | [笔记](./2025/2501.08430/abstract.md) |
| 2024 | [OceanCastNet: Wave Forecasting Network](https://arxiv.org/abs/2406.03848) | Journal of Advances in Modeling Earth Systems (JAMES) | 海洋预报与模拟 | 物理约束学习 | [笔记](./2024/2406.03848/abstract.md) |
| 2023 | [A Deep-learning Real-time Bias Correction Method for Significant Wave Height Forecasts in the Western North Pacific](https://arxiv.org/abs/2311.15001) | Ocean Modelling | 海洋预报与模拟 | 时序与注意力模型 | [笔记](./2023/2311.15001/abstract.md) |
| 2023 | [AI-GOMS: Large AI-Driven Global Ocean Modeling System](https://arxiv.org/abs/2308.03152) | arXiv | 海洋预报与模拟 | 卷积与编码器网络 | [笔记](./2023/2308.03152/abstract.md) |
| 2023 | [Machine Learning for Phase-Resolved Reconstruction of Nonlinear Ocean Wave Surface Elevations from Sparse Remote Sensing Data](https://arxiv.org/abs/2305.11913) | Ocean Engineering | 数据同化与状态重建 | 神经算子 / 卷积与编码器网络 | [笔记](./2023/2305.11913/abstract.md) |
| 2021 | [Significant Wave Height Prediction based on Wavelet Graph Neural Network](https://arxiv.org/abs/2107.09483) | arXiv | 海洋预报与模拟 | 图神经网络 | [笔记](./2021/2107.09483/abstract.md) |

---

## ENSO 与气候变率

> ENSO、PDO、NAO 及海气耦合气候预测，共 17 篇。

| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |
|------|------|-------|--------|----------|------|
| 2026 | [CNN-based forecasting of early winter NAO using sea surface temperature](https://arxiv.org/abs/2603.16312) | arXiv | 海洋预报与模拟 | 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2026/2603.16312/abstract.md) |
| 2026 | [Probabilistic reconstruction of global sea surface temperature using generative diffusion models](https://arxiv.org/abs/2603.16272) | arXiv | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2026/2603.16272/abstract.md) |
| 2026 | [Explore the Ideology of Deep Learning in ENSO Forecasts](https://arxiv.org/abs/2601.02050) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2026/2601.02050/abstract.md) |
| 2026 | [Extending SST Anomaly Forecasts Through Simultaneous Decomposition of Seasonal and PDO Modes](https://arxiv.org/abs/2601.01864) | arXiv | 海洋预报与模拟 | Koopman 与降阶模型 | [笔记](./2026/2601.01864/abstract.md) |
| 2025 | [Extratropical Atmospheric Circulation Response to ENSO in Deep Learning Pacific Pacemaker Experiments](https://arxiv.org/abs/2511.20899) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2511.20899/abstract.md) |
| 2025 | [SSTODE: Ocean-Atmosphere Physics-Informed Neural ODEs for Sea Surface Temperature Prediction](https://arxiv.org/abs/2511.05629) | NeurIPS | 海洋预报与模拟 | 物理约束学习 / 生成式与概率方法 | [笔记](./2025/2511.05629/abstract.md) |
| 2025 | [SamudrACE: Fast and Accurate Coupled Climate Modeling with 3D Ocean and Atmosphere Emulators](https://arxiv.org/abs/2509.12490) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2509.12490/abstract.md) |
| 2024 | [LangYa: Revolutionizing Cross-Spatiotemporal Ocean Forecasting](https://arxiv.org/abs/2412.18097) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2024/2412.18097/abstract.md) |
| 2024 | [CGKN: Conditional Gaussian Koopman Network](https://arxiv.org/abs/2410.20072) | Journal of Computational Physics | 海洋预报与模拟 | 数据同化算法 / Koopman 与降阶模型 | [笔记](./2024/2410.20072/abstract.md) |
| 2024 | [CAS-C ANGLONG: A SKILLFUL 3D TRANSFORMER MODEL FOR SUB-SEASONAL TO SEASONAL GLOBAL SEA SURFACE TEMPERATURE PREDICTION](https://arxiv.org/abs/2409.05369) | arXiv | 海洋预报与模拟 | 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2024/2409.05369/abstract.md) |
| 2024 | [DUNE: A MACHINE LEARNING DEEPUNET++BASED ENSEMBLE APPROACH TO MONTHLY, SEASONAL AND ANNUAL CLIMATE FORECASTING](https://arxiv.org/abs/2408.06262) | ICML | 海洋预报与模拟 | 卷积与编码器网络 | [笔记](./2024/2408.06262/abstract.md) |
| 2024 | [Tropical Pacific Ocean Data Assimilation](https://arxiv.org/abs/2406.07063) | arXiv | 数据同化与状态重建 | 数据同化算法 / 时序与注意力模型 | [笔记](./2024/2406.07063/abstract.md) |
| 2024 | [Using Deep Learning to Identify Initial Error Sensitivity for Interpretable ENSO Forecasts](https://arxiv.org/abs/2404.15419) | arXiv | 海洋预报与模拟 | 卷积与编码器网络 | [笔记](./2024/2404.15419/abstract.md) |
| 2023 | [Graph-Based Deep Learning for Sea Surface Temperature Forecasts](https://arxiv.org/abs/2305.09468) | ICLR Workshop | 海洋预报与模拟 | 图神经网络 | [笔记](./2023/2305.09468/abstract.md) |
| 2023 | [On the Relative Role of East and West Pacific Sea Surface Temperature (SST) Gradients in the Prediction Skill of Central Pacific NINO3.4 SST](https://arxiv.org/abs/2302.11357) | Ocean Dynamics | 海洋预报与模拟 | 卷积与编码器网络 | [笔记](./2023/2302.11357/abstract.md) |
| 2022 | [Data Assimilation in Operator Algebras](https://arxiv.org/abs/2206.13659) | Proceedings of the National Academy of Sciences | 数据同化与状态重建 | 数据同化算法 / Koopman 与降阶模型 | [笔记](./2022/2206.13659/abstract.md) |
| 2022 | [A Deep Learning Model for Forecasting Global Monthly Mean Sea Surface Temperature Anomalies](https://arxiv.org/abs/2202.09967) | arXiv | 海洋预报与模拟 | 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2022/2202.09967/abstract.md) |

---

## 环流、流场与涡旋

> 海洋环流、流速、锋面、涡旋及多尺度动力过程，共 41 篇。

| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |
|------|------|-------|--------|----------|------|
| 2026 | [Generative data assimilation highlights fronts as key regulators of ocean energy cascade](https://arxiv.org/abs/2608.14955) | arXiv | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2026/2608.14955/abstract.md) |
| 2026 | [High-resolution probabilistic estimation of three-dimensional regional ocean dynamics from sparse surface observations](https://arxiv.org/abs/2604.02850) | arXiv | 数据同化与状态重建 | 生成式与概率方法 | [笔记](./2026/2604.02850/abstract.md) |
| 2026 | [Data assimilation of coherent structures in parametric and gridded spaces: an idealized ocean eddy study](https://doi.org/10.5194/npg-33-489-2026) | Nonlinear processes in geophysics | 数据同化与状态重建 | 数据同化算法 / 其他数值与机器学习方法 | [笔记](./2026/doi-10-5194-npg-33-489-2026/abstract.md) |
| 2026 | [A Lagrangian Conditional Gaussian Koopman Network for Data Assimilation and Prediction](https://arxiv.org/abs/2603.14115) | arXiv | 同化与预报一体化 | 数据同化算法 / Koopman 与降阶模型 | [笔记](./2026/2603.14115/abstract.md) |
| 2026 | [CT-KAE: Continuous-Time Koopman Autoencoder for Efficient and Stable Ocean State Forecasting](https://arxiv.org/abs/2603.05560) | ICLR 2026 | 海洋预报与模拟 | Koopman 与降阶模型 / 卷积与编码器网络 | [笔记](./2026/2603.05560/abstract.md) |
| 2026 | [Reduced-Order Surrogates for Forced Flexible Mesh Coastal-Ocean Models](https://arxiv.org/abs/2602.05416) | arXiv | 海洋预报与模拟 | Koopman 与降阶模型 / 卷积与编码器网络 | [笔记](./2026/2602.05416/abstract.md) |
| 2026 | [Large-Ensemble Simulations Reveal Links Between Atmospheric Blocking Frequency and Sea Surface Temperature Variability](https://arxiv.org/abs/2602.05083) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2026/2602.05083/abstract.md) |
| 2026 | [Eddy-Resolving Global Ocean Forecasting with Multi-Scale Graph Neural Networks](https://arxiv.org/abs/2601.12775) | ICML | 海洋预报与模拟 | 图神经网络 | [笔记](./2026/2601.12775/abstract.md) |
| 2025 | [Neural ocean forecasting from sparse satellite-derived observations: a case-study for SSH dynamics and altimetry data](https://arxiv.org/abs/2512.22152) | arXiv | 海洋预报与模拟 | 数据同化算法 / 卷积与编码器网络 | [笔记](./2025/2512.22152/abstract.md) |
| 2025 | [NeuralOGCM: Differentiable Ocean Modeling with Learnable Physics](https://arxiv.org/abs/2512.11525) | NeurIPS | 海洋预报与模拟 | 物理约束学习 | [笔记](./2025/2512.11525/abstract.md) |
| 2025 | [Towards fully differentiable neural ocean model with Veros](https://arxiv.org/abs/2511.17427) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2511.17427/abstract.md) |
| 2025 | [SSTODE: Ocean-Atmosphere Physics-Informed Neural ODEs for Sea Surface Temperature Prediction](https://arxiv.org/abs/2511.05629) | NeurIPS | 海洋预报与模拟 | 物理约束学习 / 生成式与概率方法 | [笔记](./2025/2511.05629/abstract.md) |
| 2025 | [Leveraging an Atmospheric Foundational Model for Subregional Sea Surface Temperature Forecasting](https://arxiv.org/abs/2510.25563) | NeurIPS | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2510.25563/abstract.md) |
| 2025 | [Principled Operator Learning in Ocean Dynamics: The Role of Temporal Structure](https://arxiv.org/abs/2510.09792) | NeurIPS | 海洋预报与模拟 | 物理约束学习 / 神经算子 | [笔记](./2025/2510.09792/abstract.md) |
| 2025 | [Efficient Data Assimilation with Time Conditional Gaussian Koopman Network for Partially Observed Nonlinear Dynamical Systems](https://arxiv.org/abs/2507.08749) | arXiv | 数据同化与状态重建 | 数据同化算法 / Koopman 与降阶模型 | [笔记](./2025/2507.08749/abstract.md) |
| 2025 | [Causal Operator Discovery in Partial Differential Equations via Counterfactual Physics-Informed Neural Networks](https://arxiv.org/abs/2506.20181) | arXiv | 基础方法与综述 | 物理约束学习 / 神经算子 | [笔记](./2025/2506.20181/abstract.md) |
| 2025 | [Deep Learning for Canary Current Upwelling: A Case Study](https://arxiv.org/abs/2505.24429) | arXiv | 海洋预报与模拟 | 神经算子 / 图神经网络 | [笔记](./2025/2505.24429/abstract.md) |
| 2025 | [CTP: A hybrid CNN-Transformer-PINN model for ocean front](https://arxiv.org/abs/2505.10894) | arXiv | 海洋预报与模拟 | 物理约束学习 / 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2025/2505.10894/abstract.md) |
| 2025 | [LanTu: Dynamics-Enhanced Deep Learning for Eddy-Resolving Ocean Forecasting](https://arxiv.org/abs/2505.10191) | arXiv | 海洋预报与模拟 | 神经算子 / 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2025/2505.10191/abstract.md) |
| 2025 | [Generalizable neural-network parameterization of mesoscale eddies in idealized and global ocean models](https://arxiv.org/abs/2505.08900) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2505.08900/abstract.md) |
| 2025 | [Deep learning in the abyss: a stratified Physics Informed Neural Network for data assimilation](https://arxiv.org/abs/2503.19160) | JGR (Journal of Geophysical Research) | 数据同化与状态重建 | 数据同化算法 / 物理约束学习 / 卷积与编码器网络 | [笔记](./2025/2503.19160/abstract.md) |
| 2025 | [Enhanced State Estimation for turbulent flows combining Ensemble Data Assimilation and Machine Learning](https://arxiv.org/abs/2501.18262) | arXiv | 数据同化与状态重建 | 数据同化算法 | [笔记](./2025/2501.18262/abstract.md) |
| 2025 | [ORCAst: Operational High-Resolution Current Forecasts](https://arxiv.org/abs/2501.12054) | arXiv | 海洋预报与模拟 | 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2025/2501.12054/abstract.md) |
| 2024 | [CGKN: Conditional Gaussian Koopman Network](https://arxiv.org/abs/2410.20072) | Journal of Computational Physics | 海洋预报与模拟 | 数据同化算法 / Koopman 与降阶模型 | [笔记](./2024/2410.20072/abstract.md) |
| 2024 | [Parameter Analysis in Continuous Data Assimilation for Various Turbulence Models](https://arxiv.org/abs/2409.03042) | arXiv | 数据同化与状态重建 | 数据同化算法 | [笔记](./2024/2409.03042/abstract.md) |
| 2024 | [A Neural Network-Based Submesoscale Vertical Heat Flux Parameterization and Its Implementation in Regional Ocean Modeling System (ROMS)](https://arxiv.org/abs/2403.05028) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2024/2403.05028/abstract.md) |
| 2023 | [Enhancing Solutions for Complex PDEs: Introducing Complementary Convolution and Equivariant Attention in Fourier Neural Operators](https://arxiv.org/abs/2311.12902) | arXiv | 基础方法与综述 | 神经算子 / 时序与注意力模型 | [笔记](./2023/2311.12902/abstract.md) |
| 2023 | [Robust Ocean Subgrid-Scale Parameterizations Using Fourier Neural Operators](https://arxiv.org/abs/2310.02691) | NeurIPS | 海洋预报与模拟 | 神经算子 | [笔记](./2023/2310.02691/abstract.md) |
| 2023 | [AI-GOMS: Large AI-Driven Global Ocean Modeling System](https://arxiv.org/abs/2308.03152) | arXiv | 海洋预报与模拟 | 卷积与编码器网络 | [笔记](./2023/2308.03152/abstract.md) |
| 2023 | [On the Choice of Training Data for Machine Learning of Geostrophic Mesoscale Turbulence](https://arxiv.org/abs/2307.00734) | Journal of Advances in Modeling Earth Systems (JAMES) | 海洋预报与模拟 | 卷积与编码器网络 | [笔记](./2023/2307.00734/abstract.md) |
| 2022 | [Spatio-Temporal Super-Resolution Data Assimilation (SRDA) Utilizing Deep Neural Networks with Domain Generalization](https://arxiv.org/abs/2212.03656) | arXiv | 数据同化与状态重建 | 数据同化算法 / 卷积与编码器网络 | [笔记](./2022/2212.03656/abstract.md) |
| 2022 | [Modeling Oceanic Variables with Dynamic Graph Neural Networks](https://arxiv.org/abs/2206.12746) | arXiv | 海洋预报与模拟 | 图神经网络 / 时序与注意力模型 | [笔记](./2022/2206.12746/abstract.md) |
| 2022 | [Deep Learning Enhanced Ensemble-based Data Assimilation](https://arxiv.org/abs/2206.04811) | Journal of Computational Physics | 数据同化与状态重建 | 数据同化算法 | [笔记](./2022/2206.04811/abstract.md) |
| 2022 | [A Deep-Learning Usability Expansion Model of Ocean Observations](https://arxiv.org/abs/2206.01599) | arXiv | 数据同化与状态重建 | 数据同化算法 / 卷积与编码器网络 | [笔记](./2022/2206.01599/abstract.md) |
| 2021 | [Super-resolution data assimilation](https://arxiv.org/abs/2109.08017) | Ocean Dynamics | 数据同化与状态重建 | 数据同化算法 | [笔记](./2021/2109.08017/abstract.md) |
| 2020 | [Filtering Internal Tides from Wide-Swath Altimeter Data Using Convolutional Neural Networks](https://arxiv.org/abs/2005.01090) | arXiv | 数据同化与状态重建 | 卷积与编码器网络 | [笔记](./2020/2005.01090/abstract.md) |
| 2017 | [Data-driven discovery of Koopman eigenfunctions for control](https://arxiv.org/abs/1707.01146) | IEEE Transactions on Automatic Control / arXiv | 基础方法与综述 | Koopman 与降阶模型 | [笔记](./2017/1707.01146/abstract.md) |
| 2015 | [A framework for interpreting regularized state estimation](https://arxiv.org/abs/1511.04790) | Monthly Weather Review | 数据同化与状态重建 | 数据同化算法 | [笔记](./2015/1511.04790/abstract.md) |
| 2014 | [Optimal boundary conditions at the staircase-shaped coastlines](https://arxiv.org/abs/1402.7201) | Ocean Dynamics | 海洋预报与模拟 | 数据同化算法 | [笔记](./2014/1402.7201/abstract.md) |
| 2013 | [An Efficient Implementation of the Ensemble Kalman Filter Based on an Iterative Sherman-Morrison Formula](https://arxiv.org/abs/1302.3876) | Statistics and Computing | 数据同化与状态重建 | 数据同化算法 | [笔记](./2013/1302.3876/abstract.md) |
| 2012 | [Optimal Boundary Conditions for ORCA-2 Model](https://arxiv.org/abs/1212.3116) | Ocean Dynamics | 数据同化与状态重建 | 数据同化算法 | [笔记](./2012/1212.3116/abstract.md) |

---

## 区域海洋与近岸

> 区域海洋、沿岸、边缘海及特定海盆应用，共 29 篇。

| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |
|------|------|-------|--------|----------|------|
| 2026 | [Generative data assimilation highlights fronts as key regulators of ocean energy cascade](https://arxiv.org/abs/2608.14955) | arXiv | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2026/2608.14955/abstract.md) |
| 2026 | [High-resolution probabilistic estimation of three-dimensional regional ocean dynamics from sparse surface observations](https://arxiv.org/abs/2604.02850) | arXiv | 数据同化与状态重建 | 生成式与概率方法 | [笔记](./2026/2604.02850/abstract.md) |
| 2026 | [Four-dimensional variational ocean reanalysis for the seas around Japan over 60 years (FORA-JPN60):Part I - system configuration and basic performance](https://doi.org/10.1007/s10872-026-00795-x) | Journal of Oceanography | 数据同化与状态重建 | 数据同化算法 | [笔记](./2026/doi-10-1007-s10872-026-00795-x/abstract.md) |
| 2026 | [Data Driven Reconstruction of Upper Ocean Profiles for Improved State Estimation in the Philippine Sea](https://doi.org/10.1029/2025ms005679) | Journal of Advances in Modeling Earth Systems | 同化与预报一体化 | 数据同化算法 / 时序与注意力模型 | [笔记](./2026/doi-10-1029-2025ms005679/abstract.md) |
| 2026 | [Specialized SWOT SSH Data Assimilation Improves the Representation of Multiscale Variability in the Ocean Model](https://doi.org/10.1029/2026gl124606) | Geophysical Research Letters | 数据同化与状态重建 | 数据同化算法 | [笔记](./2026/doi-10-1029-2026gl124606/abstract.md) |
| 2026 | [A Variationally Constrained Attention Model for Sea Surface Height Reconstruction With Multisource Observations](https://doi.org/10.1109/lsens.2026.3721340) | IEEE Sensors Letters | 数据同化与状态重建 | 数据同化算法 / 物理约束学习 / 时序与注意力模型 | [笔记](./2026/doi-10-1109-lsens-2026-3721340/abstract.md) |
| 2026 | [Variational multivariate data assimilation improves sea-ice analysis and forecasting](https://doi.org/10.21203/rs.3.rs-10699873/v1) | Research Square | 同化与预报一体化 | 数据同化算法 / 生成式与概率方法 | [笔记](./2026/doi-10-21203-rs-3-rs-10699873-v1/abstract.md) |
| 2026 | [Three-Dimensional Thermohaline Field Forecast Using a Numerical Model Assimilating AI-Reconstructed Parameters in the Western Indian Ocean](https://doi.org/10.3390/jmse14131214) | Journal of Marine Science and Engineering | 同化与预报一体化 | 数据同化算法 / 通用神经网络与基础模型 | [笔记](./2026/doi-10-3390-jmse14131214/abstract.md) |
| 2026 | [Nonlinear Latent-Space Data Assimilation for Sea Surface Height Reconstruction from Sparse Observations](https://doi.org/10.3390/rs18183221) | Remote Sensing | 数据同化与状态重建 | 数据同化算法 / 卷积与编码器网络 | [笔记](./2026/doi-10-3390-rs18183221/abstract.md) |
| 2026 | [HIDRA-D: deep-learning model for dense sea level forecasting using sparse altimetry and tide gauge data](https://doi.org/10.5194/gmd-19-2177-2026) | Geoscientific model development | 海洋预报与模拟 | 通用神经网络与基础模型 / 其他数值与机器学习方法 | [笔记](./2026/doi-10-5194-gmd-19-2177-2026/abstract.md) |
| 2026 | [Ensemble Graph Neural Networks for Probabilistic Sea Surface Temperature Forecasting via Input Perturbations](https://arxiv.org/abs/2603.06153) | NeurIPS | 海洋预报与模拟 | 图神经网络 / 生成式与概率方法 | [笔记](./2026/2603.06153/abstract.md) |
| 2026 | [Reduced-Order Surrogates for Forced Flexible Mesh Coastal-Ocean Models](https://arxiv.org/abs/2602.05416) | arXiv | 海洋预报与模拟 | Koopman 与降阶模型 / 卷积与编码器网络 | [笔记](./2026/2602.05416/abstract.md) |
| 2026 | [Benchmarking Artificial Intelligence Models for Daily Coastal Hypoxia Forecasting](https://arxiv.org/abs/2602.05178) | arXiv | 海洋预报与模拟 | 时序与注意力模型 | [笔记](./2026/2602.05178/abstract.md) |
| 2026 | [Extending SST Anomaly Forecasts Through Simultaneous Decomposition of Seasonal and PDO Modes](https://arxiv.org/abs/2601.01864) | arXiv | 海洋预报与模拟 | Koopman 与降阶模型 | [笔记](./2026/2601.01864/abstract.md) |
| 2025 | [Leveraging an Atmospheric Foundational Model for Subregional Sea Surface Temperature Forecasting](https://arxiv.org/abs/2510.25563) | NeurIPS | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2510.25563/abstract.md) |
| 2025 | [Prediction of Sea Ice Velocity and Concentration in the Arctic Ocean using Physics-informed Neural Network](https://arxiv.org/abs/2510.17756) | arXiv | 海洋预报与模拟 | 物理约束学习 / 卷积与编码器网络 | [笔记](./2025/2510.17756/abstract.md) |
| 2025 | [Principled Operator Learning in Ocean Dynamics: The Role of Temporal Structure](https://arxiv.org/abs/2510.09792) | NeurIPS | 海洋预报与模拟 | 物理约束学习 / 神经算子 | [笔记](./2025/2510.09792/abstract.md) |
| 2025 | [Generative Lagrangian Data Assimilation for Ocean Dynamics under Extreme Sparsity](https://arxiv.org/abs/2507.06479) | arXiv | 数据同化与状态重建 | 数据同化算法 / 神经算子 / 生成式与概率方法 / +1 | [笔记](./2025/2507.06479/abstract.md) |
| 2025 | [SeaCast: Accurate Mediterranean Sea Forecasting via Graph-Based Deep Learning](https://arxiv.org/abs/2506.23900) | arXiv | 海洋预报与模拟 | 图神经网络 | [笔记](./2025/2506.23900/abstract.md) |
| 2025 | [Deep Learning for Canary Current Upwelling: A Case Study](https://arxiv.org/abs/2505.24429) | arXiv | 海洋预报与模拟 | 神经算子 / 图神经网络 | [笔记](./2025/2505.24429/abstract.md) |
| 2025 | [Observation-only learning of neural mapping schemes for gappy satellite-derived ocean colour parameters](https://arxiv.org/abs/2503.11532) | IEEE Transactions on Geoscience and Remote Sensing | 数据同化与状态重建 | 数据同化算法 | [笔记](./2025/2503.11532/abstract.md) |
| 2024 | [Regional Ocean Forecasting with Hierarchical Graph Neural Networks](https://arxiv.org/abs/2410.11807) | NeurIPS | 海洋预报与模拟 | 图神经网络 | [笔记](./2024/2410.11807/abstract.md) |
| 2024 | [Tropical Pacific Ocean Data Assimilation](https://arxiv.org/abs/2406.07063) | arXiv | 数据同化与状态重建 | 数据同化算法 / 时序与注意力模型 | [笔记](./2024/2406.07063/abstract.md) |
| 2024 | [A Neural Network-Based Submesoscale Vertical Heat Flux Parameterization and Its Implementation in Regional Ocean Modeling System (ROMS)](https://arxiv.org/abs/2403.05028) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2024/2403.05028/abstract.md) |
| 2023 | [A Deep-learning Real-time Bias Correction Method for Significant Wave Height Forecasts in the Western North Pacific](https://arxiv.org/abs/2311.15001) | Ocean Modelling | 海洋预报与模拟 | 时序与注意力模型 | [笔记](./2023/2311.15001/abstract.md) |
| 2023 | [OceanNet: A Principled Neural Operator-Based Digital Twin for Regional Oceans](https://arxiv.org/abs/2310.00813) | arXiv | 海洋预报与模拟 | 神经算子 | [笔记](./2023/2310.00813/abstract.md) |
| 2022 | [A Deep-Learning Usability Expansion Model of Ocean Observations](https://arxiv.org/abs/2206.01599) | arXiv | 数据同化与状态重建 | 数据同化算法 / 卷积与编码器网络 | [笔记](./2022/2206.01599/abstract.md) |
| 2021 | [Significant Wave Height Prediction based on Wavelet Graph Neural Network](https://arxiv.org/abs/2107.09483) | arXiv | 海洋预报与模拟 | 图神经网络 | [笔记](./2021/2107.09483/abstract.md) |
| 2020 | [Analyzing Koopman approaches to physics-informed machine learning for long-term sea-surface temperature forecasting](https://arxiv.org/abs/2010.00399) | arXiv | 海洋预报与模拟 | 物理约束学习 / Koopman 与降阶模型 / 卷积与编码器网络 | [笔记](./2020/2010.00399/abstract.md) |

---

## 全球海洋与气候系统

> 全球海洋模式、耦合气候与地球系统模拟，共 26 篇。

| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |
|------|------|-------|--------|----------|------|
| 2026 | [Impact of the Individual Satellite Sea Surface Temperature Observations in the Global Ocean Reanalysis GODAPS2-RA: an Observing System Experiment Approach](https://doi.org/10.1007/s13143-026-00465-4) | Asia-Pacific Journal of Atmospheric Sciences | 数据同化与状态重建 | 数据同化算法 | [笔记](./2026/doi-10-1007-s13143-026-00465-4/abstract.md) |
| 2026 | [Reconstructing the Global Ocean from the Historical Observing Record with Generative Data Assimilation](https://doi.org/10.22541/essoar.15011822/v1) | ESS Open Archive | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2026/doi-10-22541-essoar-15011822-v1/abstract.md) |
| 2026 | [LFS-SEnDA: a global ocean forecast system with an efficient Sliding-Ensemble-based Data Assimilation scheme](https://doi.org/10.5194/egusphere-2026-4602) | DOI | 同化与预报一体化 | 数据同化算法 | [笔记](./2026/doi-10-5194-egusphere-2026-4602/abstract.md) |
| 2026 | [CNN-based forecasting of early winter NAO using sea surface temperature](https://arxiv.org/abs/2603.16312) | arXiv | 海洋预报与模拟 | 时序与注意力模型 / 卷积与编码器网络 | [笔记](./2026/2603.16312/abstract.md) |
| 2026 | [HybridOM: Hybrid Physics-Based and Data-Driven Global Ocean Modeling with Efficient Spatial Downscaling](https://arxiv.org/abs/2602.00598) | arXiv | 海洋预报与模拟 | 物理约束学习 / 神经算子 | [笔记](./2026/2602.00598/abstract.md) |
| 2026 | [Eddy-Resolving Global Ocean Forecasting with Multi-Scale Graph Neural Networks](https://arxiv.org/abs/2601.12775) | ICML | 海洋预报与模拟 | 图神经网络 | [笔记](./2026/2601.12775/abstract.md) |
| 2025 | [NeuralOGCM: Differentiable Ocean Modeling with Learnable Physics](https://arxiv.org/abs/2512.11525) | NeurIPS | 海洋预报与模拟 | 物理约束学习 | [笔记](./2025/2512.11525/abstract.md) |
| 2025 | [Extratropical Atmospheric Circulation Response to ENSO in Deep Learning Pacific Pacemaker Experiments](https://arxiv.org/abs/2511.20899) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2511.20899/abstract.md) |
| 2025 | [OceanForecastBench: A Benchmark Dataset for Data-Driven Global Ocean Forecasting](https://arxiv.org/abs/2511.18732) | JGR: Machine Learning and Computation | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2511.18732/abstract.md) |
| 2025 | [Advancing Ocean State Estimation with efficient and scalable AI](https://arxiv.org/abs/2511.06041) | arXiv | 数据同化与状态重建 | 数据同化算法 / 卷积与编码器网络 | [笔记](./2025/2511.06041/abstract.md) |
| 2025 | [SSTODE: Ocean-Atmosphere Physics-Informed Neural ODEs for Sea Surface Temperature Prediction](https://arxiv.org/abs/2511.05629) | NeurIPS | 海洋预报与模拟 | 物理约束学习 / 生成式与概率方法 | [笔记](./2025/2511.05629/abstract.md) |
| 2025 | [SamudrACE: Fast and Accurate Coupled Climate Modeling with 3D Ocean and Atmosphere Emulators](https://arxiv.org/abs/2509.12490) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2509.12490/abstract.md) |
| 2025 | [NeuralOM: Neural Ocean Model for S2S Simulation](https://arxiv.org/abs/2505.21020) | arXiv | 海洋预报与模拟 | 物理约束学习 / 神经算子 / 图神经网络 | [笔记](./2025/2505.21020/abstract.md) |
| 2025 | [Generalizable neural-network parameterization of mesoscale eddies in idealized and global ocean models](https://arxiv.org/abs/2505.08900) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2025/2505.08900/abstract.md) |
| 2024 | [LangYa: Revolutionizing Cross-Spatiotemporal Ocean Forecasting](https://arxiv.org/abs/2412.18097) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2024/2412.18097/abstract.md) |
| 2023 | [Multi-decadal Sea Level Prediction using Neural Networks and Spectral Clustering on Climate Model Large Ensembles and Satellite Altimeter Data](https://arxiv.org/abs/2310.04540) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2023/2310.04540/abstract.md) |
| 2023 | [Robust Ocean Subgrid-Scale Parameterizations Using Fourier Neural Operators](https://arxiv.org/abs/2310.02691) | NeurIPS | 海洋预报与模拟 | 神经算子 | [笔记](./2023/2310.02691/abstract.md) |
| 2023 | [AI-GOMS: Large AI-Driven Global Ocean Modeling System](https://arxiv.org/abs/2308.03152) | arXiv | 海洋预报与模拟 | 卷积与编码器网络 | [笔记](./2023/2308.03152/abstract.md) |
| 2023 | [Graph-Based Deep Learning for Sea Surface Temperature Forecasts](https://arxiv.org/abs/2305.09468) | ICLR Workshop | 海洋预报与模拟 | 图神经网络 | [笔记](./2023/2305.09468/abstract.md) |
| 2023 | [Deep Learning of Systematic Sea Ice Model Errors from Data Assimilation Increments](https://arxiv.org/abs/2304.03832) | Journal of Advances in Modeling Earth Systems (JAMES) | 数据同化与状态重建 | 数据同化算法 / 卷积与编码器网络 | [笔记](./2023/2304.03832/abstract.md) |
| 2022 | [Data Assimilation in Operator Algebras](https://arxiv.org/abs/2206.13659) | Proceedings of the National Academy of Sciences | 数据同化与状态重建 | 数据同化算法 / Koopman 与降阶模型 | [笔记](./2022/2206.13659/abstract.md) |
| 2022 | [GNN-Surrogate: A Hierarchical and Adaptive Graph Neural Network for Parameter Space Exploration of Unstructured-Mesh Ocean Simulations](https://arxiv.org/abs/2202.08956) | arXiv | 海洋预报与模拟 | 图神经网络 | [笔记](./2022/2202.08956/abstract.md) |
| 2021 | [PCE-PINNs: Physics-Informed Neural Networks for Uncertainty Propagation in Ocean Modeling](https://arxiv.org/abs/2105.02939) | ICLR 2021 Workshop on AI for Modeling Oceans and Climate Change | 海洋预报与模拟 | 物理约束学习 / 生成式与概率方法 | [笔记](./2021/2105.02939/abstract.md) |
| 2021 | [Using Machine Learning at Scale in HPC Simulations with SmartSim: An Application to Ocean Climate Modeling](https://arxiv.org/abs/2104.09355) | arXiv | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2021/2104.09355/abstract.md) |
| 2015 | [A framework for interpreting regularized state estimation](https://arxiv.org/abs/1511.04790) | Monthly Weather Review | 数据同化与状态重建 | 数据同化算法 | [笔记](./2015/1511.04790/abstract.md) |
| 2025 | [OceanBench: A Benchmark for Data-Driven Global Ocean Forecasting systems](https://openreview.net/forum?id=wZGe1Kqs8G) | NeurIPS 2025 Track on Datasets and Benchmarks | 基础方法与综述 | 物理约束学习 | [笔记](./2025/oceanbench-a-benchmark-for-data-driven-global-ocea/abstract.md) |

---

## 海冰与深海

> 海冰、深海、次表层与深渊过程，共 5 篇。

| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |
|------|------|-------|--------|----------|------|
| 2026 | [Variational multivariate data assimilation improves sea-ice analysis and forecasting](https://doi.org/10.21203/rs.3.rs-10699873/v1) | Research Square | 同化与预报一体化 | 数据同化算法 / 生成式与概率方法 | [笔记](./2026/doi-10-21203-rs-3-rs-10699873-v1/abstract.md) |
| 2026 | [Reconstructing the Global Ocean from the Historical Observing Record with Generative Data Assimilation](https://doi.org/10.22541/essoar.15011822/v1) | ESS Open Archive | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2026/doi-10-22541-essoar-15011822-v1/abstract.md) |
| 2025 | [Prediction of Sea Ice Velocity and Concentration in the Arctic Ocean using Physics-informed Neural Network](https://arxiv.org/abs/2510.17756) | arXiv | 海洋预报与模拟 | 物理约束学习 / 卷积与编码器网络 | [笔记](./2025/2510.17756/abstract.md) |
| 2025 | [Deep learning in the abyss: a stratified Physics Informed Neural Network for data assimilation](https://arxiv.org/abs/2503.19160) | JGR (Journal of Geophysical Research) | 数据同化与状态重建 | 数据同化算法 / 物理约束学习 / 卷积与编码器网络 | [笔记](./2025/2503.19160/abstract.md) |
| 2023 | [Deep Learning of Systematic Sea Ice Model Errors from Data Assimilation Increments](https://arxiv.org/abs/2304.03832) | Journal of Advances in Modeling Earth Systems (JAMES) | 数据同化与状态重建 | 数据同化算法 / 卷积与编码器网络 | [笔记](./2023/2304.03832/abstract.md) |

---

## 生物地球化学与环境

> 碳循环、海洋生态、缺氧及污染物输运，共 5 篇。

| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |
|------|------|-------|--------|----------|------|
| 2026 | [Benchmarking Artificial Intelligence Models for Daily Coastal Hypoxia Forecasting](https://arxiv.org/abs/2602.05178) | arXiv | 海洋预报与模拟 | 时序与注意力模型 | [笔记](./2026/2602.05178/abstract.md) |
| 2025 | [Physics-Informed Neural Networks for Modeling Ocean Pollutant Transport](https://arxiv.org/abs/2507.08834) | arXiv | 海洋预报与模拟 | 物理约束学习 / 生成式与概率方法 | [笔记](./2025/2507.08834/abstract.md) |
| 2025 | [Deep Learning for Canary Current Upwelling: A Case Study](https://arxiv.org/abs/2505.24429) | arXiv | 海洋预报与模拟 | 神经算子 / 图神经网络 | [笔记](./2025/2505.24429/abstract.md) |
| 2025 | [Observation-only learning of neural mapping schemes for gappy satellite-derived ocean colour parameters](https://arxiv.org/abs/2503.11532) | IEEE Transactions on Geoscience and Remote Sensing | 数据同化与状态重建 | 数据同化算法 | [笔记](./2025/2503.11532/abstract.md) |
| 2023 | [AI-GOMS: Large AI-Driven Global Ocean Modeling System](https://arxiv.org/abs/2308.03152) | arXiv | 海洋预报与模拟 | 卷积与编码器网络 | [笔记](./2023/2308.03152/abstract.md) |

---

## 通用海洋建模与观测

> 未限定变量的海洋建模、观测、同化与预报任务，共 10 篇。

| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |
|------|------|-------|--------|----------|------|
| 2026 | [Reducing Model Biases With Machine Learning Corrections Derived From Ocean Data Assimilation Increments](https://doi.org/10.1029/2026ms005736) | Journal of Advances in Modeling Earth Systems | 同化与预报一体化 | 数据同化算法 / 通用神经网络与基础模型 | [笔记](./2026/doi-10-1029-2026ms005736/abstract.md) |
| 2026 | [Weakly Coupled Atmosphere–Ocean Data Assimilation in the KIM (Korean Integrated Model) Coupled Earth System](https://doi.org/10.1175/mwr-d-26-0125.1) | Monthly Weather Review | 同化与预报一体化 | 数据同化算法 | [笔记](./2026/doi-10-1175-mwr-d-26-0125-1/abstract.md) |
| 2026 | [Recovering Unobserved Ocean States from Atmospheric Observations with Latent Strongly Coupled Data Assimilation](https://doi.org/10.3390/atmos17121206) | Atmosphere | 数据同化与状态重建 | 数据同化算法 / 通用神经网络与基础模型 | [笔记](./2026/doi-10-3390-atmos17121206/abstract.md) |
| 2026 | [LETKF-based Ocean Research Analysis version 2.0 for a quasi-global domain (LORA-QG): validation and intercomparison with eddy-permitting global ocean reanalysis datasets](https://doi.org/10.5194/os-22-2915-2026) | Ocean science | 数据同化与状态重建 | 数据同化算法 | [笔记](./2026/doi-10-5194-os-22-2915-2026/abstract.md) |
| 2024 | [Conditional Gaussian Ensemble Kalman Filtering](https://arxiv.org/abs/2409.14300) | arXiv | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2024/2409.14300/abstract.md) |
| 2024 | [Semilinear Neural Operators for Ocean Forecasting](https://arxiv.org/abs/2402.15656) | arXiv | 海洋预报与模拟 | 数据同化算法 | [笔记](./2024/2402.15656/abstract.md) |
| 2023 | [Application of Deep Learning to the Estimation of Normalization Coefficients in Diffusion-Based Covariance Models](https://arxiv.org/abs/2312.05068) | arXiv | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 / 卷积与编码器网络 | [笔记](./2023/2312.05068/abstract.md) |
| 2021 | [Towards Optimally Weighted Physics-Informed Neural Networks in Ocean Modelling](https://arxiv.org/abs/2106.08747) | arXiv | 海洋预报与模拟 | 物理约束学习 | [笔记](./2021/2106.08747/abstract.md) |
| 2019 | [A Fast Tunable Blurring Algorithm for Scattered Data](https://arxiv.org/abs/1906.06722) | SIAM Journal on Scientific Computing | 数据同化与状态重建 | 其他数值与机器学习方法 | [笔记](./2019/1906.06722/abstract.md) |
| 2011 | [Particle Kalman Filtering: A Nonlinear Bayesian Framework for Ensemble Kalman Filters](https://arxiv.org/abs/1108.0168) | Monthly Weather Review | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2011/1108.0168/abstract.md) |

---

## 大气与天气系统

> 数值天气预报、大气科学及可迁移的地球系统任务，共 10 篇。

| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |
|------|------|-------|--------|----------|------|
| 2026 | [Weakly Coupled Atmosphere–Ocean Data Assimilation in the KIM (Korean Integrated Model) Coupled Earth System](https://doi.org/10.1175/mwr-d-26-0125.1) | Monthly Weather Review | 同化与预报一体化 | 数据同化算法 | [笔记](./2026/doi-10-1175-mwr-d-26-0125-1/abstract.md) |
| 2025 | [Meta-Learning Fourier Neural Operators for Hessian Inversion and Enhanced Variational Data Assimilation](https://arxiv.org/abs/2509.22949) | arXiv | 数据同化与状态重建 | 数据同化算法 / 神经算子 | [笔记](./2025/2509.22949/abstract.md) |
| 2025 | [Tensor-Var: Efficient Four-Dimensional Variational Data Assimilation](https://arxiv.org/abs/2501.13312) | arXiv | 数据同化与状态重建 | 数据同化算法 | [笔记](./2025/2501.13312/abstract.md) |
| 2024 | [Conditional Gaussian Ensemble Kalman Filtering](https://arxiv.org/abs/2409.14300) | arXiv | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2024/2409.14300/abstract.md) |
| 2024 | [Validating Deep Learning Weather Forecast Models](https://arxiv.org/abs/2404.17652) | Artificial Intelligence for the Earth Systems | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2024/2404.17652/abstract.md) |
| 2024 | [FuXi-DA: A Generalized Deep Learning Data Assimilation Framework](https://arxiv.org/abs/2404.08522) | npj Climate and Atmospheric Science | 数据同化与状态重建 | 数据同化算法 | [笔记](./2024/2404.08522/abstract.md) |
| 2024 | [Semilinear Neural Operators for Ocean Forecasting](https://arxiv.org/abs/2402.15656) | arXiv | 海洋预报与模拟 | 数据同化算法 | [笔记](./2024/2402.15656/abstract.md) |
| 2022 | [Ensemble Kalman Methods: A Mean Field Perspective](https://arxiv.org/abs/2209.11371) | arXiv | 数据同化与状态重建 | 数据同化算法 | [笔记](./2022/2209.11371/abstract.md) |
| 2021 | [Sub-seasonal forecasting with a large ensemble of deep-learning weather prediction models](https://arxiv.org/abs/2102.05107) | Journal of Advances in Modeling Earth Systems (JAMES) | 海洋预报与模拟 | 通用神经网络与基础模型 | [笔记](./2021/2102.05107/abstract.md) |
| 2011 | [Particle Kalman Filtering: A Nonlinear Bayesian Framework for Ensemble Kalman Filters](https://arxiv.org/abs/1108.0168) | Monthly Weather Review | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2011/1108.0168/abstract.md) |

---

## 跨领域动力系统与方法验证

> 通用动力系统、反问题、控制及跨领域基准，共 13 篇。

| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |
|------|------|-------|--------|----------|------|
| 2026 | [Weakly Coupled Atmosphere–Ocean Data Assimilation in the KIM (Korean Integrated Model) Coupled Earth System](https://doi.org/10.1175/mwr-d-26-0125.1) | Monthly Weather Review | 同化与预报一体化 | 数据同化算法 | [笔记](./2026/doi-10-1175-mwr-d-26-0125-1/abstract.md) |
| 2026 | [Recovering Unobserved Ocean States from Atmospheric Observations with Latent Strongly Coupled Data Assimilation](https://doi.org/10.3390/atmos17121206) | Atmosphere | 数据同化与状态重建 | 数据同化算法 / 通用神经网络与基础模型 | [笔记](./2026/doi-10-3390-atmos17121206/abstract.md) |
| 2026 | [Nonlinear Latent-Space Data Assimilation for Sea Surface Height Reconstruction from Sparse Observations](https://doi.org/10.3390/rs18183221) | Remote Sensing | 数据同化与状态重建 | 数据同化算法 / 卷积与编码器网络 | [笔记](./2026/doi-10-3390-rs18183221/abstract.md) |
| 2024 | [Machine Learning for Inverse Problems and Data Assimilation](https://arxiv.org/abs/2410.10523) | arXiv | 数据同化与状态重建 | 数据同化算法 | [笔记](./2024/2410.10523/abstract.md) |
| 2024 | [KODA: A Data-Driven Recursive Model for Time Series Forecasting and data assimilation using koopman operators](https://arxiv.org/abs/2409.19518) | NeurIPS | 同化与预报一体化 | 数据同化算法 / 时序与注意力模型 / Koopman 与降阶模型 | [笔记](./2024/2409.19518/abstract.md) |
| 2024 | [Randomized Physics-Informed Neural Networks for Bayesian Data Assimilation](https://arxiv.org/abs/2407.04617) | arXiv | 数据同化与状态重建 | 数据同化算法 / 物理约束学习 / 生成式与概率方法 | [笔记](./2024/2407.04617/abstract.md) |
| 2024 | [Deep Koopman Learning from Noisy Data](https://arxiv.org/abs/2405.16649) | arXiv | 基础方法与综述 | Koopman 与降阶模型 | [笔记](./2024/2405.16649/abstract.md) |
| 2024 | [Koopman-based Deep Learning for Nonlinear System Estimation](https://arxiv.org/abs/2405.00627) | arXiv | 数据同化与状态重建 | Koopman 与降阶模型 | [笔记](./2024/2405.00627/abstract.md) |
| 2023 | [Neural Koopman Prior for Data Assimilation](https://arxiv.org/abs/2309.05317) | IEEE Transactions on Signal Processing | 数据同化与状态重建 | 数据同化算法 / Koopman 与降阶模型 / 卷积与编码器网络 | [笔记](./2023/2309.05317/abstract.md) |
| 2023 | [Echo State Network for Data Assimilation](https://arxiv.org/abs/2304.00198) | arXiv | 数据同化与状态重建 | 数据同化算法 / Koopman 与降阶模型 | [笔记](./2023/2304.00198/abstract.md) |
| 2022 | [Physics-Informed Deep Neural Operator Networks](https://arxiv.org/abs/2207.05748) | arXiv | 海洋预报与模拟 | 物理约束学习 / 神经算子 | [笔记](./2022/2207.05748/abstract.md) |
| 2022 | [Scientific Machine Learning through Physics-Informed Neural Networks: Where we are and What&#39;s next](https://arxiv.org/abs/2201.05624) | arXiv | 基础方法与综述 | 物理约束学习 | [笔记](./2022/2201.05624/abstract.md) |
| 2021 | [A Langevinized Ensemble Kalman Filter for Large-Scale Static and Dynamic Learning](https://arxiv.org/abs/2105.05363) | arXiv | 数据同化与状态重建 | 数据同化算法 / 生成式与概率方法 | [笔记](./2021/2105.05363/abstract.md) |

---

*最后更新: 2026-12-22*