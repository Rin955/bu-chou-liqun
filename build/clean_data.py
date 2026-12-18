# -*- coding: utf-8 -*-
r"""
世界人口数据清洗脚本
====================

输入
----
E:\echarts支持的国家名称.csv   GBK 编码，英文名 -> 中文名（177 条）
E:\population.csv              UTF-8 BOM，18072 行 x 24 列，1950-2021

输出
----
data/clean.json        清洗后的完整数据集（前端/后端都从这里取数）

处理规则
--------
1. 剔除 18 个聚合项（World / Asia (UN) / High-income countries 等非国家条目）
2. 12 个别名映射到 ECharts 地图用的名称（United States -> United States of America 等）
3. 每个国家归属一个大洲，用于「各大洲人口总数」的计算
4. 计算 65 岁以上人口 = 总人口 - 15~64 岁 - 15 岁以下
   （原数据没有 65+ 字段，这是唯一的推导方式，已在联调中验证结果合理）
5. 保留原始对照表中的所有中文名，包括 "斐"（原表如此，不擅自修正）
"""

import csv
import io
import json
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.abspath(__file__))
SRC_COUNTRY = r"E:\echarts支持的国家名称.csv"
SRC_POP = r"E:\population.csv"
OUT_DIR = os.path.join(BASE, "data")
OUT_FILE = os.path.join(OUT_DIR, "clean.json")

# ============================================================
# 1. 聚合项：不是国家，必须剔除
# ============================================================
AGGREGATES = {
    "World",
    "Africa (UN)",
    "Asia (UN)",
    "Europe (UN)",
    "Oceania (UN)",
    "Northern America (UN)",
    "Latin America and the Caribbean (UN)",
    "Less developed regions",
    "Less developed regions, excluding China",
    "Less developed regions, excluding least developed countries",
    "More developed regions",
    "High-income countries",
    "Low-income countries",
    "Lower-middle-income countries",
    "Upper-middle-income countries",
    "Least developed countries",
    "Land-locked developing countries (LLDC)",
    "Small island developing states (SIDS)",
}

# ============================================================
# 2. 别名映射：数据里的写法 -> ECharts 地图/对照表中的写法
#    只映射「同一个国家、不同叫法」的情况
# ============================================================
ALIAS = {
    "United States": "United States of America",
    "Czechia": "Czech Republic",
    "Serbia": "Republic of Serbia",
    "Congo": "Republic of the Congo",
    "Democratic Republic of Congo": "Democratic Republic of the Congo",
    "Tanzania": "United Republic of Tanzania",
    "Cote d'Ivoire": "Ivory Coast",
    "North Macedonia": "Macedonia",
    "Timor": "East Timor",
    "Bahamas": "The Bahamas",
    "Guinea-Bissau": "Guinea Bissau",
    "Eswatini": "Swaziland",
}

