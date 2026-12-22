# -*- coding: utf-8 -*-
"""主页与分类索引共用的论文分类规则。"""

from dataclasses import dataclass
import re
from typing import Iterable, Mapping, Sequence, Tuple


@dataclass(frozen=True)
class Category:
    key: str
    label: str
    description: str
    signals: Tuple[str, ...] = ()


TASK_CATEGORIES = (
    Category(
        "assimilation",
        "数据同化与状态重建",
        "观测融合、状态估计、插值重建与反问题",
    ),
    Category(
        "forecast",
        "海洋预报与模拟",
        "未来状态预测、代理模拟、参数化与数字孪生",
    ),
    Category(
        "assimilation-forecast",
        "同化与预报一体化",
        "同时覆盖状态估计与动力演化预测",
    ),
    Category(
        "foundations",
        "基础方法与综述",
        "通用方法、基准、可解释性及领域综述",
    ),
)


METHOD_CATEGORIES = (
    Category(
        "assimilation-methods",
        "数据同化算法",
        "4D-Var、EnKF、连续同化及可学习同化",
        (
            "data-assimilation", "4d-var", "4dvar", "4dvarnet", "enkf",
            "kalman-filter", "ensemble-kalman", "variational-assimilation",
            "continuous-data-assimilation", "bayesian-data-assimilation",
            "同化", "状态估计",
        ),
    ),
    Category(
        "physics-informed",
        "物理约束学习",
        "PINN、可微分物理与物理约束神经网络",
        (
            "pinn", "physics-informed", "physics-constrained",
            "differentiable-physics", "differentiable-solver", "neural-ode",
            "物理信息", "物理驱动", "物理约束",
        ),
    ),
    Category(
        "neural-operators",
        "神经算子",
        "FNO、PINO、DeepONet 与算子学习",
        (
            "neural-operator", "fourier-neural-operator", "fno", "pino",
            "deeponet", "operator-learning", "operator-discovery", "afno",
            "神经算子",
        ),
    ),
    Category(
        "graph-networks",
        "图神经网络",
        "GNN、图卷积与网格图代理模型",
        (
            "graph-neural-network", "graph-network", "gnn", "gcn", "gat",
            "graphsage", "graph-convolution", "graph-based", "图神经网络",
        ),
    ),
    Category(
        "sequence-models",
        "时序与注意力模型",
        "Transformer、Mamba、LSTM 与时空序列网络",
        (
            "transformer", "attention", "self-attention", "mamba", "lstm",
            "rnn", "gru", "gated-recurrent-unit", "bilstm", "tcn",
            "temporal-convolution", "temporal-convolutional-network", "time-series",
            "时序预测", "注意力",
        ),
    ),
    Category(
        "koopman-rom",
        "Koopman 与降阶模型",
        "Koopman、DMD、POD 与降阶动力系统",
        (
            "koopman", "dynamic-mode-decomposition", "dmd", "pod",
            "reduced-order", "rom", "svd", "reservoir-computing", "echo-state",
            "降阶",
        ),
    ),
    Category(
        "generative-probabilistic",
        "生成式与概率方法",
        "扩散模型、VAE、概率预报与不确定性量化",
        (
            "diffusion", "ddpm", "generative", "variational-autoencoder",
            "vae", "cvae", "gan", "probabilistic", "bayesian",
            "uncertainty-quantification", "ensemble-learning", "概率预报",
        ),
    ),
    Category(
        "convolutional-encoders",
        "卷积与编码器网络",
        "CNN、U-Net、自编码器与多尺度视觉网络",
        (
            "cnn", "convolutional-neural-network", "u-net", "unet",
            "encoder-decoder", "autoencoder", "vision-transformer", "siren",
            "卷积神经网络", "编码器", "自编码器",
        ),
    ),
    Category(
        "general-neural-learning",
        "通用神经网络与基础模型",
        "通用深度学习、MLP、基础模型与端到端学习",
        (
            "deep-learning", "machine-learning", "neural-network",
            "deep-neural-network", "multilayer-perceptron", "mlp", "fcnn",
            "foundation-model", "fine-tuning", "differentiable-programming",
            "深度学习", "机器学习", "神经网络", "基础模型", "多层感知器",
        ),
    ),
    Category(
        "other-methods",
        "其他数值与机器学习方法",
        "插值、核方法、聚类及未单列的数值学习方法",
    ),
)


