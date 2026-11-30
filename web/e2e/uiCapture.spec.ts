import { test, expect, type Page } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';

/**
 * Screenshot capture for UI audit. Only runs when UI_SHOT_SET is set
 * (e.g. UI_SHOT_SET=ui-before or ui-after). Skipped in the normal gate run.
 */
const SHOT_SET = process.env.UI_SHOT_SET;
const OUT_DIR = SHOT_SET
  ? path.resolve(process.cwd(), '..', 'reports', 'screenshots', SHOT_SET)
  : '';

const VIEWPORTS = [
  { name: 'phone', width: 390, height: 844 },
  { name: 'desktop', width: 1280, height: 800 },
] as const;

const ROUTES = [
  { name: 'home', path: '/home' },
  { name: 'district', path: '/district' },
  { name: 'curriculum', path: '/lessons' },
  { name: 'lesson', path: '/lesson/lang.l0.urdu.01' },
  { name: 'business', path: '/business' },
  { name: 'health', path: '/health' },
  { name: 'placement', path: '/placement' },
  { name: 'review', path: '/review' },
  { name: 'settings', path: '/settings' },
] as const;

async function shootAllLangs(page: Page, name: string, vp: string) {
  for (const code of ['en', 'ur', 'sd'] as const) {
    await page.getByTestId(`lang-btn-${code}`).click();
    await page.waitForTimeout(150);
    await page.screenshot({ path: path.join(OUT_DIR, `${vp}-${name}-${code}.png`), fullPage: true });
  }
  await page.getByTestId('lang-btn-en').click();
}

test.describe('UI audit screenshot capture', () => {
  test.skip(!SHOT_SET, 'Set UI_SHOT_SET to capture audit screenshots');

  for (const vp of VIEWPORTS) {
    test(`capture all routes at ${vp.name} ${vp.width}x${vp.height}`, async ({ page }) => {
      test.setTimeout(180_000);
      fs.mkdirSync(OUT_DIR, { recursive: true });
      await page.setViewportSize({ width: vp.width, height: vp.height });

      await page.goto('/');
      await page.getByTestId('lang-btn-en').click();
      await shootAllLangs(page, 'landing', vp.name);

      await page.getByTestId('cta-start-journey').click();
      await expect(page.getByTestId('demo-signin-btn')).toBeVisible();
      await shootAllLangs(page, 'auth', vp.name);

      await page.getByTestId('demo-name-input').fill('Tariq Mahmood');
      await page.getByTestId('demo-signin-btn').click();
      await page.getByTestId('onboarding-next-btn').click();
      await page.getByTestId('profile-name-input').fill('Zainab');
      await page.getByTestId('role-adult').click();
      await page.getByTestId('create-profile-submit').click();
      await page.getByTestId('province-select').selectOption('sindh');
      await page.getByTestId('district-search-input').fill('Larkana');
      await page.getByTestId('district-option-larkana').click();
      await shootAllLangs(page, 'onboarding', vp.name);

      await page.getByTestId('area-continue-btn').click();
      await page.getByTestId('livelihood-crops').click();
      await page.getByTestId('livelihoods-continue-btn').click();
      await page.getByTestId('finish-onboarding-btn').click();

      for (const r of ROUTES) {
        await page.goto(r.path);
        await page.waitForLoadState('networkidle');
        await shootAllLangs(page, r.name, vp.name);
      }
    });
  }
});
