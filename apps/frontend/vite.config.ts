import react from "@vitejs/plugin-react";
import path from "path";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    host: true,
    port: 5173,
    proxy: {
      "/api": {
        target: process.env.VITE_DEV_API_PROXY ?? "http://localhost:8000",
        changeOrigin: true,
      },
      "/docs": {
        target: process.env.VITE_DEV_API_PROXY ?? "http://localhost:8000",
        changeOrigin: true,
      },
      "/openapi.json": {
        target: process.env.VITE_DEV_API_PROXY ?? "http://localhost:8000",
        changeOrigin: true,
      },
      "/redoc": {
        target: process.env.VITE_DEV_API_PROXY ?? "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
});
