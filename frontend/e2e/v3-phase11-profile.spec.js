import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow, loginAsStudent } from './helpers.js';

const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

test('profile sections + balance match', async ({ page }, testInfo) => {
  await loginAsStudent(page);
  await page.goto('/profile');
  await expect(page.getByText(/Simulation performance/i).first())
    .toBeVisible({ timeout: 15000 });
  await expect(page.getByText(/Certificates/i).first()).toBeVisible();
  await expect(page.getByText(/Assignment history/i).first()).toBeVisible();
  if (!testInfo.project.name.includes('mobile')) {
    await page.screenshot({ path: `${DEMO_DIR}/47-phase11-profile.png` });
  }
  await expectNoHorizontalOverflow(page);
  await page.goto('/balance');
  await expect(page.getByRole('heading', { name: /Rewards Balance/ }))
    .toBeVisible();
  await expect(page.getByText(/XP/).first()).toBeVisible();
  if (!testInfo.project.name.includes('mobile')) {
    await page.screenshot({ path: `${DEMO_DIR}/48-phase11-balance.png` });
  }
  await expectNoHorizontalOverflow(page);
});
