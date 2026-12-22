/**
 * 全部图表的 option 构造函数
 * ---------------------------
 * 每个函数接收「后端返回的数据」，返回 ECharts option 对象。
 * 把图表逻辑集中在这里，App.vue 只负责取数和布局。
 */

import {
  COLORS,
  CONTINENT_COLORS,
  cartesianBase,
  categoryAxis,
  valueAxis,
  barGradient,
} from './theme'

/* ============================================================
 * 1. 世界总人口趋势（折线图，带面积渐变）
 * ============================================================ */
export function optWorldTrend(d) {
  if (!d) return {}
  const years = d.years.map(String)
  return {
    ...cartesianBase(),
    tooltip: {
      trigger: 'axis',
      valueFormatter: (v) => `${v} 亿`,
      backgroundColor: 'rgba(8, 22, 45, 0.92)',
      borderColor: 'rgba(77, 163, 255, 0.4)',
      textStyle: { color: '#c9e4ff', fontSize: 12 },
    },
    xAxis: categoryAxis(years, {
      boundaryGap: false,
      axisLabel: { color: 'rgba(200,224,255,0.7)', fontSize: 10, interval: 11 },
    }),
    yAxis: valueAxis({ name: '亿人', nameTextStyle: { color: 'rgba(200,224,255,0.6)', fontSize: 10 } }),
    series: [
      {
        type: 'line',
        name: '世界总人口',
        data: d.population,
        smooth: true,
        symbol: 'none',
        lineStyle: { width: 2.5, color: '#4da3ff', shadowColor: 'rgba(77,163,255,0.8)', shadowBlur: 12 },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(77,163,255,0.45)' },
              { offset: 1, color: 'rgba(77,163,255,0.01)' },
            ],
          },
        },
      },
    ],
  }
}

/* ============================================================
 * 2. 各大洲人口变化（多折线）
 * ============================================================ */
export function optContinentTrend(d) {
  if (!d) return {}
  const years = d.years.map(String)
  return {
    ...cartesianBase({ grid: { top: 46, right: 16, bottom: 26, left: 46 } }),
    legend: {
      show: true,
      top: 0,
      right: 0,
      itemWidth: 10,
      itemHeight: 8,
      itemGap: 10,
      textStyle: { color: 'rgba(200,224,255,0.8)', fontSize: 10 },
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(8, 22, 45, 0.92)',
      borderColor: 'rgba(77, 163, 255, 0.4)',
      textStyle: { color: '#c9e4ff', fontSize: 12 },
      valueFormatter: (v) => `${v} 亿`,
    },
    xAxis: categoryAxis(years, {
      boundaryGap: false,
      axisLabel: { color: 'rgba(200,224,255,0.7)', fontSize: 10, interval: 11 },
    }),
    yAxis: valueAxis({ name: '亿人', nameTextStyle: { color: 'rgba(200,224,255,0.6)', fontSize: 10 } }),
    series: d.series.map((s) => ({
      type: 'line',
      name: s.name,
      data: s.data,
      smooth: true,
      symbol: 'none',
      lineStyle: { width: 2, color: CONTINENT_COLORS[s.name] },
      itemStyle: { color: CONTINENT_COLORS[s.name] },
    })),
  }
}

/* ============================================================
 * 3. 世界人口增长率（柱状图，正负分色）
 * ============================================================ */
export function optGrowth(d) {
  if (!d) return {}
  const years = d.years.map(String)
  return {
    ...cartesianBase(),
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(8, 22, 45, 0.92)',
      borderColor: 'rgba(77, 163, 255, 0.4)',
      textStyle: { color: '#c9e4ff', fontSize: 12 },
      formatter: (p) => `${p[0].axisValue} 年<br/>增长率：<b>${p[0].value}%</b>`,
    },
    xAxis: categoryAxis(years, {
      axisLabel: { color: 'rgba(200,224,255,0.7)', fontSize: 10, interval: 11 },
    }),
    yAxis: valueAxis({ name: '%', nameTextStyle: { color: 'rgba(200,224,255,0.6)', fontSize: 10 } }),
    series: [
      {
        type: 'bar',
        name: '增长率',
        data: d.rate,
        barWidth: '62%',
        itemStyle: {
          color: (p) =>
            p.value >= 0
              ? barGradient(false, '#4fc3f7', 'rgba(79,195,247,0.15)')
              : barGradient(false, '#ff6b6b', 'rgba(255,107,107,0.15)'),
          borderRadius: [2, 2, 0, 0],
        },
      },
    ],
  }
}

