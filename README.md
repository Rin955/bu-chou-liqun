# 世界人口数据可视化大屏

基于 **Vue 3 + ECharts + DataV** 的世界人口数据可视化大屏，数据覆盖 1950–2021 年 196 个国家，
后端用 **Flask + pandas + statsmodels** 提供数据接口与 ARIMA 预测。

> 数据可视化技术课程大作业 · 两人小组协作项目

---

## 一、项目结构

```
.
├── backend/
│   ├── app.py              入口 + 路由注册
│   ├── data_store.py       数据加载 + 内存索引
│   ├── utils.py            通用工具
│   └── services/           业务逻辑（overview / trends / tops / maps / predict）
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js      Vite 配置（开发期 /api 代理到 Flask:8000）
│   └── src/
│       ├── App.vue         大屏主布局
│       ├── main.js
│       ├── api/index.js    接口封装（axios）
│       ├── assets/world.json  世界地图 GeoJSON
│       ├── components/     ChartBox / ScaleBox 等图表容器
│       ├── styles/global.css
│       └── utils/          charts.js / geoMap.js / theme.js 图表配置
├── build/
│   ├── clean_data.py       数据清洗脚本
│   ├── deploy_package.py   部署包一键同步脚本
│   └── data/clean.json     清洗后的数据集（196 国 / 14112 条）
├── deploy/
│   ├── backend/            线上部署版后端（由脚本生成，勿手改）
│   ├── build/data/clean.json
│   ├── static/             前端构建产物
│   └── README.md           CentOS 服务器部署说明
├── report/                 报告生成脚本与模板
├── figs/                   报告插图
└── requirements.txt        后端依赖
```

## 二、本地运行

### 1. 启动后端（端口 8000）

```bash
pip install -r requirements.txt
cd backend
python app.py
```

启动后访问 <http://127.0.0.1:8000> 即可看到大屏（Flask 同时托管 `frontend/dist` 构建产物）。

### 2. 启动前端（端口 5173，开发模式）

```bash
cd frontend
npm install
npm run dev
```

开发模式带热更新，`/api` 请求会被 Vite 代理到 `127.0.0.1:8000`。

### 3. 构建前端

```bash
cd frontend
npm run build      # 产物输出到 frontend/dist/
```

构建完成后由 Flask 直接托管，无需再单独起前端服务。

## 三、数据接口

全部为 GET，返回 JSON：

| 接口 | 说明 |
| --- | --- |
| `/api/health` | 健康检查 |
| `/api/overview` | 顶部 KPI（总人口、国家数、增长率等） |
| `/api/trend/world` | 1950–2021 世界总人口趋势 |
| `/api/trend/continent` | 各大洲人口趋势 |
| `/api/trend/growth` | 世界人口增长率 |
| `/api/top/population?year=2021` | 人口 Top10 |
| `/api/top/labor?year=2021` | 劳动力占比 Top10 |
| `/api/top/aging?year=2021` | 老龄化 Top10 |
| `/api/top/baby?year=2021` | 1 岁以下占比 Top10 |
| `/api/top/structure?year=2021` | 人口结构占比（合并：劳动力+老龄化+婴儿） |
| `/api/map/population?year=2021` | 世界人口分布地图数据 |
| `/api/map/superpower?year=2021` | 超级大国（>10 亿）分布 |
| `/api/pie/continent?year=2021` | 各大洲人口占比 |
| `/api/histogram?year=2021` | 人口分段直方图 |
| `/api/predict/china` | 中国 2022–2025 ARIMA 预测 |

## 四、数据来源与清洗

- 原始数据：`population.csv`（18072 行 × 24 列，1950–2021）
- 国家名映射：`echarts支持的国家名称.csv`（英文 → 中文，177 条）
- 清洗规则见 `build/clean_data.py`：
  1. 剔除 18 个非国家的聚合项（World / Asia (UN) / High-income countries 等）
  2. 12 个别名映射到 ECharts 地图名称（如 `United States` → `United States of America`）
  3. 每个国家归属一个大洲
  4. 计算 65 岁以上人口 = 总人口 − 15~64 岁 − 15 岁以下

> 注：原始 CSV 未入库，清洗结果已提交为 `build/data/clean.json`。

## 五、线上部署

见 [deploy/README.md](deploy/README.md)（CentOS 7.9 + Flask 单进程托管）。

> 关于为什么不用 Nginx 反向代理：作业场景并发极低、只有单一 Flask 服务，
> Flask 单进程同时托管前端静态文件 + API 已足够，引入 Nginx 反而多一个组件要维护。
> 若未来扩展为多服务或面向公网高并发，再引入 Nginx 做反向代理与负载均衡。

重构改动说明见 [docs/重构交接说明.md](docs/重构交接说明.md)。

## 六、协作流程

1. **黄书元**：从 `main` 拉分支开发，改完推分支并发 Pull Request
2. **Rin955**：Review PR → 验收 → 合并到 `main`

```bash
git clone https://github.com/Rin955/bu-chou-liqun.git
git checkout -b feat/你的功能名
# ... 改代码 ...
git add . && git commit -m "feat: 说明"
git push -u origin feat/你的功能名
# 然后到 GitHub 页面点 "Compare & pull request"
```