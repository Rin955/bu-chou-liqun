# -*- coding: utf-8 -*-
"""预测类接口：ARIMA 预测中国 2022-2025 人口。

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

import math
import threading
import warnings

from data_store import store
from utils import gb

_CACHE = {}
_LOCK = threading.Lock()


def predict_china():
    if "china" in _CACHE:
        return _CACHE["china"]

    with _LOCK:
        if "china" in _CACHE:
            return _CACHE["china"]

        import numpy as np
        from statsmodels.tsa.arima.model import ARIMA

        warnings.filterwarnings("ignore")

        series = [store.by_country["China"][y]["population"] for y in store.years]
        hist_years = store.years[:]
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
        cur2021 = g[-1]
        cap_hi = min(dec_mean, cur2021)                 # 天花板
        floor_lo = -0.002                               # 地板：允许轻微负增长

        capped = []
        for i, v in enumerate(raw_g):
            # 每一步再打七折，越远越接近 0（零增长收敛）
            shrink = 0.70 ** (i + 1)
            g_i = v * shrink
            # 同时不超过天花板，最后落在 [floor, cap_hi] 内
            g_i = min(g_i, cap_hi * (0.9 ** i))
            capped.append(max(floor_lo, g_i))

        # ---------- 4) 还原人口 ----------
        pred_rows = []
        cumu = [0.0]
        for x in capped:
            cumu.append(cumu[-1] + x)
        for i in range(steps):
            last = series[-1] * math.exp(cumu[i + 1])
            lo_g = max(floor_lo, min(float(ci[i][0]), cap_hi))
            hi_g = max(floor_lo, min(float(ci[i][1]), cap_hi))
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
        _CACHE["china"] = payload
        return payload