/* ============================================================
 * 4. Top10 人口（横向条形图）
 * ============================================================ */
export function optTopPopulation(d) {
  if (!d) return {}
  const rows = [...d].reverse() // 横向条形图反序，最大的在最上面
  return {
    // right 留 64：人口值最多 "14.26亿"（6~7 字符），
    // 原来 56 会让标签压到左侧国家名上
    ...cartesianBase({ grid: { top: 8, right: 64, bottom: 8, left: 10 } }),
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: 'rgba(8, 22, 45, 0.92)',
      borderColor: 'rgba(77, 163, 255, 0.4)',
      textStyle: { color: '#c9e4ff', fontSize: 12 },
      formatter: (p) => `${p[0].name}<br/>人口：<b>${p[0].value} 亿</b>`,
    },
    xAxis: valueAxis({ show: false }),
    yAxis: categoryAxis(rows.map((r) => r.name), {
      axisLabel: { color: 'rgba(200,224,255,0.85)', fontSize: 11 },
      axisLine: { show: false },
    }),
    series: [
      {
        type: 'bar',
        data: rows.map((r) => r.population / 1e8),
        barWidth: '55%',
        itemStyle: { color: barGradient(true, '#4da3ff', 'rgba(26,77,143,0.35)'), borderRadius: [0, 3, 3, 0] },
        label: {
          show: true,
          position: 'right',
          color: '#8fc7ff',
          fontSize: 11,
          // 保留 2 位小数：原始值是 14.258935，直接 `${p.value}亿`
          // 会显示成 "14.258935亿"，长到溢出画布
          formatter: (p) => `${Number(p.value).toFixed(2)}亿`,
        },
      },
    ],
  }
}

/* ============================================================
 * 5~7. 劳动力 / 老龄化 / 婴儿占比（通用 Top10 横向条形）
 * ============================================================ */
function optTopRate(d, key, color, label) {
  if (!d) return {}
  const rows = [...d].reverse()
  return {
    // right 留 64：百分比标签最长 "83.10%"（6 字符）
    ...cartesianBase({ grid: { top: 8, right: 64, bottom: 8, left: 10 } }),
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: 'rgba(8, 22, 45, 0.92)',
      borderColor: 'rgba(77, 163, 255, 0.4)',
      textStyle: { color: '#c9e4ff', fontSize: 12 },
      formatter: (p) => `${p[0].name}<br/>${label}：<b>${p[0].value}%</b>`,
    },
    xAxis: valueAxis({ show: false }),
    yAxis: categoryAxis(rows.map((r) => r.name), {
      axisLabel: { color: 'rgba(200,224,255,0.85)', fontSize: 11 },
      axisLine: { show: false },
    }),
    series: [
      {
        type: 'bar',
        data: rows.map((r) => r[key]),
        barWidth: '55%',
        itemStyle: { color: barGradient(true, color, 'rgba(26,77,143,0.3)'), borderRadius: [0, 3, 3, 0] },
        // 统一 2 位小数，避免 "7.46%" 与 "7.461%" 混排
        label: { show: true, position: 'right', color: '#8fc7ff', fontSize: 11, formatter: (p) => `${Number(p.value).toFixed(2)}%` },
      },
    ],
  }
}

export const optTopLabor = (d) => optTopRate(d, 'laborRate', '#3ba272', '劳动力占比')
export const optTopAging = (d) => optTopRate(d, 'agingRate', '#ff9f43', '老龄化率')
export const optTopBaby = (d) => optTopRate(d, 'babyRate', '#ff6b6b', '1 岁以下占比')

