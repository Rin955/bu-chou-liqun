# -*- coding: utf-8 -*-
"""通用工具函数：单位换算、年份参数解析、图表标签。

这里的函数与业务无关，供 services/ 下的各模块复用。
"""

from flask import request


def gb(x):
    """把「人」换算成「亿」，保留 4 位小数，便于前端直接显示。"""
    return round(x / 1e8, 4)


def year_arg(by_year, default=2021):
    """从 query 取 year，非法值回落到默认年份。

    by_year: {year: [...]}，用于校验年份是否在数据范围内。
    """
    try:
        y = int(request.args.get("year", default))
    except (TypeError, ValueError):
        y = default
    return y if y in by_year else default
