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
 * 右侧栏四张 Top10：不再用四张同款横向条形图，
 * 分别换成 树图 / 棒棒糖图 / 玫瑰图 / 热力格子，
 * 仍然保留各自的强调色（蓝 / 绿 / 橙 / 珊瑚红）与整屏主题统一。
 * ============================================================ */
const TOOLTIP_BASE = {
  backgroundColor: 'rgba(8, 22, 45, 0.94)',
  borderColor: 'rgba(77, 163, 255, 0.4)',
  borderWidth: 1,
  textStyle: { color: '#c9e4ff', fontSize: 12 },
}

const fixed2 = (n) => Number(n).toFixed(2)
const TOP_N = 10

/* ============================================================
 * 4. 2021 人口总数 TOP10 —— 矩形树图（面积 = 人口规模）
 * ============================================================ */
export function optTopPopulation(d) {
  if (!d || !d.length) return {}
  const rows = [...d].sort((a, b) => b.population - a.population).slice(0, TOP_N)
  const total = rows.reduce((s, r) => s + r.population, 0)
  // 同一蓝色系随排名渐深，呼应左下角人口地图的蓝色主调
  const blues = [
    '#63c5ff', '#4fb6ff', '#42a6fb', '#3897ee', '#3189e1',
    '#2c7bd2', '#276ec3', '#235fb3', '#1f52a3', '#1c4794',
  ]
  return {
    tooltip: {
      ...TOOLTIP_BASE,
      trigger: 'item',
      formatter: (p) => {
        // 树图的 name 用了简称，dataIndex 在树图里未必是原始下标，优先按全名匹配
        const row = rows.find((r) => r.name === (p.data && p.data.fullName)) || rows[p.dataIndex]
        if (!row) return p.name
        return (
          `<b style="color:#fff">${row.name}</b><br/>` +
          `人口：<b style="color:#7fc4ff">${fixed2(row.population / 1e8)} 亿</b><br/>` +
          `占 TOP10 合计：${((row.population / total) * 100).toFixed(1)}%`
        )
      },
    },
    series: [
      {
        type: 'treemap',
        left: 0,
        right: 0,
        top: 0,
        bottom: 0,
        sort: 'desc',
        // 默认黄金比例会在窄条里切出细长小格，标签被截断；
        // squareRatio: 1 切出的格子更接近方形，小国也能放下「名称 + 数值」两行
        squareRatio: 1,
        roam: false,
        nodeClick: false,
        breadcrumb: { show: false },
        itemStyle: {
          borderColor: 'rgba(5, 11, 26, 0.92)',
          borderWidth: 2,
          gapWidth: 2,
          borderRadius: 3,
        },
        label: {
          show: true,
          color: '#f4faff',
          fontSize: 10.5,
          lineHeight: 12,
          padding: 1.5,
          overflow: 'breakAll',
          formatter: (p) => `${p.name}\n${fixed2(p.value)}亿`,
          textShadowColor: 'rgba(3, 12, 30, 0.55)',
          textShadowBlur: 4,
        },
        data: rows.map((r, i) => {
          const yi = Math.round((r.population / 1e8) * 100) / 100
          const item = {
            // 树图格子窄，「印度尼西亚」放不下通用简称「印尼」（tooltip 仍显示全名）
            name: r.name === '印度尼西亚' ? '印尼' : r.name,
            fullName: r.name,
            // 树图按 value 算面积；四舍五入到 2 位小数，避免标签出现 14.258935
            value: yi,
            itemStyle: { color: blues[i] },
          }
          // 前两名用大字号突出，最小的三块缩一号字，保证 10 个名称和数值都完整显示
          if (yi > 8) item.label = { fontSize: 13, lineHeight: 15, fontWeight: 600 }
          else if (yi < 1.8) item.label = { fontSize: 9.5, lineHeight: 10, padding: 1 }
          return item
        }),
      },
    ],
  }
}

/* ============================================================
 * 5. 劳动力人口占比 TOP10 —— 棒棒糖图（细茎 + 发光圆点）
 * ============================================================ */
