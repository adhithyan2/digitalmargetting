import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow, loginAsStudent } from './helpers.js';

// v3 Phase 5: map -> topic player, A Learn / B Practice / C Simulate
// stepper with server gating, Prev/Next blocks, resume position.
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

async function openPlayer(page) {
  await loginAsStudent(page);
  await page.getByRole('link', { name: /^Continue / }).first().click();
  await expect(page).toHaveURL(/\/assignments\/\d+\/map$/);
  await page.locator('[data-current="true"]').click();
  await page.getByRole('link', { name: /Continue lesson|Open topic|Revisit/ }).first().click();
  await expect(page).toHaveURL(/\/assignments\/\d+\/topics\/\d+$/);
}

test('player: stepper, gated sections, learn blocks prev/next', async ({ page }) => {
  await openPlayer(page);
  await expect(page.getByRole('button', { name: /A\. Learn/ })).toBeVisible();
  const practice = page.getByRole('button', { name: /B\. Practice/ });
  const simulate = page.getByRole('button', { name: /C\. Simulate/ });
  // Fresh student: Practice/Simulate locked until Learn/Practice done.
  // (Shared e2e student may already have progressed; then they are open.)
  await expect(page.getByText(/Block \d+ of \d+/)).toBeVisible();
  await expect(page.getByText(/Draft content/)).toBeVisible();
  await expect(page.getByText(/Source: Student Learning Guide/)).toBeVisible();
  if (await practice.isDisabled()) {
    await expect(simulate).toBeDisabled();
  }
  const before = await page.getByText(/Block \d+ of \d+/).textContent();
  const next = page.getByRole('button', { name: /Next/ });
  if (await next.isVisible().catch(() => false)) {
    await next.click();
    await expect(page.getByText(/Block \d+ of \d+/))
      .not.toHaveText(before || '');
    await page.getByRole('button', { name: /Previous/ }).click();
    await expect(page.getByText(before || '')).toBeVisible();
  }
  await expectNoHorizontalOverflow(page);
});

test('player: screenshot', async ({ page }, testInfo) => {
  await openPlayer(page);
  await expect(page.getByText(/Block \d+ of \d+/)).toBeVisible();
  await page.evaluate(() => window.scrollTo(0, 0));
  const name = testInfo.project.name.includes('mobile')
    ? '40-phase5-player-mobile.png' : '39-phase5-player.png';
  await page.screenshot({ path: `${DEMO_DIR}/${name}` });
  await expectNoHorizontalOverflow(page);
});
