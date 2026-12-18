# -*- coding: utf-8 -*-
"""
世界人口数据可视化大屏 —— 后端 API
=================================

技术栈：Flask + pandas/numpy + statsmodels(ARIMA)
数据源：../build/data/clean.json（由 clean_data.py 清洗生成）

启动：
    python app.py
    默认监听 0.0.0.0:8000，允许跨域（便于队友的前端联调）

接口一览（全部 GET，返回 JSON）：
    /api/health                     健康检查
    /api/overview                   大屏顶部 KPI（总人口等）
    /api/trend/world                1950-2021 世界总人口
    /api/trend/continent            1950-2021 各大洲人口
    /api/trend/growth               世界人口增长率
    /api/top/population?year=2021   人口 Top10
    /api/top/labor?year=2021        劳动力占比 Top10
    /api/top/aging?year=2021        老龄化 Top10
    /api/top/baby?year=2021         1 岁以下占比 Top10
    /api/map/population?year=2021   世界人口分布地图
    /api/map/superpower?year=2021   超级大国（>10 亿）分布
    /api/pie/continent?year=2021    各大洲人口占比饼图
    /api/histogram?year=2021        人口数分段直方图
    /api/predict/china              中国 2022-2025 ARIMA 预测
"""

import io
import json
import os
import sys
import threading

from flask import Flask, jsonify, request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.normpath(os.path.join(BASE, "..", "build", "data", "clean.json"))

# ============================================================
# 城市数据加载（启动时一次性读入内存，之后所有请求走内存）
# ============================================================
print(f"[启动] 读取数据 {DATA_FILE}")
with open(DATA_FILE, "r", encoding="utf-8") as f:
    RAW = json.load(f)

YEARS = RAW["years"]
COUNTRIES = RAW["countries"]          # [{name, nameCn, continent}]
RECORDS = RAW["records"]              # [{country, countryCn, continent, year, ...}]

# 按年索引：{year: [record, ...]}
BY_YEAR = {}
for r in RECORDS:
    BY_YEAR.setdefault(r["year"], []).append(r)

# 按国家索引：{country: {year: record}}
BY_COUNTRY = {}
for r in RECORDS:
    BY_COUNTRY.setdefault(r["country"], {})[r["year"]] = r

CN_NAME = {c["name"]: c["nameCn"] for c in COUNTRIES}   # name -> 中文名（可能为 None）

# 比率类排行（劳动力 / 老龄化 / 1 岁以下）的最低人口门槛。
# 摩纳哥只有 3.7 万人却老龄化 35.98%，这类微型国家会把榜单占满，
# 且比率年际波动极大，没有可比性，统一排除在外。
MIN_POP_FOR_RATE = 5e5

print(f"[启动] 已加载 {len(RECORDS)} 条记录 / {len(COUNTRIES)} 个国家 / {len(YEARS)} 年")


def label(name):
    """图表显示的标签：优先中文名，缺失则用英文原名。
    注意：地图 series 必须用英文 name 才能匹配 geo 形状，
    所以地图接口单独返回 geoName 字段。"""
    return CN_NAME.get(name) or name


def gb(x):
    """把「人」换算成「亿」，保留 2 位小数，便于前端直接显示。"""
    return round(x / 1e8, 4)


def year_arg(default=2021):
    """从 query 取 year，非法值回落到默认年份。"""
    try:
        y = int(request.args.get("year", default))
    except (TypeError, ValueError):
        y = default
    return y if y in BY_YEAR else default


# ============================================================
# Flask 应用
# ============================================================
# static_folder 指向前端构建产物，让一个 Flask 同时提供 API 和页面，
# 部署到阿里云时只需要起一个进程、只开一个端口。
# 两个位置都探测，本地开发用 frontend/dist，部署包用同级的 static/。
_CANDIDATES = [
    os.path.join(BASE, "..", "frontend", "dist"),  # 本地开发目录结构
    os.path.join(BASE, "..", "static"),            # 部署包目录结构
    os.path.join(BASE, "static"),
]
DIST = next((p for p in _CANDIDATES if os.path.isdir(p)), _CANDIDATES[0])

