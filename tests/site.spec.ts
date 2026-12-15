import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

const pages = [
  { path: '/', status: 200 },
  { path: '/no-such-page', status: 404 },
];

for (const { path, status } of pages) {
  test.describe(path, () => {
    test(`answers ${status}, from this site only, with no cookies and no errors`, async ({ page, context, baseURL }) => {
      const outside: string[] = [];
      const errors: string[] = [];

      page.on('request', (request) => {
        if (!request.url().startsWith(baseURL!)) outside.push(request.url());
      });
      page.on('pageerror', (error) => errors.push(error.message));
      page.on('console', (message) => {
        // Chrome logs the 404 page's own status as an error.
        if (message.type() === 'error' && !message.text().includes(`status of ${status}`)) errors.push(message.text());
      });

      const response = await page.goto(path, { waitUntil: 'networkidle' });

      expect(response?.status()).toBe(status);
      expect(outside).toEqual([]);
      expect(errors).toEqual([]);
      expect(await context.cookies()).toEqual([]);
    });

    test('loads both typefaces', async ({ page }) => {
      await page.goto(path);

      const loaded = await page.evaluate(async () => {
        await document.fonts.ready;

        return [...document.fonts].filter((font) => font.status === 'loaded').map((font) => font.family.replaceAll('"', ''));
      });

      expect(loaded.sort()).toEqual(['Hanken Grotesk', 'Saira Condensed']);
    });

    test('passes the automated accessibility checks', async ({ page }) => {
      await page.goto(path);

      const { violations } = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']).analyze();

      expect(violations).toEqual([]);
    });

    test('fits every screen without scrolling sideways', async ({ page }) => {
      await page.goto(path);

      for (const width of [320, 390, 600, 768, 991, 1100, 1300, 1440, 1920]) {
        await page.setViewportSize({ width, height: 900 });
        const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);

        expect(overflow, `at ${width}px`).toBe(0);
      }
    });

    test('has no broken internal links or anchors', async ({ page, request, baseURL }) => {
      await page.goto(path);

      const hrefs = await page.locator('a[href]').evaluateAll((links) => links.map((link) => (link as HTMLAnchorElement).href));

      for (const href of hrefs.filter((link) => link.startsWith(baseURL!))) {
        const { hash } = new URL(href);
        const response = await request.get(href);

        expect(response.status(), href).toBe(200);
        if (hash) expect(await response.text(), href).toContain(`id="${hash.slice(1)}"`);
      }
    });
  });
}

test('keeps workers.dev addresses out of search engines, and framesmith.dev in', async ({ request }) => {
  const robots = async (path: string, host: string) => (await request.get(path, { headers: { host } })).headers()['x-robots-tag'];

  for (const { path } of pages) {
    expect(await robots(path, 'framesmith-website.account.workers.dev')).toBe('noindex');
    expect(await robots(path, 'branch-framesmith-website.account.workers.dev')).toBe('noindex');
    expect(await robots(path, 'framesmith.dev')).toBeUndefined();
  }
});
