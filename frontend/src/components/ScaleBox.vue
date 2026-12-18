<template>
  <div class="scale-wrap">
    <div class="scale-inner" :style="innerStyle">
      <slot />
    </div>
    <!-- 竖屏手机提示：1920 设计稿缩到 400px 宽后文字无法阅读，引导横屏 -->
    <div v-if="showRotateHint" class="rotate-hint">
      <svg viewBox="0 0 24 24" width="42" height="42" fill="none" stroke="#4da3ff" stroke-width="1.5">
        <rect x="7" y="2" width="10" height="20" rx="2" />
        <path d="M11 18h2" />
        <path d="M20 12a8 8 0 0 0-3-6" />
        <path d="M3 12a8 8 0 0 1 3-6" />
      </svg>
      <p>请横屏查看效果更佳</p>
      <span>世界人口可视化大屏建议在电脑或投影上浏览</span>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'

/**
 * 大屏等比缩放容器
 * -----------------
 * 设计稿固定 1920x1080，容器按 min(宽比, 高比) 整体缩放，
 * 居中显示并保留黑边（letterbox）。这样：
 *   · 投影/4K 屏 -> 等比放大，不变形
 *   · 手机竖屏   -> 等比缩小，完整可见（不会横向溢出）
 * 比 CSS 媒体查询逐屏适配简单可靠得多。
 */
const props = defineProps({
  width: { type: Number, default: 1920 },
  height: { type: Number, default: 1080 },
})

const scale = ref(1)
const isPortraitPhone = ref(false)

const innerStyle = computed(() => ({
  width: props.width + 'px',
  height: props.height + 'px',
  transform: `scale(${scale.value})`,
  transformOrigin: 'center center',
  flexShrink: 0,
  position: 'relative',
}))

// 竖屏且宽度小于 900 视为手机竖屏：此时整体缩放过小，给出横屏提示
const showRotateHint = computed(() => isPortraitPhone.value && scale.value < 0.4)

function resize() {
  const sw = window.innerWidth / props.width
  const sh = window.innerHeight / props.height
  scale.value = Math.min(sw, sh)
  isPortraitPhone.value = window.innerHeight > window.innerWidth
}

onMounted(() => {
  resize()
  window.addEventListener('resize', resize)
  window.addEventListener('orientationchange', resize)
})
onUnmounted(() => {
  window.removeEventListener('resize', resize)
  window.removeEventListener('orientationchange', resize)
})
</script>

<style scoped>
.scale-wrap {
  position: fixed;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background: #050b1a;
}

.rotate-hint {
  position: absolute;
  left: 50%;
  bottom: 22px;
  transform: translateX(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 12px 18px;
  border-radius: 10px;
  background: rgba(8, 22, 45, 0.9);
  border: 1px solid rgba(77, 163, 255, 0.35);
  backdrop-filter: blur(4px);
  pointer-events: none;
  animation: hintFade 0.4s ease-out;
}
.rotate-hint p {
  margin: 0;
  font-size: 14px;
  color: #d8ecff;
  letter-spacing: 1px;
}
.rotate-hint span {
  font-size: 11px;
  color: #5a9bd4;
}
@keyframes hintFade {
  from {
    opacity: 0;
    transform: translate(-50%, 8px);
  }
  to {
    opacity: 1;
    transform: translate(-50%, 0);
  }
}
</style>