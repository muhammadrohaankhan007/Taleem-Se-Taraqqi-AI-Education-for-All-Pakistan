import { test, expect } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';

const SHOT_DIR = path.resolve(process.cwd(), '..', 'reports', 'screenshots');
fs.mkdirSync(SHOT_DIR, { recursive: true });

test.describe('Phase D — All-Subjects Trilingual Coverage, Business Hub, Health Safety & Dead-Control Crawl', () => {
  test('verifies 1 lesson from each subject in en/ur/sd (no [Not yet translated]), Business Hub simulators, Health safety engine, and dead-control crawl', async ({
    page,
  }) => {
    const pageErrors: string[] = [];
    page.on('pageerror', (err) => pageErrors.push(err.message));

    await page.goto('/');
    await page.getByTestId('lang-btn-en').click();

    // Sign in & onboard with Rahim Yar Khan (Punjab)
    await page.getByTestId('cta-start-journey').click();
    await page.getByTestId('demo-name-input').fill('Tariq Mahmood');
    await page.getByTestId('demo-signin-btn').click();
    await page.getByTestId('onboarding-next-btn').click();
    await page.getByTestId('profile-name-input').fill('Bilal');
    await page.getByTestId('role-adult').click();
    await page.getByTestId('create-profile-submit').click();
    await page.getByTestId('province-select').selectOption('punjab');
    await page.getByTestId('district-search-input').fill('Rahim Yar Khan');
    await page.getByTestId('district-option-rahim-yar-khan').click();
    await page.getByTestId('area-continue-btn').click();
    await page.getByTestId('livelihood-crops').click();
    await page.getByTestId('livelihoods-continue-btn').click();
    await page.getByTestId('finish-onboarding-btn').click();

    // 1. Open one lesson from EACH of the 6 subjects and verify en, ur, sd have zero "[Not yet translated]"
    const sampleLessons = [
      'lang.l0.urdu.01',
      'math.l2.fractions.05',
      'sci.l1.living.01',
      'agri.l1.seasons.01',
      'health.l1.safewater.02',
      'ent.l2.profitloss.03',
    ];
    for (const lid of sampleLessons) {
      await page.goto(`/lesson/${lid}`);
      await expect(page.getByTestId('lesson-title')).toBeVisible();
      for (const langCode of ['en', 'ur', 'sd'] as const) {
        await page.getByTestId(`lang-btn-${langCode}`).click();
        const bodyText = await page.locator('main').innerText();
        expect(bodyText, `Unexpected missing translation in ${lid} (${langCode})`).not.toContain(
          '[Not yet translated]',
        );
        expect(bodyText).not.toContain('[ابھی ترجمہ نہیں ہوا]');
        expect(bodyText).not.toContain('[اڃا ترجمو ناهي ٿيو]');
      }
      if (lid === 'health.l1.safewater.02') {
        await expect(page.getByTestId('lesson-help-box')).toBeVisible();
      }
    }

    // 2. Test /business Opportunity Finder + Simulators in en, ur, sd + screenshots
    await page.getByTestId('lang-btn-en').click();
    await page.goto('/business');
    await expect(page.getByTestId('business-heading')).toBeVisible();
    await expect(page.getByTestId('opportunity-disclaimer')).toContainText('not a business recommendation');
    await expect(page.getByTestId('simulators-honesty-banner')).toContainText('Practice tool');
    await expect(page.getByTestId('market-prices-pending')).toContainText('Data pending');

    // Test Profit & Loss calculator live
    await page.getByTestId('sim-pl-cost').fill('100');
    await page.getByTestId('sim-pl-qty').fill('10');
    await page.getByTestId('sim-pl-price').fill('150');
    await page.getByTestId('sim-pl-extra').fill('200');
    await expect(page.getByTestId('sim-pl-result')).toContainText('300');

    await page.screenshot({ path: path.join(SHOT_DIR, 'business-en.png'), fullPage: true });

    await page.getByTestId('lang-btn-ur').click();
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await page.screenshot({ path: path.join(SHOT_DIR, 'business-ur.png'), fullPage: true });

    await page.getByTestId('lang-btn-sd').click();
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await page.screenshot({ path: path.join(SHOT_DIR, 'business-sd.png'), fullPage: true });

    // 3. Test /health + Safety Rule Engine in en, ur, sd + screenshots
    await page.getByTestId('lang-btn-en').click();
    await page.goto('/health');
    await expect(page.getByTestId('health-heading')).toBeVisible();
    await page.getByTestId('safety-checker-input').fill('How much chlorine drops should I put in water?');
    await page.getByTestId('safety-checker-btn').click();
    await expect(page.getByTestId('safety-checker-result')).toContainText('Refusal');
    await page.screenshot({ path: path.join(SHOT_DIR, 'health-en.png'), fullPage: true });

    await page.getByTestId('lang-btn-ur').click();
    await page.screenshot({ path: path.join(SHOT_DIR, 'health-ur.png'), fullPage: true });

    await page.getByTestId('lang-btn-sd').click();
    await page.screenshot({ path: path.join(SHOT_DIR, 'health-sd.png'), fullPage: true });

    // 4. Dead-control crawler across all primary routes (verify zero dead '#' links & zero uncaught exceptions)
    await page.getByTestId('lang-btn-en').click();
    const routesToCrawl = ['/home', '/district', '/lessons', '/business', '/health', '/placement', '/review', '/settings'];
    for (const route of routesToCrawl) {
      await page.goto(route);
      const links = page.locator('main a[href]');
      const linkCount = await links.count();
      for (let i = 0; i < linkCount; i++) {
        const href = await links.nth(i).getAttribute('href');
        expect(href, `Dead link on ${route}`).toBeTruthy();
        expect(href, `Hash-only dead link on ${route}`).not.toBe('#');
      }
    }

    expect(pageErrors, `Uncaught page errors: ${pageErrors.join('; ')}`).toEqual([]);
  });
});
