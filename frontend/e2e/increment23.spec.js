import { test, expect } from './fixtures.js';
import {
  expectNoHorizontalOverflow, loginAsAdmin, loginAsStudent,
} from './helpers.js';

// Increment 23: message-match panel, M01 strategy lab, registry honesty.
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

// v3 Phase 3: /simulations redirects real students to Assignments;
// staff/admin keep the hub (registry honesty below, as admin). Strategy
// scoring is student-only, so it runs as the demo student (who keeps
// Simulator Explore) when demo accounts are enabled, else skips.
test('simulations hub: registry honesty (admin)', async ({ page }) => {
  await loginAsAdmin(page);
  await page.goto('/simulations');
  await expect(page.getByRole('heading', {
    name: 'Module 01 Business Strategy Lab',
  })).toBeVisible();

  const registry = page.getByLabel('Simulation registry');
  await registry.scrollIntoViewIfNeeded();
  await expect(registry.getByText(/playable/).first()).toBeVisible();
  await expect(registry.getByText('65 topic labs')).toBeVisible();
  await expect(registry.getByText('31 tools')).toBeVisible();
  await registry.getByRole('button', { name: 'Draft only' }).click();
  await expect(registry.getByText('AI Tutor (live AI answers)')).toBeVisible();
  await expectNoHorizontalOverflow(page);
});

test('google ads builder: landing message-match check', async ({ page }) => {
  await loginAsStudent(page);
  await page.goto('/simulate/google-ads');
  await expect(page.getByRole('heading', { name: 'Google Ads Simulator' }))
    .toBeVisible();
  await page.getByText('cotton kurtis for women', { exact: true }).first().click();
  await page.getByText('Cotton T-Shirts from ₹499', { exact: true }).click();
  await page.getByText('Free Shipping on Orders Over ₹999', { exact: true }).click();
  const panel = page.getByLabel('Landing page message match');
  await panel.scrollIntoViewIfNeeded();
  await panel.getByRole('button', { name: 'Check message match' }).click();
  await expect(page.getByLabel('Message match result')).toBeVisible();
  await expect(panel.getByText(/\/100/)).toBeVisible();
  await expect(panel.getByText(/Keyword relevance on page/)).toBeVisible();
  await expectNoHorizontalOverflow(page);
  if (process.env.DEMO_CAPTURE) {
    await panel.scrollIntoViewIfNeeded();
    await page.waitForTimeout(400);
    await page.screenshot({ path: `${DEMO_DIR}/32-message-match.png` });
  }
});

test('M01 strategy lab scoring (demo student)', async ({ page, request }) => {
  const config = await (await request.get(
    'http://127.0.0.1:5000/api/lasak/demo-config')).json();
  test.skip(!config.demoEnabled,
    'LASAK_DEMO_ACCOUNTS not enabled; strategy scoring is student-only');
  await page.goto('/login');
  await page.getByRole('button', { name: 'Student', exact: true }).click();
  await expect(page).toHaveURL(/\/assignments/);
  await page.goto('/simulators/practice/m01-strategy-lab');
  await expect(page.getByRole('heading', {
    name: 'Module 01 Business Strategy Lab',
  }).first()).toBeVisible();
  await page.getByLabel('3 · Target audience').fill(
    'Working women age 25-40 in Coimbatore who shop online for family '
    + 'clothing and value quality, honest prices and easy returns.');
  await page.getByRole('button', { name: 'Score my strategy' }).click();
  await expect(page.getByLabel('Strategy lab result')).toBeVisible();
  await expect(page.getByText(/stages with real depth/)).toBeVisible();
  await expectNoHorizontalOverflow(page);
});
