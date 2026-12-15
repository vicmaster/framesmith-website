import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import { analytics } from '../src/analytics';

const pages = [
  { path: '/', status: 200 },
  { path: '/no-such-page', status: 404 },
];

for (const { path, status } of pages) {
  test.describe(path, () => {
    test(`answers ${status}, with no cookies, no other sites and no errors`, async ({ page, context, baseURL }) => {
      const outside: string[] = [];
      const errors: string[] = [];

      // The analytics script is the one outside request. Stand in for it, so the tests never reach Umami.
      await page.route(analytics.script, (route) => route.fulfill({ contentType: 'text/javascript', body: '' }));
      page.on('request', (request) => {
        if (!request.url().startsWith(baseURL!) && request.url() !== analytics.script) outside.push(request.url());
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

test('tells search engines and link previews about the home page', async ({ page, request }) => {
  await page.goto('/');
  const content = (selector: string) => page.locator(selector).getAttribute('content');

  await expect(page.locator('link[rel="canonical"]')).toHaveAttribute('href', 'https://framesmith.dev/');
  expect((await content('meta[name="description"]'))!.length).toBeLessThanOrEqual(160);

  expect(await content('meta[property="og:image"]')).toBe('https://framesmith.dev/share.png');
  const picture = await (await request.get('/share.png')).body();
  expect([picture.readUInt32BE(16), picture.readUInt32BE(20)]).toEqual([1200, 630]);

  expect(await (await request.get('/robots.txt')).text()).toContain('Sitemap: https://framesmith.dev/sitemap.xml');
  expect(await (await request.get('/sitemap.xml')).text()).toContain('<loc>https://framesmith.dev/</loc>');
});

test('keeps the 404 out of search engines', async ({ page }) => {
  await page.goto('/no-such-page');

  await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex');
  await expect(page.locator('link[rel="canonical"]')).toHaveCount(0);
});

test('never lets a browser keep a missing file', async ({ request }) => {
  for (const path of ['/_astro/not-there.webp', '/not-there']) {
    const response = await request.get(path);

    expect(response.status()).toBe(404);
    expect(response.headers()['cache-control'] ?? '', path).not.toMatch(/immutable|max-age=[1-9]/);
  }
});

test('has no broken pictures', async ({ page }) => {
  for (const { path } of pages) {
    await page.goto(path);

    const broken = await page.evaluate(async () => {
      for (const image of document.images) image.loading = 'eager';
      const results = await Promise.allSettled([...document.images].map((image) => image.decode()));

      return [...document.images].filter((image, index) => results[index].status === 'rejected' && getComputedStyle(image).display !== 'none').map((image) => image.currentSrc);
    });

    expect(broken, path).toEqual([]);
  }
});
