import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow, loginAsStudent } from './helpers.js';

// Automated journey: map -> topic player, A Practice Tutorial /
// B Assignment Simulator only (Learn lessons removed).
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

async function openPlayer(page) {
  await loginAsStudent(page);
  const href = await page.getByRole('link', { name: /^Continue / })
    .first().getAttribute('href');
  await page.goto(href.replace('auto=1', 'auto=0'));
  await expect(page).toHaveURL(/\/assignments\/\d+\/map\?auto=0$/);
  await page.locator('[data-current="true"]').click();
  await page.getByRole('link', { name: /Start lesson|Continue lesson|Open topic|Revisit/ }).first().click();
  await expect(page).toHaveURL(/\/assignments\/\d+\/topics\/\d+$/);
}

test('player: practice/simulator stepper, no Learn lessons', async ({ page }) => {
  await openPlayer(page);
  await expect(page.getByRole('button', { name: /A\. Practice Tutorial/ }))
    .toBeVisible();
  await expect(page.getByRole('button', { name: /B\. Assignment Simulator/ }))
    .toBeVisible();
  await expect(page.getByRole('button', { name: /Learn/ })).toHaveCount(0);
  await expect(page.getByText(/Practice workspace|Guided practice tutorial/)
    .first()).toBeVisible();
  await expectNoHorizontalOverflow(page);
});

test('player: screenshot', async ({ page }, testInfo) => {
  await openPlayer(page);
  await expect(page.getByRole('button', { name: /A\. Practice Tutorial/ }))
    .toBeVisible();
  await page.evaluate(() => window.scrollTo(0, 0));
  const name = testInfo.project.name.includes('mobile')
    ? '40-phase5-player-mobile.png' : '39-phase5-player.png';
  await page.screenshot({ path: `${DEMO_DIR}/${name}` });
  await expectNoHorizontalOverflow(page);
});
