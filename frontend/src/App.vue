<template>
  <ScaleBox :width="1920" :height="1080">
    <div class="screen">
      <!-- 背景网格与光效 -->
      <div class="bg-grid" />
      <div class="bg-glow bg-glow-1" />
      <div class="bg-glow bg-glow-2" />

      <!-- ================= 顶部标题栏 ================= -->
      <header class="header">
        <div class="header-line" />
        <h1 class="title">
          <span class="title-main">世界人口数据可视化大屏</span>
          <span class="title-sub">WORLD POPULATION VISUALIZATION · 1950 - 2021</span>
        </h1>
        <div class="header-right">
          <span class="clock num-font">{{ clock }}</span>
        </div>
      </header>

      <!-- ================= KPI 指标卡 ================= -->
      <section class="kpi-row">
        <div v-for="k in kpiCards" :key="k.label" class="kpi-card">
          <div class="kpi-icon" v-html="k.icon" />
          <div class="kpi-body">
            <div class="kpi-value">
              <span class="num-font">{{ k.value }}</span>
              <span class="kpi-unit">{{ k.unit }}</span>
            </div>
            <div class="kpi-label">{{ k.label }}</div>
          </div>
          <div class="kpi-corner" />
        </div>
      </section>

      <!-- ================= 三栏主体 ================= -->
      <main class="main">
        <!-- ---------- 左栏 ---------- -->
        <aside class="col col-left">
          <div class="cell" style="flex: 1.15">
            <ChartBox
              title="① 世界总人口变化趋势"
              subtitle="1950 - 2021"
              :option="optWT"
              :loading="!loaded.worldTrend"
            />
          </div>
          <div class="cell" style="flex: 1.15">
            <ChartBox
              title="② 各大洲人口总数变化"
              subtitle="六大洲"
              :option="optCT"
              :loading="!loaded.continentTrend"
            />
          </div>
          <div class="cell" style="flex: 1">
            <ChartBox
              title="③ 世界人口增长率变化"
              subtitle="年同比增长率"
              :option="optGR"
              :loading="!loaded.growth"
            />
          </div>
        </aside>

        <!-- ---------- 中栏 ---------- -->
        <section class="col col-center">
          <!-- 两张地图并排 -->
          <div class="map-row">
            <div class="map-cell">
              <ChartBox
                title="⑧ 2021 世界人口分布"
                subtitle="拖动缩放查看"
                :option="optMapPop"
                :map-data="worldGeo"
                :loading="!loaded.worldMap || !worldGeo"
              />
            </div>
            <div class="map-cell">
              <ChartBox
                title="⑪ 超级大国分布"
                subtitle="人口 ≥ 10 亿"
                :option="optMapSuper"
                :map-data="worldGeo"
                :loading="!loaded.superpower || !worldGeo"
              />
            </div>
          </div>

          <!-- 饼图 + 直方图 -->
          <div class="mid-row">
            <div class="cell" style="flex: 1">
              <ChartBox
                title="⑨ 各大洲人口占比"
                subtitle="2021"
                :option="optPie"
                :loading="!loaded.pieContinent"
              />
            </div>
            <div class="cell" style="flex: 1">
              <ChartBox
                title="⑩ 世界人口分布直方图"
                subtitle="按人口规模分段的国家数"
                :option="optHist"
                :loading="!loaded.histogram"
              />
            </div>
          </div>
        </section>

        <!-- ---------- 右栏 ---------- -->
        <aside class="col col-right">
          <div class="cell" style="flex: 1.1">
            <ChartBox
              title="④ 2021 人口总数 TOP10"
              subtitle="面积 = 人口（亿）"
              :option="optTopPop"
              :loading="!loaded.topPopulation"
            />
          </div>
          <div class="cell" style="flex: 1.1">
            <ChartBox
              title="⑤ 劳动力人口占比 TOP10"
              subtitle="15-64 岁 · 越靠右占比越高"
              :option="optTopLab"
              :loading="!loaded.structure"
            />
          </div>
          <div class="cell" style="flex: 1.1">
            <ChartBox
              title="⑥ 老龄化最严重 TOP10"
              subtitle="65 岁以上占比 · 人口 > 50 万"
              :option="optTopAge"
              :loading="!loaded.structure"
            />
          </div>
          <div class="cell" style="flex: 1.1">
            <ChartBox
              title="⑦ 1 岁以下孩子占比 TOP10"
              subtitle="人口 > 50 万 · 颜色越亮占比越高"
              :option="optTopBabyC"
              :loading="!loaded.structure"
            />
          </div>
        </aside>
      </main>

      <!-- ================= 底部预测区 ================= -->
      <footer class="footer">
        <div class="cell predict-cell">
          <ChartBox
            title="⑫ 中国人口 ARIMA 预测（2022 - 2025）"
            :subtitle="predictSubtitle"
            :option="optPred"
            :loading="!loaded.predict"
          />
        </div>
      </footer>

      <!-- 加载遮罩 -->
      <transition name="fade">
        <div v-if="!ready" class="boot-mask">
          <div class="boot-ring" />
          <p>正在连接数据服务…</p>
          <p v-if="bootError" class="boot-err">{{ bootError }}</p>
        </div>
      </transition>
    </div>
  </ScaleBox>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import ScaleBox from './components/ScaleBox.vue'
