import { defineConfig } from "astro/config";

// Static HTML for Cloudflare Pages. No adapter, no server.
export default defineConfig({
  output: "static",
  compressHTML: true,
  build: {
    inlineStylesheets: "always",
  },
});