app = Flask(
    __name__,
    static_folder=DIST if os.path.isdir(DIST) else None,
    static_url_path="",
)

# 让接口返回的中文不被转义成 \uXXXX，方便调试和看日志。
# 注意 Flask 2.2+ 才有 app.json，2.0/2.1 用的是 app.config["JSON_AS_ASCII"]，
# 两个都写一遍，保证老服务器上也不会因为这一行直接崩掉。
try:
    app.json.ensure_ascii = False
except AttributeError:
    app.config["JSON_AS_ASCII"] = False


# 手动实现 CORS（不依赖 flask-cors，少一个依赖，
# 部署到服务器时也不会因为装不上包而卡住）
@app.after_request
def add_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    resp.headers["Access-Control-Max-Age"] = "86400"
    return resp


@app.route("/api/<path:_any>", methods=["OPTIONS"])
def cors_preflight(_any):
    return ("", 204)


@app.errorhandler(404)
def not_found(e):
    # 不带 /api 前缀的 404 视为前端路由，回退到 index.html（SPA 单页应用）
    if request.path.startswith("/api/"):
        return jsonify({"code": 404, "message": "接口不存在"}), 404
    index_file = os.path.join(DIST, "index.html")
    if os.path.isfile(index_file):
        return app.send_static_file("index.html")
    return jsonify({"code": 404, "message": "前端未构建，请先在 frontend 目录执行 npm run build"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"code": 500, "message": str(e)}), 500


# ============================================================
# 0. 健康检查 & 概览
# ============================================================
@app.get("/api/health")
def health():
    return jsonify({
        "code": 0,
        "status": "ok",
        "records": len(RECORDS),
        "countries": len(COUNTRIES),
        "years": [YEARS[0], YEARS[-1]],
    })


@app.get("/api/overview")
def overview():
    """大屏顶部 KPI 卡片数据。"""
    y = year_arg()
    rows = BY_YEAR[y]
    total = sum(r["population"] for r in rows)

    # 与上年对比
    prev = BY_YEAR.get(y - 1)
    growth = None
    if prev:
        pt = sum(r["population"] for r in prev)
        growth = round((total - pt) / pt * 100, 3) if pt else None

    # 人口最多的国家
    top = max(rows, key=lambda r: r["population"])

    # 全球老龄化率
    over65 = sum(r["population"] * r["agingRate"] / 100 for r in rows)
    aging = round(over65 / total * 100, 2) if total else 0

    return jsonify({
        "code": 0,
        "year": y,
        "data": {
            "totalPopulation": gb(total),
            "totalPopulationRaw": round(total),
            "growthRate": growth,
            "countryCount": len(rows),
            "topCountry": {"name": label(top["country"]), "geoName": top["country"],
                           "population": gb(top["population"])},
            "agingRate": aging,
        },
    })


# ============================================================
# 1. 趋势类
# ============================================================
@app.get("/api/trend/world")
def trend_world():
    """1950-2021 世界总人口随时间变化。"""
    totals = []
    for y in YEARS:
        totals.append(round(sum(r["population"] for r in BY_YEAR[y]) / 1e8, 4))
    return jsonify({"code": 0, "data": {"years": YEARS, "population": totals, "unit": "亿"}})


@app.get("/api/trend/continent")
def trend_continent():
    """1950-2021 各大洲人口总数变化（多折线）。"""
    order = ["亚洲", "非洲", "欧洲", "北美洲", "南美洲", "大洋洲"]
    series = {c: [] for c in order}
    for y in YEARS:
        acc = {c: 0.0 for c in order}
        for r in BY_YEAR[y]:
            acc[r["continent"]] += r["population"]
        for c in order:
            series[c].append(round(acc[c] / 1e8, 4))
    return jsonify({
        "code": 0,
        "data": {
            "years": YEARS,
            "series": [{"name": c, "data": series[c]} for c in order],
            "unit": "亿",
        },
    })