import ChartBox from './components/ChartBox.vue'
import { api } from './api'
import { toGeoName } from './utils/geoMap'
import worldGeoJson from './assets/world.json'
import {
  optWorldTrend,
  optContinentTrend,
  optGrowth,
  optTopPopulation,
  optTopLabor,
  optTopAging,
  optTopBaby,
  optWorldMap,
  optPieContinent,
  optHistogram,
  optSuperpower,
  optPredict,
} from './utils/charts'

const YEAR = 2021

const worldGeo = ref(worldGeoJson)
const ready = ref(false)
const bootError = ref('')

/* ---------- 状态 ----------
 * 用单个 ref 存整份数据，整体替换触发更新。
 * （dev 环境下 reactive 的深层属性赋值没有触发模板重渲染，
 *  实测图表永远拿到空 option，所以这里改成 ref + 整体替换。）
 */
const EMPTY = {
  overview: null,
  worldTrend: null,
  continentTrend: null,
  growth: null,
  topPopulation: null,
  // 人口结构三组排行共用后端 /api/top/structure 聚合接口，
  // 分别渲染为棒棒糖图 / 玫瑰图 / 热力格子。
  structure: null,
  worldMap: null,
  superpower: null,
  pieContinent: null,
  histogram: null,
  predict: null,
}
const state = ref({ ...EMPTY })
const loaded = computed(() =>
  Object.fromEntries(Object.entries(state.value).map(([k, v]) => [k, !!v])),
)

/* ---------- 图表 option ----------
 * 每个图一个独立的顶层 computed 变量（不是对象里的属性！）：
 * Vue 模板只会自动解包「顶层 setup 变量」上的 ref，
 * 若写成 o.worldTrend，子组件收到的是 ComputedRef 对象本身，
 * ECharts setOption 会报 "Converting circular structure to JSON"。
 */
const optWT = computed(() => optWorldTrend(state.value.worldTrend?.data))
const optCT = computed(() => optContinentTrend(state.value.continentTrend?.data))
const optGR = computed(() => optGrowth(state.value.growth?.data))
const optTopPop = computed(() => optTopPopulation(state.value.topPopulation?.data))
const optTopLab = computed(() => optTopLabor(state.value.structure?.data?.labor))
const optTopAge = computed(() => optTopAging(state.value.structure?.data?.aging))
const optTopBabyC = computed(() => optTopBaby(state.value.structure?.data?.baby))
const optMapPop = computed(() => optWorldMap(state.value.worldMap, toGeoName))
const optMapSuper = computed(() => optSuperpower(state.value.superpower, toGeoName))
const optPie = computed(() => {
  const v = state.value.pieContinent?.data ?? state.value.pieContinent
  // optPieContinent 期望 { data: [...] }，接口返回的是纯数组，这里统一包一层
  return optPieContinent(Array.isArray(v) ? { data: v } : v)
})
const optHist = computed(() => optHistogram(state.value.histogram?.data))
const optPred = computed(() => optPredict(state.value.predict))

