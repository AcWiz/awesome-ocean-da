# -*- coding: utf-8 -*-
"""共享的规范化函数"""

import re
from typing import Optional


def normalize_arxiv(arxiv: str) -> Optional[str]:
    """规范化 arXiv ID，移除无效字符，返回清理后的ID或None"""
    if not arxiv or arxiv in ['待补充', 'XXXXX', 'Not available', '', 'Not Available']:
        return None
    arxiv = str(arxiv).strip()
    arxiv = re.sub(r'^https?://arxiv\.org/(?:abs|pdf)/', '', arxiv)
    arxiv = re.sub(r'\.pdf$', '', arxiv)
    arxiv = arxiv.replace('_', '.')
    arxiv_clean = re.sub(r'v\d+$', '', arxiv, flags=re.IGNORECASE).strip('.')
    if re.match(r'^\d{2}\.\d{4,5}$', arxiv_clean):
        return arxiv_clean
    if re.match(r'^\d{4}\.\d{4,5}$', arxiv_clean):
        return arxiv_clean
    if re.match(r'^\d{2}\.\d{4,5}v\d+$', arxiv):
        return arxiv_clean
    if re.match(r'^\d{4}\.\d{4,5}v\d+$', arxiv):
        return arxiv_clean
    return None


def normalize_tag(tag: str) -> str:
    """规范化标签，统一空白、下划线、大小写和连字符。"""
    normalized = re.sub(r'[\s_]+', '-', str(tag).strip().lower())
    return re.sub(r'-+', '-', normalized).strip('-')


def normalize_venue(venue: str) -> str:
    """规范化发表平台/期刊名称"""
    if not venue or venue == '-':
        return ''
    return venue.strip()