export function optTopLabor(d) {
  if (!d || !d.length) return {}
  const rows = [...d].sort((a, b) => b.laborRate - a.laborRate).slice(0, TOP_N)
  const values = rows.map((r) => r.laborRate)
  // 占比集中在 71%~83%，从 0 起画会把所有圆点挤在最右边。
  // 棒棒糖图是「点位置」编码（不是柱长），轴起点按数据范围收缩并隐藏刻度，
  // 精确数值看圆点右侧标签和悬浮提示。
  const axisMin = Math.floor((Math.min(...values) - 8) / 2) * 2
  const axisMax = Math.ceil((Math.max(...values) + 1) / 2) * 2
  // 10 行国家名 + 数值标签挤在 115px 高度里必然重叠（行距 11px < 字高）。
  // 所以拆成左右两栏、每栏 5 行：左栏第 1–5 名，右栏第 6–10 名，行距 22px。
  // 画布宽 418px（1920 设计稿下固定）：每栏 = 国家名 ~58px + 茎/点 96px + 数值 ~42px。
  const halves = [
    { rows: rows.slice(0, 5), left: 64, width: 96 },
    { rows: rows.slice(5, 10), left: 274, width: 96 },
  ]
  return {
    tooltip: {
      ...TOOLTIP_BASE,
      trigger: 'item',
      formatter: (p) => {
        const row = rows[p.data && typeof p.data.idx === 'number' ? p.data.idx : p.dataIndex]
        return row
          ? `<b style="color:#fff">${row.name}</b><br/>劳动力人口占比：<b style="color:#5fe3ac">${fixed2(row.laborRate)}%</b>`
          : ''
      },
    },
    grid: halves.map((h) => ({ left: h.left, width: h.width, top: 2, bottom: 2 })),
    xAxis: halves.map((_, gi) => ({ type: 'value', gridIndex: gi, min: axisMin, max: axisMax, show: false })),
    yAxis: halves.map((h, gi) => ({
      type: 'category',
      gridIndex: gi,
      inverse: true,
      data: h.rows.map((r) => r.name),
      axisLine: { show: false },
      axisTick: { show: false },
      // interval: 0 —— 每栏 5 个国家名全部显示
      axisLabel: { color: 'rgba(210,232,255,0.9)', fontSize: 10.5, lineHeight: 12, interval: 0, margin: 6 },
    })),
    series: halves.flatMap((h, gi) => {
      const idxBase = gi * 5
      return [
        {
          // 细茎：用细圆角「柱子」充当签子（静默，不参与悬浮）
          type: 'bar',
          xAxisIndex: gi,
          yAxisIndex: gi,
          silent: true,
          z: 1,
          barWidth: 2.4,
          data: h.rows.map((r) => r.laborRate),
          itemStyle: {
            color: barGradient(true, 'rgba(69, 224, 164, 0.85)', 'rgba(69, 224, 164, 0.06)'),
            borderRadius: 1,
          },
        },
        {
          // 糖球：发光圆点
          type: 'scatter',
          xAxisIndex: gi,
          yAxisIndex: gi,
          z: 3,
          symbol: 'circle',
          symbolSize: 9.5,
          // idx 记录全局名次（0–9），两栏数据下标各自从 0 开始，tooltip 需按它取行
          data: h.rows.map((r, i) => ({ name: r.name, value: [r.laborRate, r.name], idx: idxBase + i })),
          itemStyle: {
            color: '#45e0a4',
            borderColor: 'rgba(6, 31, 24, 0.95)',
            borderWidth: 1.5,
            shadowBlur: 9,
            shadowColor: 'rgba(69, 224, 164, 0.85)',
          },
          label: {
            show: true,
            position: 'right',
            distance: 6,
            color: '#8fe6c1',
            fontSize: 10.5,
            fontWeight: 600,
            lineHeight: 12,
            formatter: (p) => `${fixed2(p.value[0])}%`,
          },
        },
      ]
    }),
  }
}

/* ============================================================
 * 6. 老龄化最严重 TOP10 —— 南丁格尔玫瑰图 + 两列图例
 * ============================================================ */
