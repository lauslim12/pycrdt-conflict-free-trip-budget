import { defineConfig } from "vite";

export default defineConfig(({ command }) => ({
  base: command === "build" ? "/static/" : "/", // FastAPI serves the build under `static` while the dev server serves from the root.
  build: {
    outDir: "../server/static",
    emptyOutDir: true,
  },
  server: {
    proxy: {
      // Websocket and API need to reach FastAPI but the dev server already serves `index.html` for any page path.
      "/ws": { target: "ws://localhost:8000", ws: true },
      "/api": "http://localhost:8000",
    },
  },
}));
