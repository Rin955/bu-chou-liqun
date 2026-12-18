/**
 * ECharts 图表配色与通用配置
 * ---------------------------
 * 所有图表共用一套深色主题参数，避免每张图各写一遍。
 */

/* 主色板：蓝-青-绿-黄-橙-红-紫 */
export const COLORS = [
  '#3ba272',
  '#4da3ff',
  '#5ac8fa',
  '#f7c948',
  '#ff9f43',
  '#ff6b6b',
  '#a55eea',
  '#26de81',
  '#fd9644',
  '#45aaf2',
]

/* 大洲固定配色（地图、饼图、折线图共用，保证同一个洲颜色一致） */
export const CONTINENT_COLORS = {
  亚洲: '#ff9f43',
  非洲: '#26de81',
  欧洲: '#4da3ff',
  北美洲: '#a55eea',
  南美洲: '#fd9644',
  大洋洲: '#26c6da',
}

/* 通用文字样式 */
const AXIS_LABEL = {
  color: 'rgba(200, 224, 255, 0.75)',
  fontSize: 11,
}

const SPLIT_LINE = {
  lineStyle: { color: 'rgba(90, 140, 200, 0.18)', type: 'dashed' },
}

/**
 * 生成一套标准的直角坐标系配置（折线图 / 柱状图共用）
 */
export function cartesianBase(extra = {}) {
  return {
    grid: { top: 34, right: 16, bottom: 26, left: 46, containLabel: true, ...(extra.grid || {}) },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'line', lineStyle: { color: 'rgba(77,163,255,0.5)' } },
      backgroundColor: 'rgba(8, 22, 45, 0.92)',
      borderColor: 'rgba(77, 163, 255, 0.4)',
      borderWidth: 1,
      textStyle: { color: '#c9e4ff', fontSize: 12 },
      ...(extra.tooltip || {}),
    },
    legend: {
      show: false,
      top: 0,
      right: 0,
      itemWidth: 10,
      itemHeight: 8,
      textStyle: { color: 'rgba(200, 224, 255, 0.8)', fontSize: 11 },
      ...(extra.legend || {}),
    },
    ...extra,
  }
}

/* 类目轴配置 */
export function categoryAxis(data, extra = {}) {
  return {
    type: 'category',
    data,
    axisLine: { lineStyle: { color: 'rgba(90, 140, 200, 0.45)' } },
    axisTick: { show: false },
    axisLabel: { ...AXIS_LABEL, ...(extra.axisLabel || {}) },
    ...extra,
  }
}

/* 数值轴配置 */
export function valueAxis(extra = {}) {
  return {
    type: 'value',
    axisLine: { show: false },
    axisTick: { show: false },
    axisLabel: { ...AXIS_LABEL, ...(extra.axisLabel || {}) },
    splitLine: SPLIT_LINE,
    ...extra,
  }
}

/* 柱状图渐变（顶部亮、底部透明）
 * 用 echarts 的线性渐变，横向条形图和纵向柱状图方向不同。
 * 这里直接 import echarts，保证与图表用的是同一份实例。
 */
import * as echarts from 'echarts'

export function barGradient(horizontal = true, from = '#4da3ff', to = '#1a4d8f') {
  return horizontal
    ? new echarts.graphic.LinearGradient(0, 0, 1, 0, [
        { offset: 0, color: to },
        { offset: 1, color: from },
      ])
    : new echarts.graphic.LinearGradient(0, 1, 0, 0, [
        { offset: 0, color: to },
        { offset: 1, color: from },
      ])
}