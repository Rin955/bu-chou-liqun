import axios from 'axios'

/**
 * 统一请求封装
 * ------------
 * 开发环境：vite 代理把 /api 转发到 127.0.0.1:8000
 * 生产环境：前端静态文件由 Flask 托管，同源 /api 直接命中 Flask
 * 所以 baseURL 统一用相对路径 '/api'，换服务器不用改代码。
 */
const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || '/api',
  timeout: 30000,
})

// 响应拦截：后端统一返回 { code, data, ... }，这里直接解出 data
http.interceptors.response.use(
  (res) => {
    const body = res.data
    if (body && body.code === 0) return body
    return Promise.reject(new Error(body?.message || '接口返回异常'))
  },
  (err) => Promise.reject(err),
)

/* ============ 接口定义（与后端 app.py 一一对应） ============ */
export const api = {
  health: () => http.get('/health'),
  overview: (year = 2021) => http.get('/overview', { params: { year } }),

  trendWorld: () => http.get('/trend/world'),
  trendContinent: () => http.get('/trend/continent'),
  trendGrowth: () => http.get('/trend/growth'),

  topPopulation: (year = 2021) => http.get('/top/population', { params: { year } }),
  topLabor: (year = 2021) => http.get('/top/labor', { params: { year } }),
  topAging: (year = 2021) => http.get('/top/aging', { params: { year } }),
  topBaby: (year = 2021) => http.get('/top/baby', { params: { year } }),
  // 合并接口：一次返回 labor / aging / baby 三组占比排行
  topStructure: (year = 2021) => http.get('/top/structure', { params: { year } }),

  mapPopulation: (year = 2021) => http.get('/map/population', { params: { year } }),
  mapSuperpower: (year = 2021) => http.get('/map/superpower', { params: { year } }),

  pieContinent: (year = 2021) => http.get('/pie/continent', { params: { year } }),
  histogram: (year = 2021) => http.get('/histogram', { params: { year } }),

  predictChina: () => http.get('/predict/china'),
}

export default http