/* ============================================================
 * 5b. 人口结构占比（可切换：劳动力 / 老龄化 / 婴儿）
 *     d 为后端 /api/top/structure 返回的 data，形如
 *     { labor: [...], aging: [...], baby: [...] }
 *     由 tabKey 决定当前显示哪一组。
 * ============================================================ */
const STRUCTURE_TABS = {
  labor: { key: 'laborRate', color: '#3ba272', label: '劳动力占比' },
  aging: { key: 'agingRate', color: '#ff9f43', label: '老龄化率' },
  baby: { key: 'babyRate', color: '#ff6b6b', label: '1 岁以下占比' },
}

export function optStructure(d, tabKey = 'labor') {
  if (!d) return {}
  const conf = STRUCTURE_TABS[tabKey] || STRUCTURE_TABS.labor
  return optTopRate(d[tabKey], conf.key, conf.color, conf.label)
}

/* ============================================================
 * 8. 世界人口分布地图
 * ============================================================ */
export function optWorldMap(d, geoMap) {
  if (!d) return {}
  // 数据里的国名换成地图认得的名字（美国、韩国等 31 个国家需要换算）
  const raw = d.data.map((x) => ({
    name: geoMap(x.name),
    value: x.value,
    cnName: x.cnName,
  }))
  return {
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(8, 22, 45, 0.94)',
      borderColor: 'rgba(77, 163, 255, 0.4)',
      textStyle: { color: '#c9e4ff', fontSize: 12 },
      formatter: (p) => {
        const v = p.value
        if (v === undefined || v === null || isNaN(v)) return `${p.name}<br/>暂无数据`
        return `${p.data.cnName || p.name}<br/>人口：<b>${v} 亿</b>`
      },
    },
    visualMap: {
      type: 'piecewise',
      // 阈值单位是「亿」，下面传的 value 也是「亿」，两边必须一致
      pieces: [
        { min: 1, label: '≥ 1 亿' },
        { min: 0.5, max: 1, label: '0.5 ~ 1 亿' },
        { min: 0.1, max: 0.5, label: '0.1 ~ 0.5 亿' },
        { min: 0.01, max: 0.1, label: '100 ~ 1000 万' },
        { min: 0, max: 0.01, label: '< 100 万' },
      ],
      left: 16,
      bottom: 16,
      itemWidth: 14,
      itemHeight: 12,
      itemGap: 4,
      textStyle: { color: 'rgba(200,224,255,0.8)', fontSize: 11 },
      inRange: {
        color: ['#0b2545', '#1a4d8f', '#2b7cd3', '#4da3ff', '#7fc4ff'],
      },
      outOfRange: { color: ['#0d2748'] },
    },
    series: [
      {
        type: 'map',
        map: 'world',
        roam: true,          // 支持缩放拖动，答辩演示好用
        zoom: 1.25,
        center: [10, 12],
        scaleLimit: { min: 0.8, max: 8 },
        itemStyle: {
          areaColor: '#0d2748',
          borderColor: 'rgba(90, 160, 230, 0.55)',
          borderWidth: 0.6,
        },
        emphasis: {
          itemStyle: { areaColor: '#ff9f43', borderColor: '#fff', borderWidth: 1 },
          label: { show: true, color: '#fff', fontSize: 11 },
        },
        label: { show: false },
        // 后端给的人口单位是「亿」，直接作为 value 匹配上面的分段
        data: raw,
      },
    ],
  }
}

/* ============================================================
 * 9. 各大洲人口占比（环形饼图）
 * ============================================================ */
