import tailwindcss from "@tailwindcss/vite";
import { tanstackRouter } from "@tanstack/router-plugin/vite";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "DEV_");
  const apiTarget = env.DEV_API_TARGET || "http://127.0.0.1:8000";
  return {
    plugins: [tanstackRouter({ target: "react" }), react(), tailwindcss()],
    resolve: { alias: { "@": new URL("./src", import.meta.url).pathname } },
    server: {
      host: "0.0.0.0",
      port: 3000,
      strictPort: true,
      allowedHosts: env.DEV_ALLOWED_HOST ? [env.DEV_ALLOWED_HOST] : undefined,
      proxy: Object.fromEntries(
        ["/api", "/docs", "/redoc", "/openapi.json"].map((path) => [
          path,
          apiTarget,
        ]),
      ),
    },
  };
});
