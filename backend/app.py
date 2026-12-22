# -*- coding: utf-8 -*-
"""
世界人口数据可视化大屏 —— 后端 API（入口）
=============================================

技术栈：Flask + pandas/numpy + statsmodels(ARIMA)
数据源：../build/data/clean.json（由 clean_data.py 清洗生成）

分层结构（按数据流组织）：
    app.py                    本文件：Flask 入口 + 路由注册（薄薄一层）
    data_store.py             数据加载 + 内存索引（BY_YEAR / BY_COUNTRY / 中文名）
    utils.py                  通用工具（单位换算 / 年份参数解析）
    services/overview.py      KPI 概览
    services/trends.py        趋势类（世界 / 大洲 / 增长率）
    services/tops.py          Top 类（人口 / 劳动力 / 老龄化 / 婴儿 / 合并接口）
    services/maps.py          分布类（地图 / 饼图 / 直方图）
    services/predict.py       预测类（ARIMA）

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
    /api/top/structure?year=2021    人口结构占比（合并：劳动力+老龄化+婴儿）
    /api/map/population?year=2021   世界人口分布地图
    /api/map/superpower?year=2021   超级大国（>10 亿）分布
    /api/pie/continent?year=2021    各大洲人口占比饼图
    /api/histogram?year=2021        人口数分段直方图
    /api/predict/china              中国 2022-2025 ARIMA 预测
"""

import io
import os
import sys

from flask import Flask, jsonify, request

from data_store import store
from services import overview as overview_svc
from services import trends, tops, maps, predict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.abspath(__file__))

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
# 路由注册：每个接口一行，逻辑都在 services/ 里
# ============================================================

@app.get("/api/health")
def health():
    return jsonify({
        "code": 0,
        "status": "ok",
        "records": len(store.records),
        "countries": len(store.countries),
        "years": [store.years[0], store.years[-1]],
    })


@app.get("/api/overview")
def api_overview():
    return jsonify({"code": 0, **overview_svc.overview()})


@app.get("/api/trend/world")
def api_trend_world():
    return jsonify({"code": 0, "data": trends.world_trend()})


@app.get("/api/trend/continent")
def api_trend_continent():
    return jsonify({"code": 0, "data": trends.continent_trend()})


@app.get("/api/trend/growth")
def api_trend_growth():
    return jsonify({"code": 0, "data": trends.growth()})


@app.get("/api/top/population")
def api_top_population():
    return jsonify({"code": 0, **tops.top_population()})


@app.get("/api/top/labor")
def api_top_labor():
    return jsonify({"code": 0, **tops.top_labor()})


@app.get("/api/top/aging")
def api_top_aging():
    return jsonify({"code": 0, **tops.top_aging()})


@app.get("/api/top/baby")
def api_top_baby():
    return jsonify({"code": 0, **tops.top_baby()})


@app.get("/api/top/structure")
def api_top_structure():
    return jsonify({"code": 0, **tops.top_structure()})


@app.get("/api/map/population")
def api_map_population():
    return jsonify({"code": 0, **maps.map_population()})


@app.get("/api/map/superpower")
def api_map_superpower():
    return jsonify({"code": 0, **maps.map_superpower()})


@app.get("/api/pie/continent")
def api_pie_continent():
    return jsonify({"code": 0, **maps.pie_continent()})


@app.get("/api/histogram")
def api_histogram():
    return jsonify({"code": 0, **maps.histogram()})


@app.get("/api/predict/china")
def api_predict_china():
    return jsonify(predict.predict_china())


# ============================================================
# 启动
# ============================================================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    has_dist = os.path.isdir(DIST)
    print(f"[启动] API  http://0.0.0.0:{port}/api/health")
    print(f"[启动] 大屏  http://0.0.0.0:{port}/" + ("" if has_dist else "  (前端未构建，仅 API)"))
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)
