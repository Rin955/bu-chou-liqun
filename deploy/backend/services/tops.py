# -*- coding: utf-8 -*-
"""Top 类接口：人口总数、劳动力/老龄化/婴儿占比排行。

数据流：BY_YEAR[年] -> 过滤微型国家 -> 排序 -> 取前 10 -> 输出。
"""

from data_store import store, MIN_POP_FOR_RATE
from utils import gb, year_arg


def _top(key, y, n=10, desc=True):
    """通用排行：按 key 降序取前 n，人口为 0 的行排除。"""
    rows = [r for r in store.by_year[y] if r["population"] > 0]
    rows.sort(key=lambda r: r[key], reverse=desc)
    return [
        {
            "name": store.label(r["country"]),
            "geoName": r["country"],
            "continent": r["continent"],
            "population": gb(r["population"]),
            key: round(r[key], 2),
        }
        for r in rows[:n]
    ]


def _top_rate(key, y):
    """比率类排行：只统计人口超过 50 万的国家，避免微型国家占据榜首。"""
    rows = [r for r in store.by_year[y] if r["population"] > MIN_POP_FOR_RATE]
    rows.sort(key=lambda r: r[key], reverse=True)
    return [{"name": store.label(r["country"]), "geoName": r["country"],
             "continent": r["continent"], key: round(r[key], 2)} for r in rows[:10]]


def top_population():
    y = year_arg(store.by_year)
    return {"year": y, "data": _top("population", y)}


def top_labor():
    y = year_arg(store.by_year)
    return {"year": y, "minPopulation": MIN_POP_FOR_RATE, "data": _top_rate("laborRate", y)}


def top_aging():
    y = year_arg(store.by_year)
    return {"year": y, "minPopulation": MIN_POP_FOR_RATE, "data": _top_rate("agingRate", y)}


def top_baby():
    y = year_arg(store.by_year)
    return {"year": y, "minPopulation": MIN_POP_FOR_RATE, "data": _top_rate("babyRate", y)}


def top_structure():
    """合并接口：一次返回劳动力/老龄化/婴儿三组占比排行。

    前端「人口结构占比」切换图一次取数即可，避免三次请求。
    """
    y = year_arg(store.by_year)
    return {
        "year": y,
        "minPopulation": MIN_POP_FOR_RATE,
        "data": {
            "labor": _top_rate("laborRate", y),
            "aging": _top_rate("agingRate", y),
            "baby": _top_rate("babyRate", y),
        },
    }
