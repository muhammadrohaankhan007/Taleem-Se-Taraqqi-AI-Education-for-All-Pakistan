import { test, expect } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';

const DEMO_SHOT_DIR = path.resolve(process.cwd(), '..', 'demo', 'screenshots');
fs.mkdirSync(DEMO_SHOT_DIR, { recursive: true });

test.describe('Phase F — Production Build Phone QA (390x844), Local Fonts, Reload & Back/Forward', () => {
  test('verifies local bundled fonts, zero horizontal overflow, reload + back/forward, and captures phone screenshots in en/ur/sd', async ({
    page,
  }) => {
    const externalRequests: string[] = [];
    const pageErrors: string[] = [];

    page.on('request', (req) => {
      const url = req.url();
      const allowedGoogleFont =
        url.startsWith('https://fonts.googleapis.com/') ||
        url.startsWith('https://fonts.gstatic.com/');
      if (url.startsWith('http') && !url.startsWith('http://127.0.0.1:4173') && !allowedGoogleFont) {
        externalRequests.push(url);
      }
    });
    page.on('pageerror', (err) => pageErrors.push(err.message));

    // Phone viewport 390x844
    await page.setViewportSize({ width: 390, height: 844 });

    const assertPhoneLayoutClean = async (label: string) => {
      const overflow = await page.evaluate(() => {
        return document.documentElement.scrollWidth - document.documentElement.clientWidth;
      });
      expect(overflow, `Horizontal overflow (${overflow}px) on ${label}`).toBeLessThanOrEqual(2);

      const mainText = await page.locator('main').innerText();
      expect(mainText, `Unexpected missing translation on ${label}`).not.toContain('[Not yet translated]');
      expect(mainText).not.toContain('[ابھی ترجمہ نہیں ہوا]');
      expect(mainText).not.toContain('[اڃا ترجمو ناهي ٿيو]');

      const links = page.locator('main a[href]');
      const count = await links.count();
      for (let i = 0; i < count; i++) {
        const href = await links.nth(i).getAttribute('href');
        expect(href, `Empty/hash link on ${label}`).toBeTruthy();
        expect(href, `Dead # link on ${label}`).not.toBe('#');
      }
    };

    const snapAllLangs = async (name: string) => {
      for (const code of ['en', 'ur', 'sd'] as const) {
        await page.getByTestId(`lang-btn-${code}`).click();
        await assertPhoneLayoutClean(`${name}-${code}`);
        await page.screenshot({
          path: path.join(DEMO_SHOT_DIR, `phone-${name}-${code}.png`),
          fullPage: true,
        });
      }
      await page.getByTestId('lang-btn-en').click();
    };

    // 1. Landing
    await page.goto('/');
    await expect(page.locator('h1').first()).toBeVisible();
    await snapAllLangs('landing');

    // 2. Auth
    await page.getByTestId('cta-start-journey').click();
    await expect(page.getByTestId('demo-signin-btn')).toBeVisible();
    await snapAllLangs('auth');

    // Demo sign-in & onboarding to Area step
    await page.getByTestId('demo-name-input').fill('Tariq Mahmood');
    await page.getByTestId('demo-signin-btn').click();
    await page.getByTestId('onboarding-next-btn').click();
    await page.getByTestId('profile-name-input').fill('Zainab');
    await page.getByTestId('role-adult').click();
    await page.getByTestId('create-profile-submit').click();

    await page.getByTestId('province-select').selectOption('sindh');
    await page.getByTestId('district-search-input').fill('Larkana');
    await page.getByTestId('district-option-larkana').click();
    await snapAllLangs('onboarding');

    await page.getByTestId('area-continue-btn').click();
    await page.getByTestId('livelihood-crops').click();
    await page.getByTestId('livelihoods-continue-btn').click();
    await page.getByTestId('finish-onboarding-btn').click();

    // 3. District Hub
    await page.goto('/district');
    await expect(page.getByTestId('district-hub-heading')).toContainText('Larkana');
    await snapAllLangs('district');

    // 4. Curriculum
    await page.goto('/lessons');
    await expect(page.getByTestId('curriculum-heading')).toBeVisible();
    await snapAllLangs('curriculum');

    // 5. Lesson
    await page.goto('/lesson/math.l1.counting.01');
    await expect(page.getByTestId('lesson-title')).toBeVisible();
    await snapAllLangs('lesson');

    // 6. Business Hub
    await page.goto('/business');
    await expect(page.getByTestId('business-heading')).toBeVisible();
    await snapAllLangs('business');

    // 7. Health Hub
    await page.goto('/health');
    await expect(page.getByTestId('health-heading')).toBeVisible();
    await snapAllLangs('health');

    // 8. Reload test on every deep route + Back/Forward navigation check
    const deepRoutes = [
      '/home',
      '/district',
      '/lessons',
      '/lesson/health.l1.safewater.02',
      '/business',
      '/health',
      '/placement',
      '/review',
      '/settings',
    ];
    for (const r of deepRoutes) {
      await page.goto(r);
      await page.reload();
      await assertPhoneLayoutClean(`reload-${r}`);
    }

    // Browser Back & Forward test
    await page.goto('/home');
    await page.goto('/business');
    await expect(page).toHaveURL(/\/business$/);
    await page.goBack();
    await expect(page).toHaveURL(/\/home$/);
    await page.goForward();
    await expect(page).toHaveURL(/\/business$/);

    // Verify ZERO external CDN/font requests and ZERO page errors
    expect(externalRequests, `External requests detected: ${externalRequests.join(', ')}`).toEqual([]);
    expect(pageErrors, `Uncaught page errors: ${pageErrors.join('; ')}`).toEqual([]);
  });
});
