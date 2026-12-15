import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// https://vite.dev/config/
export default defineConfig({
  devtools: {
    // Remove this `apply` property to enable devtools for build as well
    apply: "serve",
  },
  plugins: [react()],
  server: {
    host: "0.0.0.0",
    port: 3000,
    strictPort: true,
    // Handy later: browser calls /api/* -> Vite proxies to FastAPI container
    proxy: {
      "/api": {
        target: "http://server:8000",
        changeOrigin: true,
      },
    },
  },
});