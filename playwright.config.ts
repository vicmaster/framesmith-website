import { defineConfig, devices } from '@playwright/test';

const url = 'http://localhost:8788';

// The tests run on the built site in Cloudflare's own runtime, so they see the real headers and the real 404.
export default defineConfig({
  testDir: 'tests',
  forbidOnly: true,
  use: { baseURL: url },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'] } },
    { name: 'phone', use: { ...devices['Pixel 7'] } },
  ],
  webServer: {
    command: 'npm run build && npx wrangler dev --port 8788',
    url,
    timeout: 120_000,
  },
});
