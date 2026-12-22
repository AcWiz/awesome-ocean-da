# -*- coding: utf-8 -*-
"""AI + 海洋数据同化论文的检索、评分和标签配置。"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class SearchTopic:
    """一组可独立统计成功、失败和命中情况的 arXiv 查询。"""

    name: str
    query: str
    priority: int = 0


# 查询应保持高召回，最终是否入选由 collect_papers.py 的内容评分决定。
SEARCH_TOPICS = [
    SearchTopic(
        "ocean-da-ml",
        'all:"ocean" AND (all:"data assimilation" OR all:"state estimation") '
        'AND (all:"learning" OR all:"neural")',
        priority=2,
    ),
    SearchTopic(
        "ocean-forecast-ml",
        '(all:"ocean forecast" OR all:"ocean prediction") '
        'AND (all:"machine learning" OR all:"deep learning" OR all:"neural")',
        priority=2,
    ),
    SearchTopic(
        "sea-surface-ml",
        '(all:"sea surface temperature" OR all:"sea surface height") '
        'AND (all:"learning" OR all:"neural" OR all:"forecast")',
        priority=2,
    ),
    SearchTopic(
        "neural-operator-ocean",
        'all:"ocean" AND (all:"neural operator" OR all:"Fourier neural operator")',
        priority=1,
    ),
    SearchTopic(
        "physics-informed-ocean",
        'all:"ocean" AND (all:"physics-informed" OR all:"physics constrained") '
        'AND all:"neural"',
        priority=1,
    ),
    SearchTopic(
        "graph-ocean",
        'all:"ocean" AND (all:"graph neural network" OR all:"graph network")',
        priority=1,
    ),
    SearchTopic(
        "koopman-ocean",
        '(all:"ocean" OR all:"sea surface") AND all:"Koopman"',
        priority=1,
    ),
    SearchTopic(
        "ocean-reanalysis",
        '(all:"ocean reanalysis" OR all:"ocean data assimilation") '
        'AND (all:"neural" OR all:"learning" OR all:"ensemble Kalman")',
        priority=2,
    ),
    SearchTopic(
        "enso-ml",
        '(all:"ENSO" OR all:"El Nino") '
        'AND (all:"machine learning" OR all:"deep learning" OR all:"neural")',
        priority=1,
    ),
    SearchTopic(
        "coastal-wave-ml",
        '(all:"coastal ocean" OR all:"ocean wave") '
        'AND (all:"machine learning" OR all:"deep learning" OR all:"neural")',
        priority=0,
    ),
]

# 兼容仍从旧接口读取查询字符串的外部脚本。
SEARCH_QUERIES = [topic.query for topic in SEARCH_TOPICS]


# 内容评分信号。值越大，词汇对项目主题的区分度越高。
OCEAN_SIGNAL_TERMS: Dict[str, int] = {
    "ocean": 3,
    "oceanic": 3,
    "oceans": 3, "oceanography": 3, "oceanographic": 3,
    "sea surface": 3, "sea-surface": 3, "altimetry": 2,
    "marine heatwave": 4, "marine heatwaves": 4, "sea level anomaly": 4,
    "argo floats": 3, "swot altimetry": 4, "storm surge": 3,
    "ocean circulation": 4,
    "ocean model": 3,
    "sea surface temperature": 4,
    "sea surface height": 4,
    "sea level": 3,
    "sst": 3,
    "ssh": 3,
    "enso": 3,
    "el nino": 3,
    "el niño": 3,
    "sea ice": 3,
    "air-sea": 2,
    "coastal": 2,
    "marine": 1,
    "tidal": 2,
    "ocean wave": 3,
    "wave height": 2,
    "subsurface": 1,
    "thermocline": 2,
    "mesoscale": 2,
    "eddy": 2,
}

AI_SIGNAL_TERMS: Dict[str, int] = {
    "machine learning": 3,
    "deep learning": 3,
    "neural network": 3,
    "neural networks": 3, "neural operators": 3, "diffusion models": 3,
    "foundation models": 3, "transformers": 2, "neural": 2, "u-net": 2,
    "generative ai": 3, "deep neural": 3, "machine-learning": 3,
    "neural operator": 3,
    "graph neural": 3,
    "physics-informed": 3,
    "physics informed": 3,
    "pinn": 3,
    "transformer": 2,
    "lstm": 2,
    "koopman": 2,
    "reservoir computing": 2,
    "surrogate model": 2,
    "foundation model": 3,
    "diffusion model": 2,
    "data-driven": 2,
    "data driven": 2,
    "artificial intelligence": 2,
}

ASSIMILATION_SIGNAL_TERMS: Dict[str, int] = {
    "data assimilation": 4,
    "ocean state estimation": 4, "ocean state reconstruction": 4,
    "3d-var": 3, "3dvar": 3, "4dvarnet": 4, "optimal interpolation": 3,
    "state estimation": 3,
    "ocean reanalysis": 4,
    "ensemble kalman": 3,
    "enkf": 3,
    "4d-var": 3,
    "4dvar": 3,
    "variational assimilation": 3,
}

FORECAST_SIGNAL_TERMS: Dict[str, int] = {
    "forecast": 3,
    "forecasting": 3,
    "prediction": 2,
    "forecasts": 3, "predictions": 2, "predicting": 2, "reconstructing": 2,
    "gap filling": 2, "super resolution": 2, "mapping": 1,
    "nowcasting": 2,
    "reconstruction": 2,
    "downscaling": 2,
    "emulator": 2,
    "simulation": 1,
    "modeling": 1,
}

# 仅保留足够明确的跨领域排除短语。雷达、声学和波浪本身可能属于合法海洋应用。
EXCLUDE_TERMS = [
    "marine biology",
    "fish species",
    "fish classification",
    "fisheries management",
    "aquaculture",
    "coral reef ecology",
    "plankton classification",
    "whale detection",
    "underwater communication",
    "acoustic communication",
    "sonar target recognition",
    "seismic inversion",
]


# 方法类型标签及其对应关键词。
METHOD_TAGS = {
    "Data-Assimilation": ["data assimilation", "state estimation", "ocean reanalysis"],
    "PINN": ["physics-informed", "physics informed", "PINN", "physics-constrained"],
    "Koopman": ["Koopman"],
    "Neural-Operator": ["Fourier neural operator", "FNO", "neural operator", "CGKN", "operator learning"],
    "GNN": ["graph neural network", "GNN", "graph network", "graph convolution"],
    "Transformer": ["transformer", "self-attention"],
    "LSTM": ["LSTM", "long short-term"],
    "U-Net": ["U-Net", "encoder-decoder"],
    "EnKF": ["Kalman filter", "ensemble Kalman", "EnKF", "ESMDA"],
    "4D-Var": ["4D-Var", "4DVar", "variational data assimilation", "variational assimilation"],
    "ESN": ["echo state", "reservoir computing", "echo-state"],
    "CVAE": ["variational autoencoder", "VAE", "CVAE"],
    "Surrogate": ["surrogate model", "emulator"],
    "Hybrid": ["hybrid model", "hybrid physics", "hybrid learning"],
}

# 应用场景标签及其对应关键词。
APPLICATION_TAGS = {
    "Global-Forecast": ["global ocean", "global forecast", "world ocean", "basin-scale"],
    "Regional-Forecast": ["regional ocean", "coastal ocean", "regional forecast", "subregional"],
    "Ocean-Forecast": ["ocean forecast", "ocean prediction", "ocean nowcast"],
    "Ocean-Modeling": ["ocean model", "ocean simulation", "ocean emulator"],
    "SST": ["sea surface temperature", "SST", "sea temperature"],
    "SSH": ["sea surface height", "SSH", "sea level"],
    "ENSO": ["ENSO", "El Nino", "La Nina", "El Niño", "Southern Oscillation"],
    "Deep-Ocean": ["deep ocean", "subsurface ocean", "abyssal", "deep-sea"],
    "Wave": ["ocean wave", "surface wave", "wave height", "wave forecast", "swell"],
    "Tidal": ["tidal", "ocean tide", "tidal harmonics"],
    "Submesoscale": ["submesoscale", "mesoscale", "ocean eddy"],
    "Carbon-Storage": ["ocean carbon storage", "ocean carbon sequestration", "blue carbon"],
    "Climate": ["climate prediction", "climate model", "coupled climate"],
    "Ocean-DA": ["data assimilation", "state estimation", "ocean reanalysis"],
}


# 用作评分加分而非硬过滤，避免漏掉 cs.CE、cs.AI 等交叉分类论文。
ARXIV_CATEGORIES: List[str] = [
    "physics.ao-ph",
    "cs.LG",
    "stat.ML",
    "math.DS",
    "cs.AI",
    "cs.CE",
]


VENUE_SOURCES = {
    "NeurIPS": ["NeurIPS", "Neural Information Processing Systems"],
    "ICML": ["ICML", "International Conference on Machine Learning"],
    "ICLR": ["ICLR", "International Conference on Learning Representations"],
    "KDD": ["KDD", "Knowledge Discovery and Data Mining"],
    "Nature": ["Nature", "Nature Climate Change", "Nature Geoscience"],
    "Science": ["Science"],
    "GRL": ["Geophysical Research Letters", "GRL"],
    "JGR": ["Journal of Geophysical Research", "JGR"],
    "Ocean-Modelling": ["Ocean Modelling"],
    "JC": ["Journal of Climate"],
}
