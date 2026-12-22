# -*- coding: utf-8 -*-
"""服务模块包：按数据流分组组织业务逻辑。

每个子模块只依赖 data_store.store 和 utils，不直接操作 Flask 请求，
接口函数通过 utils.year_arg 解析参数，返回纯 Python 结构（jsonify 在 app.py 统一做）。
"""
