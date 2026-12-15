import { expect, test, type Page } from '@playwright/test';
import { analytics } from '../src/analytics';

type Counted = { event: string; data?: Record<string, string> };

declare global {
  interface Window {
    counted: Counted[];
    umami?: { track: (event: string, data?: Record<string, string>) => void };
  }
}

const copyButtons = (page: Page) => page.locator('[data-command]').getByRole('button');

test.beforeEach(async ({ context }) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
});

test('counts framesmith.dev only, and leaves search terms out', async ({ page }) => {
  await page.route(analytics.script, (route) => route.fulfill({ contentType: 'text/javascript', body: '' }));
  await page.goto('/');
  const script = page.locator(`script[src="${analytics.script}"]`);

  await expect(script).toHaveAttribute('data-website-id', analytics.websiteId);
  await expect(script).toHaveAttribute('data-domains', 'framesmith.dev');
  await expect(script).toHaveAttribute('data-exclude-search', 'true');
});

test.describe('with the analytics script', () => {
  test.beforeEach(async ({ page }) => {
    await page.route(analytics.script, (route) => route.fulfill({ contentType: 'text/javascript', body: '' }));
    await page.addInitScript(() => {
      window.counted = [];
      window.umami = { track: (event, data) => void window.counted.push({ event, data }) };
      // Stay on the page when a link is clicked.
      window.addEventListener('click', (click) => click.preventDefault());
    });
    await page.goto('/');
  });

  test('counts a copy once for each place, however often it is clicked', async ({ page }) => {
    for (const button of await copyButtons(page).all()) {
      await button.dblclick();
      await button.click();
    }

    expect(await page.evaluate(() => window.counted)).toEqual([
      { event: 'copy-install', data: { location: 'first-screen' } },
      { event: 'copy-install', data: { location: 'end' } },
    ]);
  });

  test('counts the Cursor, VS Code and GitHub links', async ({ page }) => {
    const count = async (name: string) => {
      const matches = await page.getByRole('link', { name, exact: true }).all();
      for (const link of matches) await link.click();

      return matches.length;
    };

    expect(await count('Add to Cursor')).toBe(2);
    expect(await count('Add to VS Code')).toBe(2);
    expect(await count('GitHub')).toBe(2);
    expect(await count('Read the code on GitHub')).toBe(1);
    expect(await count('How it works')).toBe(1);

    const events = await page.evaluate(() => window.counted.map(({ event }) => event));
    expect(events).toEqual([
      ...Array(2).fill('cursor-button'),
      ...Array(2).fill('vscode-button'),
      ...Array(3).fill('github-link'),
    ]);
  });
});

for (const [name, umami] of [
  ['is blocked', undefined],
  ['is broken', 'throws'],
] as const) {
  test(`copying works when the analytics script ${name}`, async ({ page }) => {
    await page.route(analytics.script, (route) => route.abort());
    if (umami) {
      await page.addInitScript(() => {
        window.umami = {
          track: () => {
            throw new Error('broken');
          },
        };
      });
    }
    await page.goto('/');

    await copyButtons(page).first().click();

    await expect(copyButtons(page).first()).toHaveText('Copied');
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe('npx framesmith install');
  });
}