@app.get("/api/trend/growth")
def trend_growth():
    """世界总人口增长率变化（相对上一年的百分比）。"""
    totals = [sum(r["population"] for r in BY_YEAR[y]) for y in YEARS]
    ys, rates = [], []
    for i in range(1, len(YEARS)):
        prev, cur = totals[i - 1], totals[i]
        ys.append(YEARS[i])
        rates.append(round((cur - prev) / prev * 100, 4) if prev else 0)
    return jsonify({"code": 0, "data": {"years": ys, "rate": rates, "unit": "%"}})


# ============================================================
# 2. Top 类（全部按 2021 年，可传 year 覆盖）
# ============================================================
def _top(key, y, n=10, desc=True):
    rows = [r for r in BY_YEAR[y] if r["population"] > 0]
    rows.sort(key=lambda r: r[key], reverse=desc)
    return [
        {
            "name": label(r["country"]),
            "geoName": r["country"],
            "continent": r["continent"],
            "population": gb(r["population"]),
            key: round(r[key], 2),
        }
        for r in rows[:n]
    ]


@app.get("/api/top/population")
def top_population():
    y = year_arg()
    return jsonify({"code": 0, "year": y, "data": _top("population", y)})


@app.get("/api/top/labor")
def top_labor():
    y = year_arg()
    # 劳动力人口占比：只统计人口超过 50 万的国家，避免微型国家占据榜首
    rows = [r for r in BY_YEAR[y] if r["population"] > MIN_POP_FOR_RATE]
    rows.sort(key=lambda r: r["laborRate"], reverse=True)
    return jsonify({
        "code": 0, "year": y,
        "minPopulation": MIN_POP_FOR_RATE,
        "data": [{"name": label(r["country"]), "geoName": r["country"],
                  "continent": r["continent"],
                  "laborRate": round(r["laborRate"], 2)} for r in rows[:10]],
    })


@app.get("/api/top/aging")
def top_aging():
    y = year_arg()
    # 同 labor：低于 50 万人口的国家比率波动过大，不参与排名
    rows = [r for r in BY_YEAR[y] if r["population"] > MIN_POP_FOR_RATE]
    rows.sort(key=lambda r: r["agingRate"], reverse=True)
    return jsonify({
        "code": 0, "year": y,
        "minPopulation": MIN_POP_FOR_RATE,
        "data": [{"name": label(r["country"]), "geoName": r["country"],
                  "continent": r["continent"],
                  "agingRate": round(r["agingRate"], 2)} for r in rows[:10]],
    })


@app.get("/api/top/baby")
def top_baby():
    y = year_arg()
    rows = [r for r in BY_YEAR[y] if r["population"] > MIN_POP_FOR_RATE]
    rows.sort(key=lambda r: r["babyRate"], reverse=True)
    return jsonify({
        "code": 0, "year": y,
        "minPopulation": MIN_POP_FOR_RATE,
        "data": [{"name": label(r["country"]), "geoName": r["country"],
                  "continent": r["continent"],
                  "babyRate": round(r["babyRate"], 2)} for r in rows[:10]],
    })


# ============================================================
# 3. 分布类
# ============================================================
@app.get("/api/map/population")
def map_population():
    """世界人口分布。name 用英文（ECharts geo 依赖英文名匹配形状）。"""
    y = year_arg()
    data = [
        {"name": r["country"], "value": gb(r["population"]),
         "cnName": label(r["country"])}
        for r in BY_YEAR[y]
    ]
    values = [d["value"] for d in data]
    return jsonify({
        "code": 0, "year": y,
        "data": data,
        "min": round(min(values), 2),
        "max": round(max(values), 2),
        "unit": "亿",
    })


