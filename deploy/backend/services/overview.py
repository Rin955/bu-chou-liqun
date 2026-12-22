# -*- coding: utf-8 -*-
"""概览接口：大屏顶部 KPI 卡片数据。"""

from data_store import store
from utils import gb, year_arg


def overview():
    """KPI：总人口、年增长率、人口最多国家、老龄化率等。"""
    y = year_arg(store.by_year)
    rows = store.by_year[y]
    total = sum(r["population"] for r in rows)

    # 与上年对比
    prev = store.by_year.get(y - 1)
    growth = None
    if prev:
        pt = sum(r["population"] for r in prev)
        growth = round((total - pt) / pt * 100, 3) if pt else None

    # 人口最多的国家
    top = max(rows, key=lambda r: r["population"])

    # 全球老龄化率
    over65 = sum(r["population"] * r["agingRate"] / 100 for r in rows)
    aging = round(over65 / total * 100, 2) if total else 0

    return {
        "year": y,
        "data": {
            "totalPopulation": gb(total),
            "totalPopulationRaw": round(total),
            "growthRate": growth,
            "countryCount": len(rows),
            "topCountry": {"name": store.label(top["country"]), "geoName": top["country"],
                           "population": gb(top["population"])},
            "agingRate": aging,
        },
    }
