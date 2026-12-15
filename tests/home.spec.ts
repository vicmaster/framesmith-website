import { expect, test, type Page } from '@playwright/test';
import { links } from '../src/links';

const COMMAND = 'npx framesmith install';

const command = (page: Page, index: number) => {
  const box = page.locator('[data-command]').nth(index);

  return { code: box.locator('code'), button: box.getByRole('button'), status: box.getByRole('status') };
};

for (const [index, place] of ['first screen', 'end'].entries()) {
  test.describe(`the command on the ${place}`, () => {
    test('copies, says so, and goes back', async ({ page, context }) => {
      await context.grantPermissions(['clipboard-read', 'clipboard-write']);
      await page.goto('/');
      const { button, status } = command(page, index);

      await expect(button).toHaveText('Copy');
      await button.click();

      await expect(button).toHaveText('Copied');
      await expect(status).toHaveText('Copied');
      expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(COMMAND);
      await expect(button).toHaveText('Copy', { timeout: 3000 });
      await expect(status).toHaveText('');
    });

    test('is selected, with the keys to press, when the browser blocks the copy', async ({ page }) => {
      await page.addInitScript(() => {
        navigator.clipboard.writeText = () => Promise.reject(new Error('blocked'));
      });
      await page.goto('/');
      const { button, status } = command(page, index);

      await button.click();

      await expect(button).toHaveText(/^Press (Ctrl\+|⌘)C$/);
      await expect(status).toContainText('The command is selected');
      expect(await page.evaluate(() => getSelection()?.toString())).toBe(COMMAND);

      await page.evaluate(() => document.dispatchEvent(new Event('copy')));
      await expect(button).toHaveText('Copied');
    });
  });
}

test.describe('without JavaScript', () => {
  test.use({ javaScriptEnabled: false });

  test('shows the command as text, and no button that does nothing', async ({ page }) => {
    await page.goto('/');

    for (const index of [0, 1]) {
      const { code, button } = command(page, index);
      await expect(code).toHaveText(COMMAND);
      await expect(code).toBeVisible();
      await expect(button).toBeHidden();
    }
  });
});

test('the Cursor and VS Code buttons set up npx -y framesmith', () => {
  const server = { command: 'npx', args: ['-y', 'framesmith'] };
  const cursor = new URL(links.cursor).searchParams;
  const vscode = new URL(links.vscode).searchParams.get('url')!;

  expect(cursor.get('name')).toBe('framesmith');
  expect(JSON.parse(atob(cursor.get('config')!))).toEqual(server);
  expect(JSON.parse(decodeURIComponent(vscode.replace('vscode:mcp/install?', '')))).toEqual({ name: 'framesmith', type: 'stdio', ...server });
});

const firstScreens = [
  { width: 390, height: 844, shows: ['h1', '[data-command]'] },
  { width: 1440, height: 900, shows: ['h1', '[data-command]', 'figure img'] },
];

for (const { width, height, shows } of firstScreens) {
  test(`the first screen at ${width}×${height} shows what it should`, async ({ page }) => {
    await page.setViewportSize({ width, height });
    await page.goto('/');

    for (const selector of shows) {
      await expect(page.locator(selector).first(), selector).toBeInViewport({ ratio: selector === 'figure img' ? 0.9 : 1 });
    }
  });
}

test('links and buttons are big enough to tap on a phone', async ({ page, isMobile }) => {
  test.skip(!isMobile, 'phones only');
  await page.goto('/');

  // A link inside a sentence is exempt in WCAG 2.2.
  for (const target of await page.locator('button, a:not(p a)').all()) {
    const box = await target.boundingBox();
    expect(Math.round(box?.height ?? 0), await target.innerText()).toBeGreaterThanOrEqual(44);
  }
});