export function optPieContinent(d) {
  if (!d) return {}
  return {
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(8, 22, 45, 0.94)',
      borderColor: 'rgba(77, 163, 255, 0.4)',
      textStyle: { color: '#c9e4ff', fontSize: 12 },
      formatter: (p) => `${p.name}<br/>人口：<b>${p.value} 亿</b><br/>占比：<b>${p.percent}%</b>`,
    },
    legend: {
      orient: 'vertical',
      right: 4,
      top: 'center',
      itemWidth: 9,
      itemHeight: 9,
      itemGap: 8,
      textStyle: { color: 'rgba(200,224,255,0.8)', fontSize: 11 },
      formatter: (name) => {
        const item = d.data.find((x) => x.name === name)
        return item ? `${name}  ${item.percent}%` : name
      },
    },
    series: [
      {
        type: 'pie',
        radius: ['42%', '68%'],
        center: ['38%', '50%'],
        avoidLabelOverlap: true,
        itemStyle: {
          borderColor: '#050b1a',
          borderWidth: 2,
          borderRadius: 4,
        },
        label: { show: false },
        labelLine: { show: false },
        emphasis: {
          scale: true,
          scaleSize: 6,
          label: { show: true, fontSize: 13, fontWeight: 'bold', color: '#fff', formatter: '{b}\n{d}%' },
        },
        data: d.data.map((x) => ({
          name: x.name,
          value: x.value,
          itemStyle: { color: CONTINENT_COLORS[x.name] },
        })),
      },
    ],
  }
}

/* ============================================================
 * 10. 人口数分段直方图
 * ============================================================ */
export function optHistogram(d) {
  if (!d) return {}
  return {
    ...cartesianBase({ grid: { top: 22, right: 16, bottom: 34, left: 40 } }),
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: 'rgba(8, 22, 45, 0.92)',
      borderColor: 'rgba(77, 163, 255, 0.4)',
      textStyle: { color: '#c9e4ff', fontSize: 12 },
      formatter: (p) => `${p[0].axisValue}<br/>国家数：<b>${p[0].value} 个</b>`,
    },
    xAxis: categoryAxis(d.map((x) => x.label), {
      axisLabel: { color: 'rgba(200,224,255,0.7)', fontSize: 9, interval: 0, rotate: 24 },
    }),
    yAxis: valueAxis({ name: '国家数', nameTextStyle: { color: 'rgba(200,224,255,0.6)', fontSize: 10 } }),
    series: [
      {
        type: 'bar',
        data: d.map((x) => x.count),
        barWidth: '52%',
        itemStyle: {
          color: barGradient(false, '#7fc4ff', 'rgba(43,124,211,0.15)'),
          borderRadius: [3, 3, 0, 0],
        },
        label: { show: true, position: 'top', color: '#8fc7ff', fontSize: 10 },
      },
    ],
  }
}

/* ============================================================
 * 11. 超级大国分布（地图 + 高亮）
 * ============================================================ */
export function optSuperpower(d, geoMap) {
  if (!d) return {}
  const data = d.data.map((x) => ({
    name: geoMap(x.name),
    value: x.value,
    cnName: x.cnName,
  }))
  return {
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(8, 22, 45, 0.94)',
      borderColor: 'rgba(255, 159, 67, 0.5)',
      textStyle: { color: '#c9e4ff', fontSize: 12 },
      formatter: (p) => {
        const v = p.value
        if (v === undefined || v === null || isNaN(v)) return `${p.name}<br/>未超过 10 亿`
        return `${p.data.cnName || p.name}　<b style="color:#ff9f43">超级大国</b><br/>人口：<b>${v} 亿</b>`
      },
    },
    visualMap: {
      type: 'piecewise',
      show: true,
      left: 12,
      bottom: 12,
      itemWidth: 12,
      itemHeight: 12,
      textStyle: { color: 'rgba(200,224,255,0.8)', fontSize: 11 },
      pieces: [
        { gte: 10, label: '≥ 10 亿（超级大国）', color: '#ff9f43' },
        { max: 10, label: '< 10 亿', color: '#0d2748' },
      ],
    },
    series: [
      {
        type: 'map',
        map: 'world',
        roam: true,
        zoom: 1.25,
        center: [10, 12],
        scaleLimit: { min: 0.8, max: 8 },
        itemStyle: { areaColor: '#0d2748', borderColor: 'rgba(90,160,230,0.55)', borderWidth: 0.6 },
        emphasis: { itemStyle: { areaColor: '#ffc078' }, label: { show: true, color: '#fff', fontSize: 11 } },
        label: { show: false },
        // 只有超过 10 亿的才有值，其余留空（由 visualMap 染成深色）
        data,
      },
    ],
  }
}

