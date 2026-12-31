import { test, expect } from './fixtures.js';
import { loginAsStudent, loginAsAdmin, expectNoHorizontalOverflow } from './helpers.js';

// Demo screenshot capture (Increment 19). Skipped unless DEMO_CAPTURE=1:
//   DEMO_CAPTURE=1 npx playwright test e2e/demo-capture.spec.js --project=desktop-1280
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

test('capture demo screenshots 21-26', async ({ page }) => {
  test.skip(!process.env.DEMO_CAPTURE, 'set DEMO_CAPTURE=1 to capture');
  test.setTimeout(180000);

  await loginAsStudent(page);

  // v3 Phase 3: /tools hub is staff/admin-only; student tool workspaces
  // remain directly reachable. Hub shot is captured as admin below.

  await page.goto('/tools/website-builder');
  await expect(page.getByRole('heading', { name: /Website Builder/ })).toBeVisible();
  await page.locator('#wb-headline').fill('Fresh bakes, delivered daily in Coimbatore');
  await page.waitForTimeout(400);
  await page.screenshot({ path: `${DEMO_DIR}/22-website-builder.png` });

  await page.goto('/tools/crm');
  await expect(page.getByRole('heading', { name: /CRM/ })).toBeVisible();
  await page.locator('#crm-name').fill('Priya — wedding cake enquiry');
  await page.getByRole('button', { name: 'Add lead' }).click();
  await page.waitForTimeout(400);
  await page.screenshot({ path: `${DEMO_DIR}/23-crm-kanban.png` });

  await page.goto('/tools/whatsapp');
  await expect(page.getByRole('heading', { name: /WhatsApp/ })).toBeVisible();
  await page.waitForTimeout(600);
  await page.screenshot({ path: `${DEMO_DIR}/24-whatsapp-simulator.png` });

  // Dark theme Assignments (student; theme lives in the profile menu).
  await page.goto('/assignments');
  await page.getByRole('button', { name: /Profile menu/ }).click();
  await page.getByRole('menuitem', { name: 'Toggle dark theme' }).click();
  await page.keyboard.press('Escape');
  await page.waitForTimeout(500);
  await page.screenshot({ path: `${DEMO_DIR}/26-dark-assignments.png` });
  await page.getByRole('button', { name: /Profile menu/ }).click();
  await page.getByRole('menuitem', { name: 'Toggle dark theme' }).click();
  await page.keyboard.press('Escape');

  // Tools Hub + staff assistant need staff/admin.
  await page.evaluate(() => localStorage.clear());
  await loginAsAdmin(page);
  await page.goto('/tools');
  await expect(page.getByRole('heading', { name: 'Tools Hub' })).toBeVisible();
  await expectNoHorizontalOverflow(page);
  await page.screenshot({ path: `${DEMO_DIR}/21-tools-hub.png`, fullPage: false });
  await page.goto('/staff-assistant');
  await page.waitForTimeout(1200);
  await page.screenshot({ path: `${DEMO_DIR}/25-staff-assistant.png` });
});

test('capture assignment map 27-28', async ({ page }) => {
  test.skip(!process.env.DEMO_CAPTURE, 'set DEMO_CAPTURE=1 to capture');
  test.setTimeout(120000);
  await loginAsStudent(page);
  await page.getByRole('link', { name: /^Continue / }).first().click();
  await expect(page).toHaveURL(/\/assignments\/\d+\/map$/);
  await expectNoHorizontalOverflow(page);
  await page.waitForTimeout(800);
  const suffix = page.viewportSize().width < 640 ? '28-world-map-mobile.png' : '27-world-map-upgrade.png';
  await page.screenshot({ path: `${DEMO_DIR}/${suffix}` });
});
