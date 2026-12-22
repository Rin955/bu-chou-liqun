<template>
  <div class="chart-box">
    <div v-if="title" class="chart-title">
      <span class="title-bar" />
      <span class="title-text">{{ title }}</span>
      <span v-if="subtitle" class="title-sub">{{ subtitle }}</span>
      <div v-if="tabs && tabs.length" class="chart-tabs">
        <span
          v-for="t in tabs"
          :key="t.key"
          class="chart-tab"
          :class="{ active: t.key === activeTab }"
          :style="t.key === activeTab ? { color: t.color, borderColor: t.color } : {}"
          @click.stop="$emit('tab-change', t.key)"
        >{{ t.label }}</span>
      </div>
    </div>
    <div :id="canvasId" class="chart-canvas" />
    <div v-if="loading" class="chart-mask">数据加载中…</div>
    <div v-else-if="error" class="chart-mask error">{{ error }}</div>
  </div>
</template>

<script>
import { defineComponent, shallowRef, watch, onMounted, onBeforeUnmount, toRaw } from 'vue'
import * as echarts from 'echarts'

let seq = 0

/**
 * 深拷贝 option，同时剥掉 Vue 的响应式 Proxy：
 * ECharts 内部递归遍历这类 Proxy 会直接 "Maximum call stack size exceeded"。
 * 不用 JSON.stringify 往返，是因为它会把 formatter / 回调函数整个丢掉，
 * 导致标签格式化和 tooltip 的 formatter 全部失效。
 */
function plainClone(value) {
  if (value === null || typeof value !== 'object') return value
  const raw = toRaw(value)
  if (Array.isArray(raw)) return raw.map(plainClone)
  const out = {}
  for (const key of Object.keys(raw)) out[key] = plainClone(raw[key])
  return out
}

/**
 * ECharts 通用容器组件
 * ---------------------
 * 用 defineComponent + setup()（非 <script setup>），避免编译产物把
 * Vue 导入的宏暴露到 setupState 导致 onMounted 不执行。
 * 画布节点用唯一 id 直接 document.getElementById 获取。
 */
export default defineComponent({
  name: 'ChartBox',
  props: {
    title: { type: String, default: '' },
    subtitle: { type: String, default: '' },
    option: { type: Object, default: () => ({}) },
    loading: { type: Boolean, default: false },
    error: { type: String, default: '' },
    mapName: { type: String, default: 'world' },
    mapData: { type: Object, default: null },
    // 可切换标签：[{ key, label, color }]（保留的通用容器能力）
    tabs: { type: Array, default: null },
    activeTab: { type: String, default: '' },
  },
  emits: ['tab-change'],
  setup(props) {
    const uid = 'chart-' + ++seq
    const chart = shallowRef(null)
    let ro = null
    let timer = null
    ;(window.__chartboxSetup = window.__chartboxSetup || []).push(uid)

    function draw() {
      if (!chart.value) {
        // 实例还没建好时，晚点再试一次（初始 option 可能是空的）
        if (timer) clearTimeout(timer)
        timer = setTimeout(() => {
          if (!chart.value) init(0)
          else draw()
        }, 120)
        return
      }
      if (props.mapData) {
        try {
          echarts.registerMap(props.mapName, props.mapData)
        } catch (e) {
          /* 重复注册忽略 */
        }
      }
      try {
        // ⚠️ 剥离 Vue 的响应式 Proxy（保留函数），否则 ECharts 遍历 Proxy 时栈溢出
        chart.value.setOption(plainClone(props.option || {}), true)
      } catch (e) {
        ;(window.__drawErr = window.__drawErr || []).push(props.title + ' :: ' + e.message)
        console.error('[ChartBox] setOption 失败', props.title, e)
      }
    }

    function init(retry) {
      try {
        const box = document.getElementById(uid)
        if (!box || box.clientWidth === 0 || box.clientHeight === 0) {
          if (retry < 40) timer = setTimeout(() => init(retry + 1), 50)
          return
        }
        const existing = echarts.getInstanceByDom(box)
        if (existing) {
          chart.value = existing
          draw()
          return
        }
        chart.value = echarts.init(box, null, { renderer: 'canvas' })
        draw()
        ro = new ResizeObserver(() => {
          if (chart.value) chart.value.resize()
        })
        ro.observe(box)
      } catch (e) {
        console.error('[ChartBox] init 失败', props.title, e)
      }
    }

    onMounted(() => {
      init(0)
      // 兜底：数据可能在挂载后 1 秒内才到，补一次重绘
      setTimeout(() => {
        if (chart.value) draw()
        else init(0)
      }, 800)
    })

    onBeforeUnmount(() => {
      timer && clearTimeout(timer)
      ro && ro.disconnect()
      if (chart.value) chart.value.dispose()
      chart.value = null
    })

    // option 变化就重绘（deep 比较，保证数据到位后能刷新）
    watch(() => props.option, () => draw(), { deep: true, immediate: false })
    watch(() => props.mapData, () => draw())

    return { canvasId: uid }
  },
})
</script>

