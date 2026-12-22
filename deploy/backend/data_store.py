# -*- coding: utf-8 -*-
"""数据加载与内存索引层。

启动时一次性把 clean.json 读入内存，并建立两套索引：
- BY_YEAR:    {year: [record, ...]}      按年查询（趋势、Top、地图等）
- BY_COUNTRY: {country: {year: record}}  按国家查询（ARIMA 预测取中国序列）

其余模块通过 `store` 单例访问，避免重复读文件、重复建索引。
"""

import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.normpath(os.path.join(BASE, "..", "build", "data", "clean.json"))

# 比率类排行（劳动力 / 老龄化 / 1 岁以下）的最低人口门槛。
# 摩纳哥只有 3.7 万人却老龄化 35.98%，这类微型国家会把榜单占满，
# 且比率年际波动极大，没有可比性，统一排除在外。
MIN_POP_FOR_RATE = 5e5


class _DataStore:
    """持有清洗后的数据与索引。进程生命周期内只加载一次。"""

    def __init__(self):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)

        self.years = raw["years"]
        self.countries = raw["countries"]          # [{name, nameCn, continent}]
        self.records = raw["records"]              # [{country, countryCn, continent, year, ...}]

        self.by_year = {}
        for r in self.records:
            self.by_year.setdefault(r["year"], []).append(r)

        self.by_country = {}
        for r in self.records:
            self.by_country.setdefault(r["country"], {})[r["year"]] = r

        # name -> 中文名（可能为 None）
        self.cn_name = {c["name"]: c["nameCn"] for c in self.countries}

    def label(self, name):
        """图表显示的标签：优先中文名，缺失则用英文原名。

        注意：地图 series 必须用英文 name 才能匹配 geo 形状，
        所以地图接口单独返回 geoName 字段。
        """
        return self.cn_name.get(name) or name


store = _DataStore()
