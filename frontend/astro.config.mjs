import { defineConfig } from "astro/config";

import vue from "@astrojs/vue";

// https://astro.build/config
export default defineConfig({
  integrations: [vue()],
  vite: {
    optimizeDeps: {
      include: ["echarts", "zrender"],
    },
    ssr: {
      external: ["svgo"],
      noExternal: ["echarts", "zrender"],
    },
    build: {
      transpile: ["echarts", "zrender"],
    },
  },
});
