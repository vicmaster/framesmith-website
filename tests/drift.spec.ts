import { spawnSync } from 'node:child_process';
import { chromium, expect, test } from '@playwright/test';

const pages = [
  { canvas: 'Home', id: 'QYIZaMg9A8', path: '/' },
  { canvas: 'Home · 404', id: 'Vz_CrZB-Be', path: '/no-such-page' },
];

const oneLine = (text: string) => text.replace(/\s+/g, ' ').trim();

for (const { canvas, id, path } of pages) {
  test(`${path} matches its canvas, ${canvas}`, async ({ page, baseURL, isMobile }) => {
    test.skip(isMobile, 'the canvases are drawn at desktop width');
    test.setTimeout(60_000);

    const { stdout, stderr } = spawnSync('npx', ['framesmith', 'check-drift', id, '--url', baseURL + path, '--json'], {
      encoding: 'utf8',
      env: { ...process.env, PUPPETEER_EXECUTABLE_PATH: chromium.executablePath() },
    });
    expect(stdout, stderr).toContain('{');
    const { findings } = JSON.parse(stdout.slice(stdout.indexOf('{'))) as { findings: { severity: string; detail: string }[] };

    await page.goto(path);
    const shown = oneLine(await page.locator('body').innerText());

    // framesmith 2.9.0 reports a sentence as missing when the page has a line break or a link inside it,
    // or a paragraph of the same style next to it. So look for the sentence before believing it.
    const drift = findings.filter(({ severity, detail }) => {
      const sentence = detail.match(/^Canvas text "([\s\S]+)" does not appear on the page\.$/)?.[1];

      return severity !== 'info' && !(sentence && shown.includes(oneLine(sentence)));
    });

    expect(drift).toEqual([]);
  });
}
