import { spawnSync } from 'node:child_process';
import { chromium, expect, test } from '@playwright/test';

const pages = [
  { canvas: 'Home', id: 'QYIZaMg9A8', path: '/' },
  { canvas: 'Home · 404', id: 'Vz_CrZB-Be', path: '/no-such-page' },
];

for (const { canvas, id, path } of pages) {
  test(`${path} matches its canvas, ${canvas}`, async ({ baseURL, isMobile }) => {
    test.skip(isMobile, 'the canvases are drawn at desktop width');
    test.setTimeout(60_000);

    const { stdout, stderr } = spawnSync('npx', ['framesmith', 'check-drift', id, '--url', baseURL + path, '--json'], {
      encoding: 'utf8',
      env: { ...process.env, PUPPETEER_EXECUTABLE_PATH: chromium.executablePath() },
    });
    expect(stdout, stderr).toContain('{');
    const { findings } = JSON.parse(stdout.slice(stdout.indexOf('{'))) as { findings: { severity: string }[] };

    expect(findings.filter(({ severity }) => severity !== 'info')).toEqual([]);
  });
}
