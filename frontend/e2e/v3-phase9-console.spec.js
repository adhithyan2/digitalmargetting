import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow } from './helpers.js';

// v3 Phase 9: staff console. Needs LASAK_DEMO_ACCOUNTS=true.
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

test('staff console: publish gate, preview, admin sections',
  async ({ page, request }, testInfo) => {
    const config = await (await request.get(
      'http://127.0.0.1:5000/api/lasak/demo-config')).json();
    test.skip(!config.demoEnabled, 'LASAK_DEMO_ACCOUNTS not enabled');
    await page.goto('/login');
    await page.getByRole('button', { name: 'Staff', exact: true })
      .click();
    await page.goto('/staff-console');
    await expect(page.getByRole('heading', { name: /staff console/i }))
      .toBeVisible({ timeout: 15000 });
    await expect(page.getByText(/topic publishing/i).first())
      .toBeVisible();
    await expect(page.getByText(/journey progress/i).first())
      .toBeVisible();
    await expectNoHorizontalOverflow(page);
    if (testInfo.project.name.includes('desktop')) {
      await page.screenshot({
        path: `${DEMO_DIR}/45-phase9-console.png`, fullPage: false });
    }
  });