APPLICATION_CATEGORIES = (
    Category(
        "sst",
        "海表温度与上层海洋",
        "SST、海洋热浪与上层海洋热状态",
        (
            "sst", "sea-surface-temperature", "sea-temperature",
            "upper-ocean-temperature", "marine-heatwave", "海表温度", "海温",
        ),
    ),
    Category(
        "ssh",
        "海表高度与海平面",
        "SSH、卫星高度计、海平面及 SWOT 应用",
        (
            "ssh", "sea-surface-height", "sea-surface-elevation", "sea-level",
            "altimetry", "altimeter", "swot", "海表高度", "海表面高度",
            "海平面", "卫星高度计",
        ),
    ),
    Category(
        "waves-tides",
        "海浪与潮汐",
        "海浪重建和预报、波高、潮汐与近岸工程",
        (
            "ocean-wave", "wave-height", "wave-forecast", "wave-prediction",
            "ocean-waves", "wave-forecasting", "wave-reconstruction",
            "significant-wave", "swell", "tidal", "tide", "海浪", "波浪",
            "潮汐",
        ),
    ),
    Category(
        "enso-climate",
        "ENSO 与气候变率",
        "ENSO、PDO、NAO 及海气耦合气候预测",
        (
            "enso", "el-nino", "la-nina", "nino", "pdo", "nao",
            "climate-prediction", "climate-forecast", "climate-variability",
            "ocean-atmosphere", "air-sea", "teleconnection", "气候预测",
            "海洋-大气耦合", "海气耦合",
        ),
    ),
    Category(
        "circulation-eddies",
        "环流、流场与涡旋",
        "海洋环流、流速、锋面、涡旋及多尺度动力过程",
        (
            "ocean-circulation", "current-velocity", "ocean-current", "eddy",
            "mesoscale", "submesoscale", "turbulence", "flow-estimation",
            "ocean-front", "upwelling", "quasi-geostrophic", "环流", "涡旋",
            "flow-reconstruction", "ocean-jet", "double-gyre", "geostrophic-current",
            "流场", "洋流", "地转流",
        ),
    ),
    Category(
        "regional-coastal",
        "区域海洋与近岸",
        "区域海洋、沿岸、边缘海及特定海盆应用",
        (
            "regional-ocean", "coastal", "subregional", "mediterranean",
            "baltic-sea", "gulf-of-mexico", "canary-current", "north-pacific",
            "tropical-pacific", "arctic-ocean", "近岸", "区域海洋",
        ),
    ),
    Category(
        "global-climate",
        "全球海洋与气候系统",
        "全球海洋模式、耦合气候与地球系统模拟",
        (
            "global-ocean", "global-forecast", "ocean-gcm", "climate-modeling",
            "climate-model", "coupled-model", "earth-system", "world-ocean",
            "全球海洋", "气候模拟",
        ),
    ),
    Category(
        "cryosphere-deep-ocean",
        "海冰与深海",
        "海冰、深海、次表层与深渊过程",
        (
            "sea-ice", "arctic", "deep-ocean", "deep-sea", "subsurface",
            "abyss", "stratified-ocean", "thermocline", "海冰", "深海",
            "次表层",
        ),
    ),
    Category(
        "biogeochemistry",
        "生物地球化学与环境",
        "碳循环、海洋生态、缺氧及污染物输运",
        (
            "biogeochemistry", "carbon-cycle", "carbon-storage", "ocean-color",
            "ocean-colour", "marine-ecosystem", "hypoxia", "dissolved-oxygen",
            "pollutant", "ecology", "生物地球化学", "碳循环", "海洋生态",
            "污染物",
        ),
    ),
    Category(
        "general-ocean",
        "通用海洋建模与观测",
        "未限定变量的海洋建模、观测、同化与预报任务",
        (
            "ocean", "oceanic", "ocean-modeling", "ocean-modelling",
            "ocean-forecasting", "ocean-data-assimilation", "ocean-sciences",
            "ocean-state", "marine-science", "海洋", "海洋建模", "海洋观测",
        ),
    ),
    Category(
        "atmosphere-weather",
        "大气与天气系统",
        "数值天气预报、大气科学及可迁移的地球系统任务",
        (
            "weather", "weather-prediction", "weather-forecasting",
            "numerical-weather-prediction", "nwp", "atmosphere", "atmospheric",
            "atmospheric-science", "meteorology", "sub-seasonal",
            "subseasonal", "天气", "天气预报", "大气", "气象",
        ),
    ),
    Category(
        "cross-domain",
        "跨领域动力系统与方法验证",
        "通用动力系统、反问题、控制及跨领域基准",
    ),
)


ASSIMILATION_SIGNALS = (
    "data-assimilation", "assimilation", "state-estimation", "state-reconstruction",
    "reconstruction", "interpolation", "gap-filling", "inpainting", "inverse-problem",
    "inverse-model", "initial-state", "filtering", "4dvar", "4d-var", "enkf",
    "kalman-filter", "ensemble-kalman", "同化", "状态估计", "状态重建", "插值", "反问题",
)

