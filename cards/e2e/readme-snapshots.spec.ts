import { expect, test, type Page } from '@playwright/test';
import { preview } from './preview';

test.describe.configure({ mode: 'serial' });
test.use({ viewport: { width: 1200, height: 1000 }, reducedMotion: 'reduce', timezoneId: 'UTC' });

async function prepareCards(page: Page, wide = false) {
  if (wide) await page.setViewportSize({ width: 1600, height: 1000 });
  await preview(page, true);
  await page.evaluate((wide) => {
    document.querySelector('main')!.style.maxWidth = wide ? '1500px' : '1100px';
    const grid = document.querySelector('flowio-pool-card')!.parentElement!;
    grid.style.cssText = 'display:block;align-items:start';
  }, wide);
  await page.evaluate(async () => { await document.fonts.ready; });
  await page.mouse.move(0, 0);
}

test('README pool-card snapshot @readme-snapshot', async ({ page }) => {
  await prepareCards(page, true);
  await expect(page.locator('flowio-pool-card')).toHaveScreenshot('flowio-pool-card.png', { animations: 'disabled', caret: 'hide' });
});

test('README history-card snapshot @readme-snapshot', async ({ page }) => {
  await prepareCards(page);
  await expect(page.locator('flowio-history-card')).toHaveScreenshot('flowio-history-card.png', { animations: 'disabled', caret: 'hide', maxDiffPixelRatio: 0.012 });
});

test('README pool-card dark snapshot @readme-snapshot', async ({ page }) => {
  await prepareCards(page, true);
  await page.locator('#theme').click();
  await expect(page.locator('flowio-pool-card')).toHaveScreenshot('flowio-pool-card-dark.png', { animations: 'disabled', caret: 'hide' });
});

test('README history-card dark snapshot @readme-snapshot', async ({ page }) => {
  await prepareCards(page);
  await page.locator('#theme').click();
  await expect(page.locator('flowio-history-card')).toHaveScreenshot('flowio-history-card-dark.png', { animations: 'disabled', caret: 'hide', maxDiffPixelRatio: 0.012 });
});