# ============================================================
# 3. 大洲归属
#    数据里的每个国家/地区都必须落在一个大洲里，
#    否则「各大洲人口总数」会少算。
# ============================================================
CONTINENTS = {
    "亚洲": [
        "Afghanistan", "Armenia", "Azerbaijan", "Bahrain", "Bangladesh", "Bhutan",
        "Brunei", "Cambodia", "China", "Cyprus", "Georgia", "India", "Indonesia",
        "Iran", "Iraq", "Israel", "Japan", "Jordan", "Kazakhstan", "Kuwait",
        "Kyrgyzstan", "Laos", "Lebanon", "Malaysia", "Maldives", "Mongolia",
        "Myanmar", "Nepal", "North Korea", "Oman", "Pakistan", "Palestine",
        "Philippines", "Qatar", "Saudi Arabia", "Singapore", "South Korea",
        "Sri Lanka", "Syria", "Taiwan", "Tajikistan", "Thailand", "Timor",
        "Turkey", "Turkmenistan", "United Arab Emirates", "Uzbekistan",
        "Vietnam", "Yemen",
    ],
    "欧洲": [
        "Albania", "Andorra", "Austria", "Belarus", "Belgium",
        "Bosnia and Herzegovina", "Bulgaria", "Croatia", "Czechia", "Denmark",
        "Estonia", "Faeroe Islands", "Finland", "France", "Germany", "Gibraltar",
        "Greece", "Guernsey", "Hungary", "Iceland", "Ireland", "Isle of Man",
        "Italy", "Jersey", "Kosovo", "Latvia", "Liechtenstein", "Lithuania",
        "Luxembourg", "Malta", "Moldova", "Monaco", "Montenegro", "Netherlands",
        "North Macedonia", "Norway", "Poland", "Portugal", "Romania", "Russia",
        "San Marino", "Serbia", "Slovakia", "Slovenia", "Spain", "Sweden",
        "Switzerland", "Ukraine", "United Kingdom",
    ],
    "非洲": [
        "Algeria", "Angola", "Benin", "Botswana", "Burkina Faso", "Burundi",
        "Cameroon", "Cape Verde", "Central African Republic", "Chad", "Comoros",
        "Congo", "Cote d'Ivoire", "Democratic Republic of Congo", "Djibouti",
        "Egypt", "Equatorial Guinea", "Eritrea", "Eswatini", "Ethiopia", "Gabon",
        "Gambia", "Ghana", "Guinea", "Guinea-Bissau", "Kenya", "Lesotho",
        "Liberia", "Libya", "Madagascar", "Malawi", "Mali", "Mauritania",
        "Mauritius", "Mayotte", "Morocco", "Mozambique", "Namibia", "Niger",
        "Nigeria", "Reunion", "Rwanda", "Saint Helena", "Sao Tome and Principe",
        "Senegal", "Seychelles", "Sierra Leone", "Somalia", "South Africa",
        "South Sudan", "Sudan", "Tanzania", "Togo", "Tunisia", "Uganda",
        "Western Sahara", "Zambia", "Zimbabwe",
    ],
    "北美洲": [
        "Anguilla", "Antigua and Barbuda", "Aruba", "Bahamas", "Barbados",
        "Belize", "Bermuda", "Bonaire Sint Eustatius and Saba",
        "British Virgin Islands", "Canada", "Cayman Islands", "Costa Rica",
        "Cuba", "Curacao", "Dominica", "Dominican Republic", "El Salvador",
        "Greenland", "Grenada", "Guadeloupe", "Guatemala", "Haiti", "Honduras",
        "Jamaica", "Martinique", "Mexico", "Montserrat", "Nicaragua", "Panama",
        "Puerto Rico", "Saint Barthelemy", "Saint Kitts and Nevis",
        "Saint Lucia", "Saint Martin (French part)", "Saint Pierre and Miquelon",
        "Saint Vincent and the Grenadines", "Sint Maarten (Dutch part)",
        "Trinidad and Tobago", "Turks and Caicos Islands", "United States",
        "United States Virgin Islands",
    ],
    "南美洲": [
        "Argentina", "Bolivia", "Brazil", "Chile", "Colombia", "Ecuador",
        "Falkland Islands", "French Guiana", "Guyana", "Paraguay", "Peru",
        "Suriname", "Uruguay", "Venezuela",
    ],
    "大洋洲": [
        "American Samoa", "Australia", "Cook Islands", "Fiji", "French Polynesia",
        "Guam", "Kiribati", "Marshall Islands", "Micronesia (country)", "Nauru",
        "New Caledonia", "New Zealand", "Niue", "Northern Mariana Islands",
        "Palau", "Papua New Guinea", "Samoa", "Solomon Islands", "Tokelau",
        "Tonga", "Tuvalu", "Vanuatu", "Wallis and Futuna",
    ],
}

COUNTRY_TO_CONTINENT = {}
for continent, names in CONTINENTS.items():
    for n in names:
        if n in COUNTRY_TO_CONTINENT:
            raise ValueError(f"国家重复归属大洲: {n}")
        COUNTRY_TO_CONTINENT[n] = continent


# ============================================================
# 2. 属地 / 海外领地：不是主权国家，且 ECharts 地图上没有对应
#    地图形状（无法在中地图上定位），按「数据真实但不含空白」
#    的原则一并剔除。主权国家（新加坡、马耳他、马尔代夫等）
#    虽然对照表缺失，但保留原名参与统计。
# ============================================================
TERRITORIES = {
    # 美洲属地
    "American Samoa", "Anguilla", "Aruba", "Bermuda", "British Virgin Islands",
    "Cayman Islands", "Curacao", "Guadeloupe", "Martinique", "Montserrat",
    "Puerto Rico", "Saint Barthelemy", "Saint Martin (French part)",
    "Saint Pierre and Miquelon", "Sint Maarten (Dutch part)",
    "Turks and Caicos Islands", "United States Virgin Islands",
    "Bonaire Sint Eustatius and Saba", "Falkland Islands", "French Guiana",
    # 欧洲属地
    "Faeroe Islands", "Gibraltar", "Guernsey", "Isle of Man", "Jersey",
    # 非洲属地
    "Mayotte", "Reunion", "Saint Helena", "Western Sahara",
    # 大洋洲属地
    "Cook Islands", "French Polynesia", "Guam", "New Caledonia", "Niue",
    "Northern Mariana Islands", "Tokelau", "Wallis and Futuna",
}

# ============================================================
# 工具函数
# ============================================================
def to_num(x):
    """把 CSV 里的字符串转成数字，空值/非法值返回 None（而不是 0，避免拉低平均值）。"""
    if x is None:
        return None
    s = str(x).strip()
    if not s:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v


