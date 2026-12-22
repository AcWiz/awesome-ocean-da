# -*- coding: utf-8 -*-
"""静态索引生成脚本的共享辅助函数。"""

from datetime import datetime


def get_last_updated_date(data: dict) -> str:
    """将 papers.json 的 ISO 时间转换为页面展示日期。"""
    value = str(data.get('last_updated', '')).strip()
    if not value:
        return "未知"

    try:
        return datetime.fromisoformat(value.replace('Z', '+00:00')).date().isoformat()
    except ValueError:
        return value[:10] or "未知"