<style scoped>
.chart-box {
  position: relative;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  background: linear-gradient(180deg, rgba(16, 42, 82, 0.55) 0%, rgba(8, 22, 45, 0.75) 100%);
  border: 1px solid rgba(64, 158, 255, 0.22);
  border-radius: 6px;
  padding: 8px 10px 6px;
  box-shadow: inset 0 0 24px rgba(24, 144, 255, 0.08);
  overflow: hidden;
}

.chart-box::before,
.chart-box::after {
  content: '';
  position: absolute;
  width: 16px;
  height: 16px;
  border-color: #2b8ffb;
  border-style: solid;
  pointer-events: none;
  z-index: 3;
}
.chart-box::before {
  top: 0;
  left: 0;
  border-width: 2px 0 0 2px;
  border-radius: 6px 0 0 0;
}
.chart-box::after {
  bottom: 0;
  right: 0;
  border-width: 0 2px 2px 0;
  border-radius: 0 0 6px 0;
}

.chart-title {
  display: flex;
  align-items: center;
  gap: 8px;
  height: 26px;
  flex-shrink: 0;
  margin-bottom: 4px;
}
.title-bar {
  width: 3px;
  height: 14px;
  background: linear-gradient(180deg, #4da3ff, #1160c4);
  border-radius: 2px;
  box-shadow: 0 0 8px rgba(77, 163, 255, 0.8);
}
.title-text {
  font-size: 15px;
  font-weight: 600;
  color: #d8ecff;
  letter-spacing: 1px;
  text-shadow: 0 0 10px rgba(77, 163, 255, 0.5);
}
.title-sub {
  font-size: 11px;
  color: #5a9bd4;
  margin-left: auto;
  letter-spacing: 0.5px;
}

.chart-tabs {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-left: auto;
}
.chart-tab {
  font-size: 10px;
  padding: 2px 8px;
  color: rgba(160, 200, 240, 0.65);
  border: 1px solid rgba(90, 140, 200, 0.35);
  border-radius: 3px;
  cursor: pointer;
  transition: all 0.15s ease;
  letter-spacing: 0.5px;
  user-select: none;
}
.chart-tab:hover {
  color: #d8ecff;
  border-color: rgba(160, 200, 240, 0.6);
}
.chart-tab.active {
  background: rgba(77, 163, 255, 0.12);
  font-weight: 600;
}

.chart-canvas {
  flex: 1;
  width: 100%;
  min-height: 0;
  position: relative;
}

.chart-mask {
  position: absolute;
  inset: 0;
  z-index: 4;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(5, 11, 26, 0.72);
  color: #4da3ff;
  font-size: 13px;
  letter-spacing: 1px;
}
.chart-mask.error {
  color: #ff6b6b;
}
</style>
