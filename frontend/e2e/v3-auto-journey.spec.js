import { test, expect } from './fixtures.js';
import { loginAsStudent } from './helpers.js';

// Automated journey (owner): Continue -> world map marker travels
// ~2s -> practice opens automatically, no clicking. Stop auto
// keeps manual browsing.
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

test('auto: map animates then practice opens by itself', async ({ page }, testInfo) => {
  await loginAsStudent(page);
  await page.getByRole('link', { name: /^Continue / }).first().click();
  await expect(page).toHaveURL(/\/assignments\/\d+\/map\?auto=1$/);
  await expect(page.locator('[data-stop-auto]')).toBeVisible();
  await expect(page.locator('[data-auto-marker]')).toBeVisible();
  const name = testInfo.project.name.includes('mobile')
    ? '51-auto-map-mobile.png' : '51-auto-map.png';
  await page.screenshot({ path: `${DEMO_DIR}/${name}` });
  // No clicks: practice workspace (lab or topic practice) auto-opens.
  await expect(page).toHaveURL(/\/(labs\/|assignments\/\d+\/topics\/)/,
    { timeout: 15000 });
});

test('auto: Stop auto stays on manual map', async ({ page }) => {
  await loginAsStudent(page);
  const href = await page.getByRole('link', { name: /^Continue / })
    .first().getAttribute('href');
  await page.goto(href);
  await page.locator('[data-stop-auto]').click();
  await expect(page).toHaveURL(/\/map\?auto=0$/);
  await page.waitForTimeout(3000);
  await expect(page).toHaveURL(/\/map\?auto=0$/);
  await expect(page.locator('[data-module-node]')).toHaveCount(18);
});
