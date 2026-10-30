import { resolve } from "node:path";
import { defineConfig } from "vite";

const root = import.meta.dirname;
const projectRoot = resolve(root, "../..");

const widgets = {
  chat: {
    entry: "src/chat/main.tsx",
    fileName: "chat.js",
    name: "InteractAiChat",
  },
  voice: {
    entry: "src/voice/main.tsx",
    fileName: "voice.js",
    name: "InteractAiVoice",
  },
} as const;

const widgetName = (process.env.WIDGET || "chat") as keyof typeof widgets;
const widget = widgets[widgetName] ?? widgets.chat;

export default defineConfig({
  publicDir: false,
  define: {
    "process.env.NODE_ENV": JSON.stringify("production"),
  },
  build: {
    // Full React bundles are hosted by the app (not theme extension assets).
    outDir: resolve(projectRoot, "public/widgets"),
    emptyOutDir: false,
    lib: {
      entry: resolve(root, widget.entry),
      name: widget.name,
      formats: ["iife"],
      fileName: () => widget.fileName,
    },
    rollupOptions: {
      output: {
        inlineDynamicImports: true,
        entryFileNames: widget.fileName,
      },
    },
  },
  esbuild: {
    jsx: "automatic",
  },
});
