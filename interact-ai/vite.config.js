import { reactRouter } from "@react-router/dev/vite";
import { defineConfig } from "vite";
import tsconfigPaths from "vite-tsconfig-paths";

// Related: https://github.com/remix-run/remix/issues/2835#issuecomment-1144102176
// Replace the HOST env var with SHOPIFY_APP_URL so that it doesn't break the Vite server.
// The CLI will eventually stop passing in HOST,
// so we can remove this workaround after the next major release.
if (
  process.env.HOST &&
  (!process.env.SHOPIFY_APP_URL ||
    process.env.SHOPIFY_APP_URL === process.env.HOST)
) {
  process.env.SHOPIFY_APP_URL = process.env.HOST;
  delete process.env.HOST;
}

const host = new URL(process.env.SHOPIFY_APP_URL || "http://localhost")
  .hostname;
let hmrConfig;

if (host === "localhost") {
  hmrConfig = {
    protocol: "ws",
    host: "localhost",
    port: 64999,
    clientPort: 64999,
  };
} else {
  hmrConfig = {
    protocol: "wss",
    host: host,
    port: parseInt(process.env.FRONTEND_PORT) || 8002,
    clientPort: 443,
  };
}

export default defineConfig({
  // server: {
  //   host: "127.0.0.1",
  //   allowedHosts: [host],
  //   cors: {
  //     preflightContinue: true,
  //   },

  //   port: Number(process.env.PORT || 3000),
  //   strictPort: true,

  //   hmr: hmrConfig,

  //   // Keep Vite/React Router from watching backend/venv noise under the app root.
  //   watch: {
  //     ignored: [
  //       "**/.venv/**",
  //       "**/interact-(ai)/**",
  //       "**/interact-ai/**",
  //       "**/uploads/**",
  //       "**/.shopify/**",
  //     ],
  //   },

  //   fs: {
  //     allow: ["app", "node_modules"],
  //   },
  // },
    server: {
      host: "127.0.0.1",
      allowedHosts: [host],
      cors: { preflightContinue: true },
      port: Number(process.env.PORT || 3000),
      strictPort: true,
      hmr: hmrConfig,
      fs: { allow: ["app", "node_modules"] },
      // Browser is HTTPS (ngrok/Shopify); proxy FastAPI over same origin
      // so we avoid mixed-content blocks to http://localhost:8000.
      proxy: {
        "/api/agent": {
          target: process.env.BACKEND_URL || "http://127.0.0.1:8000",
          changeOrigin: true,
        },
        "/api/documents": {
          target: process.env.BACKEND_URL || "http://127.0.0.1:8000",
          changeOrigin: true,
        },
        "/api/auth": {
          target: process.env.BACKEND_URL || "http://127.0.0.1:8000",
          changeOrigin: true,
        },
        "/api/shop": {
          target: process.env.BACKEND_URL || "http://127.0.0.1:8000",
          changeOrigin: true,
        },
        "/api/internal": {
          target: process.env.BACKEND_URL || "http://127.0.0.1:8000",
          changeOrigin: true,
        },
        "/api/chat": {
          target: process.env.BACKEND_URL || "http://127.0.0.1:8000",
          changeOrigin: true,
        },
        "/api/widget": {
          target: process.env.BACKEND_URL || "http://127.0.0.1:8000",
          changeOrigin: true,
        },
      },
    },
  
  plugins: [reactRouter(), tsconfigPaths()],
  build: {
    assetsInlineLimit: 0,
  },
  optimizeDeps: {
    include: ["@shopify/app-bridge-react"],
  },
});