/* ---------- KPI 卡片 ---------- */
const kpiCards = computed(() => {
  const ov = state.value.overview?.data
  return [
    {
      label: '全球总人口',
      value: ov ? ov.totalPopulation.toFixed(2) : '--',
      unit: '亿',
      icon: ICON_GLOBE,
    },
    {
      label: '人口最多国家',
      value: ov ? ov.topCountry.name : '--',
      unit: '',
      icon: ICON_FLAG,
    },
    {
      label: '统计国家 / 地区',
      value: ov ? ov.countryCount : '--',
      unit: '个',
      icon: ICON_LIST,
    },
    {
      label: '全球老龄化率',
      value: ov ? ov.agingRate.toFixed(2) : '--',
      unit: '%',
      icon: ICON_AGING,
    },
    {
      label: '年增长率',
      value: ov && ov.growthRate !== null ? (ov.growthRate > 0 ? '+' : '') + ov.growthRate.toFixed(2) : '--',
      unit: '%',
      icon: ICON_UP,
    },
  ]
})

const predictSubtitle = computed(() => {
  const p = state.value.predict
  return p ? `${p.model} · AIC ${p.aic}` : ''
})

/* ---------- 时钟 ---------- */
const clock = ref('')
let timer = null
function tick() {
  const d = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  clock.value = `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

/* ---------- 取数 ---------- */
async function fetchAll() {
  const tasks = [
    ['overview', api.overview(YEAR)],
    ['worldTrend', api.trendWorld()],
    ['continentTrend', api.trendContinent()],
    ['growth', api.trendGrowth()],
    ['topPopulation', api.topPopulation(YEAR)],
    ['structure', api.topStructure(YEAR)],
    ['worldMap', api.mapPopulation(YEAR)],
    ['superpower', api.mapSuperpower(YEAR)],
    ['pieContinent', api.pieContinent(YEAR)],
    ['histogram', api.histogram(YEAR)],
    ['predict', api.predictChina()],
  ]
  // 并行取数，单个失败不影响其他图表
  const results = await Promise.allSettled(tasks.map(([, p]) => p))
  const next = { ...EMPTY }
  const failed = []
  results.forEach((r, i) => {
    const key = tasks[i][0]
    if (r.status === 'fulfilled') next[key] = r.value
    else failed.push(key)
  })
  // 整体替换一次，确保只触发一次渲染
  state.value = next
  if (failed.length) console.warn('[接口失败]', failed.join(', '))

  if (Object.values(next).every((v) => v === null)) {
    bootError.value = '无法连接后端接口，请确认 Flask 服务已启动（默认 http://<IP>:8000）'
  }
  ready.value = true
}

onMounted(() => {
  tick()
  timer = setInterval(tick, 1000)
  fetchAll()
})
onUnmounted(() => clearInterval(timer))

/* ---------- 内联 SVG 图标（不引图标库，减少依赖） ---------- */
const ICON_GLOBE = `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9S14.5 18.3 12 21c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/></svg>`
const ICON_FLAG = `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M5 21V4M5 4l6 3 8-3v9l-8 3-6-3"/></svg>`
const ICON_LIST = `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/></svg>`
const ICON_AGING = `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="12" cy="7" r="3.2"/><path d="M5.5 20c0-3.6 2.9-6.5 6.5-6.5s6.5 2.9 6.5 6.5"/></svg>`
const ICON_UP = `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 17l6-6 4 4 7-7"/><path d="M15 8h5v5"/></svg>`
</script>

<style scoped>
/* ============================================================
   整屏容器 1920x1080
   ============================================================ */
.screen {
  position: relative;
  width: 1920px;
  height: 1080px;
  overflow: hidden;
  background: radial-gradient(ellipse at 50% 0%, #0c2044 0%, #050b1a 55%, #03070f 100%);
  display: flex;
  flex-direction: column;
  padding: 0 18px 14px;
}

/* 背景网格 */
.bg-grid {
  position: absolute;
  inset: 0;
  background-image: linear-gradient(rgba(64, 158, 255, 0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(64, 158, 255, 0.05) 1px, transparent 1px);
  background-size: 48px 48px;
  pointer-events: none;
  mask-image: radial-gradient(ellipse at 50% 40%, #000 40%, transparent 90%);
}
.bg-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(120px);
  pointer-events: none;
}
.bg-glow-1 {
  width: 620px;
  height: 620px;
  left: -180px;
  top: -160px;
  background: rgba(24, 100, 220, 0.3);
}
.bg-glow-2 {
  width: 560px;
  height: 560px;
  right: -160px;
  bottom: -180px;
  background: rgba(0, 180, 200, 0.18);
}

/* ============================================================
   顶部标题
   ============================================================ */
.header {
  position: relative;
  height: 78px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2;
}
.header-line {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 6px;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(77, 163, 255, 0.15) 15%,
    rgba(77, 163, 255, 0.75) 50%,
    rgba(77, 163, 255, 0.15) 85%,
    transparent
  );
}
.header-line::after {
  content: '';
  position: absolute;
  left: 50%;
  bottom: -2px;
  width: 220px;
  height: 5px;
  transform: translateX(-50%);
  background: radial-gradient(ellipse at center, rgba(77, 163, 255, 0.9), transparent 70%);
}
.title {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3px;
}
.title-main {
  font-size: 34px;
  font-weight: 700;
  letter-spacing: 6px;
  background: linear-gradient(180deg, #ffffff 20%, #7fc4ff 75%, #2b7cd3 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  text-shadow: 0 0 28px rgba(77, 163, 255, 0.55);
}
.title-sub {
  font-size: 11px;
  letter-spacing: 3px;
  color: rgba(127, 196, 255, 0.6);
}
.header-right {
  position: absolute;
  right: 4px;
  bottom: 12px;
}
.clock {
  font-size: 15px;
  color: #7fc4ff;
  letter-spacing: 1px;
  text-shadow: 0 0 12px rgba(77, 163, 255, 0.6);
}

/* ============================================================
   KPI 卡片
   ============================================================ */
.kpi-row {
  position: relative;
  z-index: 2;
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 14px;
  height: 96px;
  flex-shrink: 0;
  padding: 6px 0 10px;
}
.kpi-card {
  position: relative;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 0 18px;
  background: linear-gradient(135deg, rgba(20, 56, 110, 0.75), rgba(10, 26, 52, 0.55));
  border: 1px solid rgba(77, 163, 255, 0.25);
  border-radius: 6px;
  overflow: hidden;
  box-shadow: inset 0 0 24px rgba(24, 144, 255, 0.09);
}
.kpi-card::after {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  background: linear-gradient(180deg, #4da3ff, rgba(77, 163, 255, 0.1));
}
.kpi-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background: rgba(77, 163, 255, 0.13);
  border: 1px solid rgba(77, 163, 255, 0.3);
  color: #7fc4ff;
  flex-shrink: 0;
}
.kpi-body {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}
.kpi-value {
  display: flex;
  align-items: baseline;
  gap: 4px;
  color: #eaf4ff;
  text-shadow: 0 0 16px rgba(77, 163, 255, 0.6);
}
.kpi-value .num-font {
  font-size: 26px;
  line-height: 1.05;
}
.kpi-unit {
  font-size: 12px;
  color: #7fc4ff;
}
.kpi-label {
  font-size: 12px;
  color: rgba(160, 200, 240, 0.75);
  letter-spacing: 1px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* ============================================================
   主体三栏
   ============================================================ */
.main {
  position: relative;
  z-index: 2;
  flex: 1;
  display: grid;
  grid-template-columns: 440px 1fr 440px;
  gap: 14px;
  min-height: 0;
  padding-bottom: 14px;
}

.col {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-height: 0;
}
.cell {
  min-height: 0;
  display: flex;
}

.col-center {
  gap: 12px;
}
.map-row {
  flex: 1.55;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  min-height: 0;
}
.map-cell {
  min-height: 0;
  min-width: 0;
  display: flex;
}
.mid-row {
  flex: 1;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  min-height: 0;
}

/* ============================================================
   底部预测
   ============================================================ */
.footer {
  position: relative;
  z-index: 2;
  height: 200px;
  flex-shrink: 0;
  display: flex;
}
.predict-cell {
  width: 100%;
}

/* ============================================================
   启动遮罩
   ============================================================ */
.boot-mask {
  position: absolute;
  inset: 0;
  z-index: 99;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 18px;
  background: rgba(3, 7, 15, 0.92);
  color: #7fc4ff;
  font-size: 15px;
  letter-spacing: 2px;
}
.boot-ring {
  width: 54px;
  height: 54px;
  border: 3px solid rgba(77, 163, 255, 0.2);
  border-top-color: #4da3ff;
  border-radius: 50%;
  animation: spin 0.9s linear infinite;
}
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
.boot-err {
  color: #ff8a8a;
  font-size: 13px;
  letter-spacing: 0;
  max-width: 620px;
  text-align: center;
  line-height: 1.7;
}
.fade-leave-active {
  transition: opacity 0.45s ease;
}
.fade-leave-to {
  opacity: 0;
}
</style>
