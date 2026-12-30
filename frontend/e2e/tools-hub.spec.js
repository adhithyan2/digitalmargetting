import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow, loginAsStudent } from './helpers.js';

test('tools hub lists 31 tools and website builder workspace saves', async ({ page }) => {
  await loginAsStudent(page);
  await page.goto('/tools');
  await expect(page.getByRole('heading', { name: 'Tools Hub' })).toBeVisible();
  await expect(page.getByText(/31 simulated marketing tool/)).toBeVisible();
  await expect(page.getByRole('heading', { name: /Phase 1/ })).toBeVisible();
  await expect(page.getByRole('heading', { name: /Phase 4/ })).toBeVisible();
  await expectNoHorizontalOverflow(page);

  await page.goto('/tools/website-builder');
  await expect(page.getByRole('heading', { name: /Website Builder/ })).toBeVisible();
  await page.locator('#wb-headline').fill('E2E Bakery Headline');
  await expect(page.getByLabel('Live preview')).toContainText('E2E Bakery Headline');
  await page.getByRole('button', { name: 'Save workspace' }).click();
  await expect(page.getByText(/Workspace saved/)).toBeVisible();
  await page.reload();
  await expect(page.locator('#wb-headline')).toHaveValue('E2E Bakery Headline');
  await expectNoHorizontalOverflow(page);
});

test('crm kanban and webhook tester workspaces respond', async ({ page }) => {
  await loginAsStudent(page);
  await page.goto('/tools/crm');
  await expect(page.getByRole('heading', { name: /CRM \/ Lead Dashboard/ })).toBeVisible();
  await page.locator('#crm-name').fill('E2E Lead');
  await page.getByRole('button', { name: 'Add lead' }).click();
  await expect(page.getByLabel('New leads')).toContainText('E2E Lead');

  await page.goto('/tools/webhook-tester');
  await page.getByRole('button', { name: /Send test webhook/ }).click();
  await expect(page.getByLabel('Webhook log')).toContainText('200 OK');
});