FORECAST_SIGNALS = (
    "forecast", "forecasting", "prediction", "predictive", "nowcast", "simulation",
    "emulator", "surrogate", "parameterization", "parameterisation", "ocean-modeling",
    "ocean-model", "climate-modeling", "digital-twin", "future-state", "预报", "预测",
    "模拟", "参数化", "数字孪生",
)


def normalize_for_matching(value: object) -> str:
    """统一大小写、空白、下划线和标点，保留中英文词元。"""
    normalized = str(value or "").strip().lower().replace("ñ", "n")
    return re.sub(r"[\W_]+", "-", normalized, flags=re.UNICODE).strip("-")


def _contains_signal(value: str, signal: str) -> bool:
    signal = normalize_for_matching(signal)
    if not value or not signal:
        return False
    if re.search(r"[\u3400-\u9fff]", signal):
        return signal in value
    return f"-{signal}-" in f"-{value}-"


def paper_values(
    paper: Mapping,
    fields: Sequence[str] = ("method_tags", "application_tags", "title", "abstract_preview"),
) -> Tuple[str, ...]:
    values = []
    for field in fields:
        value = paper.get(field, "")
        if isinstance(value, (list, tuple, set)):
            values.extend(normalize_for_matching(item) for item in value)
        else:
            values.append(normalize_for_matching(value))
    return tuple(value for value in values if value)


def has_any_signal(values: Sequence[str], signals: Iterable[str]) -> bool:
    return any(_contains_signal(value, signal) for value in values for signal in signals)


def _explicit_categories(
    paper: Mapping,
    field: str,
    categories: Sequence[Category],
) -> Tuple[Category, ...]:
    """Resolve reviewed category keys while preserving taxonomy display order."""
    value = paper.get(field, ())
    if isinstance(value, str):
        requested = {value}
    elif isinstance(value, (list, tuple, set)):
        requested = {str(item) for item in value}
    else:
        return ()
    return tuple(category for category in categories if category.key in requested)


def classify_task(paper: Mapping) -> Category:
    explicit = _explicit_categories(paper, "task", TASK_CATEGORIES)
    if explicit:
        return explicit[0]

    source_weights = (
        (("title",), 5),
        (("application_tags",), 3),
        (("method_tags",), 2),
        (("abstract_preview",), 1),
    )
    assimilation_score = 0
    forecast_score = 0
    for fields, weight in source_weights:
        values = paper_values(paper, fields)
        if has_any_signal(values, ASSIMILATION_SIGNALS):
            assimilation_score += weight
        if has_any_signal(values, FORECAST_SIGNALS):
            forecast_score += weight

    title_values = paper_values(paper, ("title",))
    title_has_assimilation = has_any_signal(title_values, ASSIMILATION_SIGNALS)
    title_has_forecast = has_any_signal(title_values, FORECAST_SIGNALS)
    if title_has_assimilation and title_has_forecast:
        key = "assimilation-forecast"
    elif min(assimilation_score, forecast_score) >= 5 and abs(assimilation_score - forecast_score) <= 1:
        key = "assimilation-forecast"
    elif assimilation_score > forecast_score:
        key = "assimilation"
    elif forecast_score > assimilation_score:
        key = "forecast"
    elif assimilation_score:
        key = "assimilation-forecast"
    else:
        key = "foundations"
    return next(category for category in TASK_CATEGORIES if category.key == key)


def classify_methods(paper: Mapping) -> Tuple[Category, ...]:
    explicit = _explicit_categories(paper, "method_categories", METHOD_CATEGORIES)
    if explicit:
        return explicit

    values = paper_values(paper, ("method_tags", "title"))
    specialized = tuple(
        category
        for category in METHOD_CATEGORIES[:-2]
        if has_any_signal(values, category.signals)
    )
    if specialized:
        return specialized
    general = METHOD_CATEGORIES[-2]
    if has_any_signal(values, general.signals):
        return (general,)
    return (METHOD_CATEGORIES[-1],)


def classify_applications(paper: Mapping) -> Tuple[Category, ...]:
    explicit = _explicit_categories(
        paper,
        "application_categories",
        APPLICATION_CATEGORIES,
    )
    if explicit:
        return explicit

    values = paper_values(
        paper,
        ("application_tags", "title", "abstract_preview"),
    )
    specialized = tuple(
        category
        for category in APPLICATION_CATEGORIES[:-3]
        if has_any_signal(values, category.signals)
    )
    if specialized:
        return specialized
    broad = tuple(
        category
        for category in APPLICATION_CATEGORIES[-3:-1]
        if has_any_signal(values, category.signals)
    )
    return broad or (APPLICATION_CATEGORIES[-1],)
