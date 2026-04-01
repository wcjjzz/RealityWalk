import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// GitHub Pages 项目站点需要设置 base 为仓库名
// 仓库地址：https://github.com/wcjjzz/RealityWalk
export default defineConfig({
  base: '/RealityWalk/',
  plugins: [vue()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})