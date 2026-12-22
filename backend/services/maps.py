# -*- coding: utf-8 -*-
"""分布类接口：地图、饼图、直方图。"""

from data_store import store
from utils import gb, year_arg


def map_population():
    """世界人口分布。name 用英文（ECharts geo 依赖英文名匹配形状）。"""
    y = year_arg(store.by_year)
    data = [
        {"name": r["country"], "value": gb(r["population"]),
         "cnName": store.label(r["country"])}
        for r in store.by_year[y]
    ]
    values = [d["value"] for d in data]
    return {
        "year": y,
        "data": data,
        "min": round(min(values), 2),
        "max": round(max(values), 2),
        "unit": "亿",
    }


def map_superpower():
    """超级大国：人口 > 10 亿的国家。"""
    y = year_arg(store.by_year)
    big = [r for r in store.by_year[y] if r["population"] > 1e9]
    big.sort(key=lambda r: r["population"], reverse=True)
    return {
        "year": y,
        "threshold": 10,
        "unit": "亿",
        "data": [{"name": r["country"], "cnName": store.label(r["country"]),
                  "value": gb(r["population"]), "continent": r["continent"]} for r in big],
    }


def pie_continent():
    y = year_arg(store.by_year)
    acc = {}
    for r in store.by_year[y]:
        acc[r["continent"]] = acc.get(r["continent"], 0) + r["population"]
    total = sum(acc.values())
    order = ["亚洲", "非洲", "欧洲", "北美洲", "南美洲", "大洋洲"]
    data = [
        {"name": c, "value": round(acc.get(c, 0) / 1e8, 4),
         "percent": round(acc.get(c, 0) / total * 100, 2)}
        for c in order
    ]
    return {"year": y, "total": gb(total), "unit": "亿", "data": data}


def histogram():
    """人口数分段统计国家个数。

    bins 用的是「亿」为单位的分段边界，最后一段 open 表示 > 上界。
    """
    y = year_arg(store.by_year)
    bins = [
        (0, 0.001, "< 10万"),
        (0.001, 0.01, "10万-100万"),
        (0.01, 0.1, "100万-1000万"),
        (0.1, 0.5, "1000万-5000万"),
        (0.5, 1, "5000万-1亿"),
        (1, None, "> 1亿"),
    ]
    counts = [0] * len(bins)
    for r in store.by_year[y]:
        v = r["population"] / 1e8
        for i, (lo, hi, _) in enumerate(bins):
            if v >= lo and (hi is None or v < hi):
                counts[i] += 1
                break
    return {
        "year": y,
        "data": [{"label": b[2], "count": counts[i]} for i, b in enumerate(bins)],
    }
