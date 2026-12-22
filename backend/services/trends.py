# -*- coding: utf-8 -*-
"""趋势类接口：世界/大洲人口随时间变化、增长率。"""

from data_store import store
from utils import gb, year_arg


def world_trend():
    """1950-2021 世界总人口随时间变化。"""
    totals = []
    for y in store.years:
        totals.append(round(sum(r["population"] for r in store.by_year[y]) / 1e8, 4))
    return {"years": store.years, "population": totals, "unit": "亿"}


def continent_trend():
    """1950-2021 各大洲人口总数变化（多折线）。"""
    order = ["亚洲", "非洲", "欧洲", "北美洲", "南美洲", "大洋洲"]
    series = {c: [] for c in order}
    for y in store.years:
        acc = {c: 0.0 for c in order}
        for r in store.by_year[y]:
            acc[r["continent"]] += r["population"]
        for c in order:
            series[c].append(round(acc[c] / 1e8, 4))
    return {
        "years": store.years,
        "series": [{"name": c, "data": series[c]} for c in order],
        "unit": "亿",
    }


def growth():
    """世界总人口增长率变化（相对上一年的百分比）。"""
    totals = [sum(r["population"] for r in store.by_year[y]) for y in store.years]
    ys, rates = [], []
    for i in range(1, len(store.years)):
        prev, cur = totals[i - 1], totals[i]
        ys.append(store.years[i])
        rates.append(round((cur - prev) / prev * 100, 4) if prev else 0)
    return {"years": ys, "rate": rates, "unit": "%"}