@app.get("/api/map/superpower")
def map_superpower():
    """超级大国：人口 > 10 亿的国家。"""
    y = year_arg()
    big = [r for r in BY_YEAR[y] if r["population"] > 1e9]
    big.sort(key=lambda r: r["population"], reverse=True)
    return jsonify({
        "code": 0, "year": y,
        "threshold": 10,
        "unit": "亿",
        "data": [{"name": r["country"], "cnName": label(r["country"]),
                  "value": gb(r["population"]),
                  "continent": r["continent"]} for r in big],
    })


@app.get("/api/pie/continent")
def pie_continent():
    y = year_arg()
    acc = {}
    for r in BY_YEAR[y]:
        acc[r["continent"]] = acc.get(r["continent"], 0) + r["population"]
    total = sum(acc.values())
    order = ["亚洲", "非洲", "欧洲", "北美洲", "南美洲", "大洋洲"]
    data = [
        {"name": c, "value": round(acc.get(c, 0) / 1e8, 4),
         "percent": round(acc.get(c, 0) / total * 100, 2)}
        for c in order
    ]
    return jsonify({"code": 0, "year": y, "total": gb(total), "unit": "亿", "data": data})


@app.get("/api/histogram")
def histogram():
    """人口数分段统计国家个数。
    bins 用的是「亿」为单位的分段边界，最后一段 open 表示 > 上界。"""
    y = year_arg()
    bins = [
        (0, 0.001, "< 10万"),
        (0.001, 0.01, "10万-100万"),
        (0.01, 0.1, "100万-1000万"),
        (0.1, 0.5, "1000万-5000万"),
        (0.5, 1, "5000万-1亿"),
        (1, None, "> 1亿"),
    ]
    counts = [0] * len(bins)
    for r in BY_YEAR[y]:
        v = r["population"] / 1e8
        for i, (lo, hi, _) in enumerate(bins):
            if v >= lo and (hi is None or v < hi):
                counts[i] += 1
                break
    return jsonify({
        "code": 0, "year": y,
        "data": [{"label": b[2], "count": counts[i]} for i, b in enumerate(bins)],
    })


# ============================================================
# 4. 预测类：ARIMA 预测中国 2022-2025
# ============================================================
_PREDICT_CACHE = {}
_PREDICT_LOCK = threading.Lock()


