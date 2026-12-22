# -*- coding: utf-8 -*-
"""
构建部署包：把根目录的后端 + 前端产物 + 数据，一键打包到 deploy/。

为什么需要这个脚本
-------------------
deploy/ 里的 backend/ 和 build/data/clean.json 原本是根目录对应物的
「手工拷贝快照」，改一边另一边不会同步，容易产生不一致的死链。

本脚本统一从根目录重新生成 deploy/，确保部署包永远和源码一致。

执行方式
--------
    python build/deploy_package.py

执行前请先构建前端（frontend 目录下 npm run build），否则 static/ 不会更新。
"""

import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))          # build/
ROOT = os.path.dirname(BASE)                               # 项目根
DEPLOY = os.path.join(ROOT, "deploy")


def copytree(src, dst, ignore=None):
    """递归拷贝，dst 已存在则先清空。"""
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=ignore)


def main():
    # 1) 后端：整个 backend 包（含 services/ 等模块）
    src_backend = os.path.join(ROOT, "backend")
    copytree(
        src_backend,
        os.path.join(DEPLOY, "backend"),
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    print(f"[1/3] 后端已同步 -> deploy/backend")

    # 2) 数据：clean.json
    src_data = os.path.join(ROOT, "build", "data")
    os.makedirs(os.path.join(DEPLOY, "build", "data"), exist_ok=True)
    shutil.copy2(
        os.path.join(src_data, "clean.json"),
        os.path.join(DEPLOY, "build", "data", "clean.json"),
    )
    print(f"[2/3] 数据已同步 -> deploy/build/data/clean.json")

    # 3) 前端：dist 构建产物 -> static
    src_dist = os.path.join(ROOT, "frontend", "dist")
    if os.path.isdir(src_dist):
        copytree(src_dist, os.path.join(DEPLOY, "static"))
        print(f"[3/3] 前端已同步 -> deploy/static")
    else:
        print("[3/3] 未找到 frontend/dist，跳过前端（请先 npm run build）")

    print("\n部署包已生成到 deploy/，可直接上传服务器。")


if __name__ == "__main__":
    main()
