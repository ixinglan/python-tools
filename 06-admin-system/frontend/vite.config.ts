import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

// Vite 开发服务器配置
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      // 前端请求 /api 时，Vite 自动转发到 FastAPI 后端
      // 这样开发时不需要处理跨域，和线上同源部署保持一致
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },
});
