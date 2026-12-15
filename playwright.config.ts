import { defineConfig, devices } from '@playwright/test';

const url = 'http://localhost:8788';

// wrangler answers as framesmith.dev, the domain in wrangler.jsonc. This second server answers as a test address.
export const testAddress = 'http://localhost:8789';

// The tests run on the built site in Cloudflare's own runtime, so they see the real headers and the real 404.
export default defineConfig({
  testDir: 'tests',
  forbidOnly: true,
  use: { baseURL: url },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'] } },
    { name: 'phone', use: { ...devices['Pixel 7'] } },
  ],
  webServer: [
    { command: 'npx wrangler dev --port 8788', url, timeout: 120_000 },
    { command: 'npx wrangler dev --port 8789 --host framesmith-website.account.workers.dev', url: testAddress, timeout: 120_000 },
  ],
});