/* ============================================================
 * 12. 中国人口 ARIMA 预测
 * ============================================================ */
export function optPredict(d) {
  if (!d) return {}
  const histYears = d.history.years.map(String)
  const predYears = d.predict.map((p) => String(p.year))
  const years = [...histYears, ...predYears]
  const gap = histYears.length - 1

  // 历史线：只到 2021；预测线：从 2021 接上 2025（2021 作为连接点）
  const histSeries = [...d.history.population, ...new Array(predYears.length).fill(null)]
  const lastHist = d.history.population[d.history.population.length - 1]
  const predSeries = [
    ...new Array(gap).fill(null),
    lastHist,
    ...d.predict.map((p) => p.population),
  ]
  // 置信区间上下界（用面积表示）
  const lower = [...new Array(gap).fill(null), lastHist, ...d.predict.map((p) => p.lower)]
  const upper = [...new Array(gap).fill(null), lastHist, ...d.predict.map((p) => p.upper)]
  const band = lower.map((v, i) => (v === null ? null : upper[i] - v))

  return {
    ...cartesianBase({ grid: { top: 40, right: 20, bottom: 26, left: 52 } }),
    legend: {
      show: true,
      top: 0,
      right: 0,
      itemWidth: 14,
      itemHeight: 8,
      textStyle: { color: 'rgba(200,224,255,0.8)', fontSize: 10 },
      data: ['真实值', 'ARIMA 预测', '95% 置信区间'],
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(8, 22, 45, 0.94)',
      borderColor: 'rgba(77, 163, 255, 0.4)',
      textStyle: { color: '#c9e4ff', fontSize: 12 },
      valueFormatter: (v) => (v === null || v === undefined ? '-' : `${v} 亿`),
    },
    xAxis: categoryAxis(years, {
      boundaryGap: false,
      axisLabel: { color: 'rgba(200,224,255,0.7)', fontSize: 9, interval: 11 },
      // 预测段只有 4 个点，占整轴 1/19，这里给末端留出更宽的视觉空间
      axisPointer: { show: true },
    }),
    yAxis: valueAxis({
      name: '亿人',
      nameTextStyle: { color: 'rgba(200,224,255,0.6)', fontSize: 10 },
      // 不写死 min/max：历史值从 25 亿到 14.26 亿跨度很大，
      // 固定成 13.8~14.6 会把整条历史线裁到画布外，看上去只剩右边一小段。
      scale: true,
      splitLine: { lineStyle: { color: 'rgba(90,140,200,0.18)', type: 'dashed' } },
    }),
    series: [
      { // 置信区间：先画下界（透明），再画差值（有颜色）
        name: '95% 置信区间',
        type: 'line',
        data: lower,
        stack: 'ci',
        symbol: 'none',
        lineStyle: { opacity: 0 },
        areaStyle: { opacity: 0 },
        silent: true,
      },
      {
        name: '95% 置信区间',
        type: 'line',
        data: band,
        stack: 'ci',
        symbol: 'none',
        lineStyle: { opacity: 0 },
        areaStyle: { color: 'rgba(255, 159, 67, 0.22)' },
        silent: true,
      },
      {
        name: '真实值',
        type: 'line',
        data: histSeries,
        smooth: true,
        symbol: 'none',
        lineStyle: { width: 2.5, color: '#4da3ff' },
        itemStyle: { color: '#4da3ff' },
      },
      {
        name: 'ARIMA 预测',
        type: 'line',
        data: predSeries,
        smooth: true,
        symbol: 'circle',
        symbolSize: 5,
        lineStyle: { width: 2.5, color: '#ff9f43', type: 'dashed' },
        itemStyle: { color: '#ff9f43' },
      },
    ],
  }
}