def main():
    # ---------- 读取对照表 ----------
    name_map = {}
    with open(SRC_COUNTRY, "r", encoding="gbk", newline="") as f:
        for row in csv.reader(f):
            if len(row) >= 2 and row[0].strip():
                name_map[row[0].strip()] = row[1].strip()

    print(f"[读取] 对照表 {len(name_map)} 条")

    # ---------- 读取人口数据 ----------
    with open(SRC_POP, "r", encoding="utf-8-sig", newline="") as f:
        raw_rows = list(csv.DictReader(f))

    print(f"[读取] 人口数据 {len(raw_rows)} 行")

    # ---------- 逐行处理 ----------
    records = []          # 清洗后的记录
    dropped = set()       # 被剔除的聚合项
    territory_dropped = set()  # 被剔除的属地
    unmapped = set()      # 未匹配到对照表的国家
    no_continent = set()  # 未归属大洲的国家

    for r in raw_rows:
        src_name = r["Country name"].strip()

        # 1) 剔除聚合项
        if src_name in AGGREGATES:
            dropped.add(src_name)
            continue

        # 1b) 剔除属地/海外领地
        if src_name in TERRITORIES:
            territory_dropped.add(src_name)
            continue

        # 2) 别名映射
        name = ALIAS.get(src_name, src_name)

        # 3) 中文名
        cn = name_map.get(name)
        if cn is None:
            unmapped.add(name)

        # 4) 大洲
        continent = COUNTRY_TO_CONTINENT.get(src_name)
        if continent is None:
            no_continent.add(src_name)

        # 5) 数值
        pop = to_num(r["Population"])
        if pop is None:
            continue  # 没有总人口的行无意义

        mid = to_num(r["Population aged 15 to 64 years"]) or 0.0
        u15 = to_num(r["Population of children under the age of 15"]) or 0.0
        u1 = to_num(r["Population of children under the age of 1"]) or 0.0
        lab = to_num(r["Population aged 15 to 64 years"]) or 0.0
        o60 = to_num(r["Population aged 60 to 69 years"]) or 0.0
        o70 = to_num(r["Population aged 70 to 79 years"]) or 0.0
        o80 = to_num(r["Population aged 80 to 89 years"]) or 0.0
        o90 = to_num(r["Population aged 90 to 99 years"]) or 0.0
        o100 = to_num(r["Population older than 100 years"]) or 0.0

        # 65+ 人口：总人口 - 15~64 - 15 以下
        over65 = max(pop - mid - u15, 0.0)

        records.append({
            "country": name,
            "countryCn": cn,
            "continent": continent,
            "year": int(r["Year"]),
            "population": round(pop, 2),
            # 衍生指标（比率，保留 6 位小数）
            "laborRate": round(lab / pop * 100, 6) if pop else 0.0,      # 劳动力人口占比 15-64
            "agingRate": round(over65 / pop * 100, 6) if pop else 0.0,   # 老龄化率 65+
            "babyRate": round(u1 / pop * 100, 6) if pop else 0.0,        # 1 岁以下占比
            # 60 岁以上人口（用于年龄结构金字塔）
            "over60": round(o60 + o70 + o80 + o90 + o100, 2),
        })

    print(f"[清洗] 保留 {len(records)} 条记录")
    print(f"[剔除] {len(dropped)} 个聚合项")
    print(f"[剔除] {len(territory_dropped)} 个属地/海外领地")

    # ---------- 校验 ----------
    countries = sorted({r["country"] for r in records})
    print(f"[结果] 国家/地区 {len(countries)} 个")

    if unmapped:
        print(f"\n[警告] {len(unmapped)} 个国家在对照表中找不到中文名：")
        for c in sorted(unmapped):
            print("   -", c)

    if no_continent:
        print(f"\n[警告] {len(no_continent)} 个国家未归属大洲：")
        for c in sorted(no_continent):
            print("   -", c)

    # 各大洲国家数
    from collections import Counter
    seen = {(x["country"], x["continent"]) for x in records}
    cc = Counter(cont for _, cont in seen)
    print("\n[大洲分布]")
    for k, v in sorted(cc.items(), key=lambda x: -x[1]):
        print(f"   {k}: {v} 个")

    # ---------- 输出 ----------
    os.makedirs(OUT_DIR, exist_ok=True)

    years = sorted({r["year"] for r in records})
    payload = {
        "meta": {
            "source": "population.csv",
            "yearRange": [years[0], years[-1]],
            "yearCount": len(years),
            "countryCount": len(countries),
            "recordCount": len(records),
            "droppedAggregates": sorted(dropped),
            "aliasApplied": ALIAS,
        },
        "years": years,
        "countries": [
            {
                "name": c,
                "nameCn": next(r["countryCn"] for r in records if r["country"] == c),
                "continent": next(r["continent"] for r in records if r["country"] == c),
            }
            for c in countries
        ],
        "records": records,
    }

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))

    size = os.path.getsize(OUT_FILE)
    print(f"\n[输出] {OUT_FILE}  ({size:,} 字节)")


if __name__ == "__main__":
    main()