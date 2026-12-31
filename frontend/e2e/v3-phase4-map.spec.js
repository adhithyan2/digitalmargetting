import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow, loginAsStudent } from './helpers.js';

// Module-level automated world map (owner video reference): 18 module
// nodes on a winding bottom-up path, phase bands, START/FINISH,
// current auto-highlighted; clicking a module opens its topic list.
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

async function openMap(page) {
  await loginAsStudent(page);
  await page.getByRole('link', { name: /^Continue / }).first().click();
  await expect(page).toHaveURL(/\/assignments\/\d+\/map$/);
  await expect(page.locator('[data-module-node]')).toHaveCount(18);
}

test('map: 18 module nodes, phase bands, start/finish, current', async ({ page }) => {
  await openMap(page);
  await expect(page.getByText(/START/i).first()).toBeAttached();
  await expect(page.getByText(/FINISH/i).first()).toBeAttached();
  for (const phase of [1, 2, 3, 4]) {
    await expect(page.getByText(new RegExp(`PHASE ${phase}`, 'i')).first())
      .toBeAttached();
  }
  await expect(page.getByText('You are here')).toBeVisible();
  await expect(page.locator('[data-current="true"]')).toHaveCount(1);
  await expect(page.getByText(/topics completed/)).toBeVisible();
  await expect(page.getByText(/reward points/)).toBeVisible();
  // Dashed path must wind through alternating node centers, not run as
  // a straight spine: its x coordinates span a wide range.
  const pathD = await page.locator('[data-map-path]').getAttribute('d');
  const xs = [...pathD.matchAll(/[MC] ([\d.]+) /g)].map((m) => Number(m[1]));
  expect(Math.max(...xs) - Math.min(...xs)).toBeGreaterThan(60);
  await expectNoHorizontalOverflow(page);
});

test('map: module click opens topic list, topic opens player', async ({ page }) => {
  await openMap(page);
  await page.locator('[data-current="true"]').click();
  await expect(page).toHaveURL(/\/assignments\/\d+\/modules\/\d+$/);
  await expect(page.getByRole('heading', { name: 'Guided Simulator Practice' }))
    .toBeVisible();
  await expect(page.getByRole('heading', { name: 'Staff Assignment' }))
    .toBeVisible();
  await expect(page.getByRole('heading', { name: 'Topics in this module' }))
    .toBeVisible();
  await page.getByRole('link', { name: /Start lesson|Continue lesson|Open topic|Revisit/ })
    .first().click();
  await expect(page).toHaveURL(/\/assignments\/\d+\/topics\/\d+/);
});

test('map: keyboard arrows move through module nodes', async ({ page }) => {
  await openMap(page);
  const nodes = page.locator('[data-module-node]');
  await nodes.first().focus();
  await page.keyboard.press('ArrowUp');
  const label = await nodes.nth(1).getAttribute('aria-label');
  await expect(page.locator(':focus')).toHaveAttribute('aria-label', label);
});

test('map: screenshot', async ({ page }, testInfo) => {
  await openMap(page);
  await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
  const name = testInfo.project.name.includes('mobile')
    ? '50-module-map-mobile.png' : '50-module-map.png';
  await page.screenshot({ path: `${DEMO_DIR}/${name}` });
  await expectNoHorizontalOverflow(page);
});
