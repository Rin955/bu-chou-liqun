import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    // 开发环境下把 /api 代理到 Flask，避免跨域调试麻烦；
    // 生产构建则是静态文件，由 Flask 直接托管，没有代理。
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: 'dist',
    // 打包后的静态资源直接给 Flask 托管，路径用相对形式，便于任意端口部署
    assetsDir: 'assets',
    chunkSizeWarningLimit: 1500,
  },
})