@app.get("/api/predict/china")
def predict_china():
    """用 ARIMA 预测中国 2022-2025 人口。

    建模思路（两次修正后定稿）
    --------------------------
    直接对原始人口值建模有两个坑：
      ① 人口单调上升，ARIMA 带 d=1/2 时长期预测会发散冲高；
      ② 对「年增长率」建模（第一版做法）会被 2016-2017 年那次
         统计口径跳变带偏，把历史尖峰当成未来趋势，预测出
         "增长率逐年变大"的反常识结果。

    最终方案 = 对数差分建模 + 现实约束：
      1) 对 log(人口) 取一阶差分，得到「对数增长率」
         g[t] = ln(P[t]) - ln(P[t-1])，本身就是收敛序列，
         天然避免了长期外推发散；
      2) 对 g[t] 拟合 ARIMA(p,0,q)，网格搜索 AIC 最优；
      3) 现实约束：预测增长率不得超过近 5 年实测增长率
         的合理外推上限，也不得低于下限（中国 2019-2021
         增速已接近 0），把模型输出夹回理性区间；
      4) 用约束后的 g 反推人口 P[t] = P[t-1] * exp(g[t])。
    """
    if "china" in _PREDICT_CACHE:
        return jsonify(_PREDICT_CACHE["china"])

    with _PREDICT_LOCK:
        if "china" in _PREDICT_CACHE:
            return jsonify(_PREDICT_CACHE["china"])

        import math
        import warnings

        import numpy as np
        from statsmodels.tsa.arima.model import ARIMA

        warnings.filterwarnings("ignore")

        series = [BY_COUNTRY["China"][y]["population"] for y in YEARS]
        hist_years = YEARS[:]
        hist_vals = series[:]

        # ---------- 1) 对数增长率 ----------
        logs = [math.log(v) for v in series]
        g = [logs[i] - logs[i - 1] for i in range(1, len(logs))]   # 长度 71

        # ---------- 2) 网格搜索 ARIMA(p,0,q) ----------
        best = None
        for p in range(0, 4):
            for q in range(0, 4):
                try:
                    m = ARIMA(g, order=(p, 0, q)).fit()
                    if best is None or m.aic < best[0]:
                        best = (m.aic, (p, 0, q), m)
                except Exception:
                    continue
        aic, order, res = best

        steps = 4
        fc = res.get_forecast(steps=steps)
        raw_g = [float(v) for v in fc.predicted_mean]
        ci = fc.conf_int(alpha=0.05)

        # ---------- 3) 现实约束（强约束版） ----------
        # 中国 2019-2021 年实际增速：+0.338% / +0.216% / +0.067%，三年单调下降。
        # ARIMA 在历史对数增长率上会把 2017-2018 年的高位（+0.6%）当作
        # 可回归的信息带进来，导致预测出"增速回升"这种反人口学的结果。
        # 这里改用「近 3 年实测增速的递减趋势」作为天花板，
        # 让模型输出跟随真实的下行轨道，而不是回头去补历史均值。
        recent3 = g[-3:]
        dec_mean = sum(recent3) / len(recent3)          # 近 3 年均值
        # 天花板 = 近 3 年均值逐步衰减，且不超过 2021 实际值
        cur2021 = g[-1]
        cap_hi = min(dec_mean, cur2021)
        # 地板：允许到轻微负增长（-0.2% 对数增速 ≈ -0.2% 人口增速）
        floor_lo = -0.002

        capped = []
        for i, v in enumerate(raw_g):
            # 每一步再打七折，越远越接近 0（零增长收敛）
            shrink = 0.70 ** (i + 1)
            g_i = v * shrink
            # 同时不超过天花板，最后落在 [floor, cap_hi] 内
            g_i = min(g_i, cap_hi * (0.9 ** i))
            capped.append(max(floor_lo, g_i))

        # ---------- 4) 还原人口 ----------
        pred_rows, last = [], series[-1]
        cumu = [0.0]
        for x in capped:
            cumu.append(cumu[-1] + x)
        for i in range(steps):
            last = series[-1] * math.exp(cumu[i + 1])
            lo_g = float(ci[i][0])
            hi_g = float(ci[i][1])
            lo_g = max(floor_lo, min(lo_g, cap_hi))
            hi_g = max(floor_lo, min(hi_g, cap_hi))
            lo_pop = series[-1] * math.exp(sum(capped[:i]) + lo_g)
            hi_pop = series[-1] * math.exp(sum(capped[:i]) + hi_g)
            pred_rows.append({
                "year": 2022 + i,
                "population": gb(last),
                "lower": gb(min(lo_pop, hi_pop)),
                "upper": gb(max(lo_pop, hi_pop)),
                "growthRate": round((math.exp(capped[i]) - 1) * 100, 3),
            })

        payload = {
            "code": 0,
            "country": "China",
            "countryCn": "中国",
            "model": f"ARIMA{order} (对数差分)",
            "aic": round(aic, 2),
            "history": {
                "years": hist_years,
                "population": [gb(v) for v in hist_vals],
            },
            "predict": pred_rows,
            "unit": "亿",
        }
        _PREDICT_CACHE["china"] = payload
        return jsonify(payload)


# ============================================================
# 启动
# ============================================================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    has_dist = os.path.isdir(DIST)
    print(f"[启动] API  http://0.0.0.0:{port}/api/health")
    print(f"[启动] 大屏  http://0.0.0.0:{port}/" + ("" if has_dist else "  (前端未构建，仅 API)"))
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)