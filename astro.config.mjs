// @ts-check
import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://framesmith.dev',
  output: 'static',
  // Keep every style and script in a file: the security policy in public/_headers allows no inline code.
  build: { inlineStylesheets: 'never' },
  vite: { build: { assetsInlineLimit: 0 } },
});
