import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow } from './helpers.js';

// Increment 20: one-tap demo login + onboarding checklist.
// Needs backend started with LASAK_DEMO_ACCOUNTS=true (seed creates the
// demo accounts); skips cleanly when demo mode is off.
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

test('demo login buttons and onboarding checklist', async ({ page, request }) => {
  const config = await (await request.get(
    'http://127.0.0.1:5000/api/lasak/demo-config')).json();
  test.skip(!config.demoEnabled, 'LASAK_DEMO_ACCOUNTS not enabled');

  await page.goto('/login');
  await expect(page.getByText('Try LASAK EDU instantly')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Student', exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Staff', exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Admin', exact: true })).toBeVisible();
  await expectNoHorizontalOverflow(page);
  if (process.env.DEMO_CAPTURE) {
    await page.screenshot({ path: `${DEMO_DIR}/29-demo-login.png` });
  }

  await page.getByRole('button', { name: 'Student', exact: true }).click();
  await expect(page).toHaveURL(/\/dashboard/);
  await expect(page.getByText('Your first steps')).toBeVisible();
  await expect(page.getByText('Set your practice brand')).toBeVisible();
  await expect(page.getByText('Visit the Tools Hub')).toBeVisible();
  await expectNoHorizontalOverflow(page);
  if (process.env.DEMO_CAPTURE) {
    await page.screenshot({ path: `${DEMO_DIR}/30-onboarding.png` });
  }

  // Demo student: every module unlocked for testing (World Map +
  // Simulator Explore have no locked cards).
  expect(config.studentAllUnlocked).toBe(true);
  await page.goto('/map');
  await expect(page.getByText('World Map').first()).toBeVisible();
  await expect(page.locator('text=/Locked/')).toHaveCount(0);
  await page.goto('/simulators');
  await expect(page.getByText(/109|simulators/i).first()).toBeVisible();
  await expect(page.locator('text=Complete the previous')).toHaveCount(0);
  await expectNoHorizontalOverflow(page);
});
