# 世界人口数据可视化大屏 —— 服务器部署说明

## 一、目录结构

```
deploy/
├── backend/               Flask API（模块化：app.py 入口 + services/ 业务层）
│   ├── app.py             入口 + 路由注册
│   ├── data_store.py      数据加载 + 内存索引
│   ├── utils.py           通用工具
│   └── services/          业务逻辑（trends / tops / maps / predict / overview）
├── build/data/clean.json  清洗后的数据（196 国 / 14112 条）
└── static/                前端构建产物（HTML/CSS/JS）
```

> 本目录由 `build/deploy_package.py` 一键生成，**不要手工修改**。
> 改完源码后执行 `python build/deploy_package.py` 即可重新同步。

## 二、上传到服务器

在本地目录执行（把整个 deploy 目录传上去）：

```bash
scp -r deploy root@182.92.230.56:/opt/dashboard
```

或者用 FinalShell 直接把 deploy 文件夹拖到 `/opt/` 下并改名为 `dashboard`。

## 三、服务器上装依赖（CentOS 7.9）

CentOS 7 已于 2024-06 停止维护，官方 yum 源失效，先换镜像源：

```bash
# 备份原源
mv /etc/yum.repos.d/CentOS-Base.repo /etc/yum.repos.d/CentOS-Base.repo.bak

# 换成阿里云镜像（CentOS 7 vault）
curl -o /etc/yum.repos.d/CentOS-Base.repo https://mirrors.aliyun.com/repo/Centos-7.repo
sed -i 's/mirrorlist/#mirrorlist/g' /etc/yum.repos.d/CentOS-Base.repo
sed -i 's|#baseurl=http://mirror.centos.org|baseurl=http://vault.centos.org|g' /etc/yum.repos.d/CentOS-Base.repo
yum clean all && yum makecache
```

装 Python 和依赖：

```bash
yum install -y python3 python3-pip
pip3 install flask pandas numpy statsmodels -i https://mirrors.aliyun.com/pypi/simple/
```

## 四、启动服务

```bash
cd /opt/dashboard/backend
python3 app.py
```

看到下面这行就成功了：

```
[启动] 大屏  http://0.0.0.0:8000/
```

浏览器访问：**http://182.92.230.56:8000/**

## 五、安全组放行 8000 端口

阿里云控制台 -> 云服务器 ECS -> 实例 -> 安全组 -> 配置规则 -> 手动添加：

| 项 | 值 |
|---|---|
| 规则方向 | 入方向 |
| 授权策略 | 允许 |
| 协议类型 | 自定义 TCP |
| 端口范围 | 8000/8000 |
| 授权对象 | 0.0.0.0/0 |

## 六、后台常驻运行（关掉 SSH 也不停）

```bash
cd /opt/dashboard/backend
nohup python3 app.py > /var/log/dashboard.log 2>&1 &
```

查看日志：`tail -f /var/log/dashboard.log`

## 七、接口清单（给队友用）

```
GET /api/health                     健康检查
GET /api/overview?year=2021         顶部 KPI
GET /api/trend/world                世界总人口趋势
GET /api/trend/continent            各大洲趋势
GET /api/trend/growth               人口增长率
GET /api/top/population?year=2021   人口 Top10
GET /api/top/labor?year=2021        劳动力占比 Top10
GET /api/top/aging?year=2021        老龄化 Top10
GET /api/top/baby?year=2021         1岁以下占比 Top10
GET /api/top/structure?year=2021    人口结构占比（合并：劳动力+老龄化+婴儿）
GET /api/map/population?year=2021   人口分布地图
GET /api/map/superpower?year=2021   超级大国分布
GET /api/pie/continent?year=2021    大洲占比饼图
GET /api/histogram?year=2021        人口分段直方图
GET /api/predict/china              中国 ARIMA 预测
```

全部返回 `{"code": 0, "data": ...}`，已开放跨域（Access-Control-Allow-Origin: *）。