import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow, loginAsStudent } from './helpers.js';

// v3 Phase 4: interactive adventure World Map inside the assignment:
// Start -> 63 topic level nodes in 4 phase regions -> Finish, server
// states, locked requirement, current marker + Continue, keyboard
// order, vertical mobile path.
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

async function openMap(page) {
  await loginAsStudent(page);
  await page.getByRole('link', { name: /^Continue / }).first().click();
  await expect(page).toHaveURL(/\/assignments\/\d+\/map$/);
  await expect(page.getByText('Start', { exact: true })).toBeVisible();
}

test('map: start, 63 levels, phase regions, finish, states', async ({ page }) => {
  await openMap(page);
  await expect(page.getByText(/Finish — Final Capstone/)).toBeAttached();
  for (const phase of [1, 2, 3, 4]) {
    await expect(page.getByRole('heading', { name: new RegExp(`^Phase ${phase} ·`) }))
      .toBeAttached();
  }
  const nodes = page.locator('.journey-node');
  await expect(nodes).toHaveCount(63);
  await expect(page.getByText('Level 1 ·', { exact: false }).first()).toBeVisible();
  await expect(page.getByText('Level 63 ·', { exact: false })).toBeAttached();
  // Current node: avatar marker + Continue into the topic.
  await expect(page.getByText('You are here')).toBeVisible();
  const current = page.locator('[data-current="true"]');
  await expect(current.getByRole('link', { name: /^Continue: Level/ }))
    .toBeVisible();
  // Locked nodes show the requirement and cannot be opened.
  const locked = page.locator('.journey-node[data-state="locked"]').first();
  await expect(locked.getByText(/Complete .* first/)).toBeVisible();
  await expect(locked.getByRole('button', { name: /is locked/ })).toHaveAttribute('aria-disabled', 'true');
  await expect(locked.getByRole('link')).toHaveCount(0);
  // Progress + rewards header from the server.
  await expect(page.getByText(/topics completed/)).toBeVisible();
  await expect(page.getByText(/reward points/)).toBeVisible();
  await expect(page.getByText(/XP earned/)).toBeVisible();
  await expectNoHorizontalOverflow(page);
});

test('map: keyboard arrows move through nodes in order', async ({ page }) => {
  await openMap(page);
  const focusables = page.locator('[data-journey-node]');
  await focusables.first().focus();
  await page.keyboard.press('ArrowDown');
  const secondLabel = await focusables.nth(1).getAttribute('aria-label');
  await expect(page.locator(':focus')).toHaveAttribute('aria-label', secondLabel);
  await page.keyboard.press('ArrowUp');
  const firstLabel = await focusables.first().getAttribute('aria-label');
  await expect(page.locator(':focus')).toHaveAttribute('aria-label', firstLabel);
});

test('map: Continue opens the topic with assignment context', async ({ page }) => {
  await openMap(page);
  await page.locator('[data-current="true"]')
    .getByRole('link', { name: /^Continue: Level/ }).click();
  await expect(page).toHaveURL(/\/assignments\/\d+\/topics\/\d+/);
});

test('map: screenshot', async ({ page }, testInfo) => {
  await openMap(page);
  await page.evaluate(() => window.scrollTo(0, 0));
  const name = testInfo.project.name.includes('mobile')
    ? '38-phase4-map-mobile.png' : '37-phase4-map.png';
  await page.screenshot({ path: `${DEMO_DIR}/${name}` });
  await expectNoHorizontalOverflow(page);
});
