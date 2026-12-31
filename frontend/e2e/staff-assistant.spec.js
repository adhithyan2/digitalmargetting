import { test, expect } from './fixtures.js';
import { loginAsAdmin, loginAsStudent } from './helpers.js';

test('admin opens AI Staff Assistant and asks a question', async ({ page }) => {
  await loginAsAdmin(page);
  await page.goto('/staff-assistant');
  await expect(page.getByRole('heading', { name: 'AI Staff Assistant' })).toBeVisible();
  await expect(page.getByText(/Deterministic answers from real platform data/)).toBeVisible();
  await page.getByRole('button', { name: 'Ask' }).click();
  await expect(page.getByText(/Students needing practice|Platform data/)).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Course materials' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Batches' })).toBeVisible();
});

test('student lab difficulty + save progress + dark toggle', async ({ page }) => {
  await loginAsStudent(page);
  // v3 Phase 3: student theme toggle lives in the profile menu.
  await page.getByRole('button', { name: /Profile menu/ }).click();
  await page.getByRole('menuitem', { name: 'Toggle dark theme' }).click();
  await page.keyboard.press('Escape');
  await expect(page.locator('.lasak-root[data-theme="dark"]')).toBeVisible();
  await page.goto('/labs/m01-ecosystem-channel-builder');
  await expect(page.getByLabel('Lab difficulty')).toBeVisible();
  await page.getByLabel('Lab difficulty').selectOption('advanced');
  await page.getByRole('button', { name: 'Save progress' }).click();
  await expect(page.getByText(/Progress saved/)).toBeVisible();
});