export function optTopAging(d) {
  if (!d || !d.length) return {}
  const rows = [...d].sort((a, b) => b.agingRate - a.agingRate).slice(0, TOP_N)
  // 金 → 橙 → 橙红，呼应原来老龄化图的橙色强调色
  const warm = [
    '#ffd166', '#ffc15c', '#ffb24f', '#ffa244', '#ff923c',
    '#fb8136', '#f57131', '#ec632c', '#e25628', '#d64b24',
  ]
  const rateOf = Object.fromEntries(rows.map((r) => [r.name, r.agingRate]))
  const legendBase = {
    orient: 'vertical',
    top: 'center',
    itemWidth: 8,
    itemHeight: 8,
    itemGap: 6,
    icon: 'circle',
    textStyle: {
      fontSize: 10.5,
      rich: {
        n: { color: 'rgba(214, 232, 255, 0.86)', fontSize: 10.5 },
        v: { color: '#ffc078', fontSize: 10.5, fontWeight: 600 },
      },
    },
    formatter: (name) => `{n|${name}}  {v|${fixed2(rateOf[name])}%}`,
  }
  return {
    tooltip: {
      ...TOOLTIP_BASE,
      trigger: 'item',
      formatter: (p) => `<b style="color:#fff">${p.name}</b><br/>65 岁以上人口占比：<b style="color:#ffb347">${fixed2(p.value)}%</b>`,
    },
    // 两列图例（每列 5 个国家）：比把 10 个标签绕花瓣外圈排更整齐，也不会被短画布裁掉
    legend: [
      { ...legendBase, left: '41%', data: rows.slice(0, 5).map((r) => r.name) },
      { ...legendBase, left: '69%', data: rows.slice(5).map((r) => r.name) },
    ],
    series: [
      {
        type: 'pie',
        roseType: 'radius',
        center: ['19%', '52%'],
        radius: ['16%', '90%'],
        startAngle: 90,
        avoidLabelOverlap: true,
        itemStyle: {
          borderColor: 'rgba(6, 20, 40, 0.95)',
          borderWidth: 1.5,
          borderRadius: 3,
        },
        label: { show: false },
        labelLine: { show: false },
        emphasis: {
          scale: true,
          scaleSize: 4,
          itemStyle: { shadowBlur: 14, shadowColor: 'rgba(255, 159, 67, 0.6)' },
        },
        data: rows.map((r, i) => ({
          name: r.name,
          value: r.agingRate,
          itemStyle: { color: warm[i] },
        })),
      },
    ],
  }
}

/* ============================================================
 * 7. 1 岁以下孩子占比 TOP10 —— 2×5 热力格子（颜色越亮占比越高）
 * ============================================================ */
export function optTopBaby(d) {
  if (!d || !d.length) return {}
  const rows = [...d].sort((a, b) => b.babyRate - a.babyRate).slice(0, TOP_N)
  // 个别国家全名太长，格子内放不下；用通用简称显示，悬浮提示仍给全名
  const shortName = { 刚果民主共和国: '刚果（金）', 坦桑尼亚联合共和国: '坦桑尼亚', 中非共和国: '中非' }
  const COLS = 5
  const values = rows.map((r) => r.babyRate)
  return {
    tooltip: {
      ...TOOLTIP_BASE,
      trigger: 'item',
      formatter: (p) => {
        const row = rows[p.dataIndex]
        return row
          ? `<b style="color:#fff">${row.name}</b><br/>1 岁以下孩子占比：<b style="color:#ff9e8a">${fixed2(row.babyRate)}%</b>`
          : ''
      },
    },
    grid: { left: 0, right: 0, top: 0, bottom: 0 },
    xAxis: { type: 'category', data: Array.from({ length: COLS }, (_, i) => i), show: false },
    yAxis: { type: 'category', data: [0, 1], show: false, inverse: true },
    visualMap: {
      show: false,
      min: Math.min(...values),
      max: Math.max(...values),
      dimension: 2,
      inRange: { color: ['#3a2a58', '#62345c', '#93405a', '#c25253', '#f07d55'] },
    },
    series: [
      {
        type: 'heatmap',
        data: rows.map((r, i) => ({
          name: r.name,
          value: [i % COLS, Math.floor(i / COLS), r.babyRate],
        })),
        label: {
          show: true,
          formatter: (p) => {
            const row = rows[p.dataIndex]
            return `{n|${shortName[row.name] || row.name}}\n{v|${fixed2(row.babyRate)}%}`
          },
          rich: {
            n: {
              color: '#f6edf3', fontSize: 11, lineHeight: 16, fontWeight: 500,
              textShadowColor: 'rgba(18, 8, 22, 0.5)', textShadowBlur: 3,
            },
            v: {
              color: '#fff6e6', fontSize: 14, fontWeight: 700, lineHeight: 18,
              textShadowColor: 'rgba(18, 8, 22, 0.45)', textShadowBlur: 3,
            },
          },
        },
        itemStyle: { borderColor: 'rgba(6, 16, 34, 0.95)', borderWidth: 3, borderRadius: 5 },
        emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(255, 160, 120, 0.55)' } },
      },
    ],
  }
}

/* ============================================================
 * 聚合接口适配：/api/top/structure 一次返回三组数据，
 * 按 tabKey 分派到各自的新版多元图表。
 * （最终大屏右栏同时展示三张图；此适配保留给卡片标签切换场景。）
 * ============================================================ */
const STRUCTURE_BUILDERS = {
  labor: optTopLabor,
  aging: optTopAging,
  baby: optTopBaby,
}

export function optStructure(d, tabKey = 'labor') {
  if (!d) return {}
  const build = STRUCTURE_BUILDERS[tabKey] || STRUCTURE_BUILDERS.labor
  return build(d[tabKey])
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
