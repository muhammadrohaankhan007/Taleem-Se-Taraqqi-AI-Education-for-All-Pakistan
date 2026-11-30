import { test, expect } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';

const SHOT_DIR = path.resolve(process.cwd(), '..', 'reports', 'screenshots');
fs.mkdirSync(SHOT_DIR, { recursive: true });

test.describe('Phase A — Full 3-Language Journey (en / ur / sd)', () => {
  test('Landing -> Demo Auth -> Onboarding (Multan) -> Home -> Settings with 3-language switches & screenshots', async ({
    page,
  }) => {
    // 1. LANDING PAGE in en, ur, sd
    await page.goto('/');

    const switchLang = async (code: 'en' | 'ur' | 'sd') => {
      await page.getByTestId(`lang-btn-${code}`).click();
      await expect(page.locator('html')).toHaveAttribute('lang', code);
      await expect(page.locator('html')).toHaveAttribute('dir', code === 'en' ? 'ltr' : 'rtl');
    };

    // English
    await switchLang('en');
    const enLandingH1 = await page.getByTestId('landing-heading').textContent();
    expect(enLandingH1).toContain('Learn at your level');
    await page.getByTestId('preview-district-multan').click();
    await expect(page.getByTestId('preview-fact-population')).toHaveText('5,362,305');
    await page.screenshot({ path: path.join(SHOT_DIR, 'landing-en.png'), fullPage: true });

    // Urdu
    await switchLang('ur');
    const urLandingH1 = await page.getByTestId('landing-heading').textContent();
    expect(urLandingH1).not.toBe(enLandingH1);
    await expect(page.getByTestId('ai-draft-banner')).toBeVisible();
    await page.screenshot({ path: path.join(SHOT_DIR, 'landing-ur.png'), fullPage: true });

    // Sindhi
    await switchLang('sd');
    const sdLandingH1 = await page.getByTestId('landing-heading').textContent();
    expect(sdLandingH1).not.toBe(urLandingH1);
    expect(sdLandingH1).not.toBe(enLandingH1);
    await page.screenshot({ path: path.join(SHOT_DIR, 'landing-sd.png'), fullPage: true });

    // 2. AUTH SCREEN (Demo fallback)
    await switchLang('en');
    await page.getByTestId('cta-start-journey').click();
    await expect(page).toHaveURL(/\/auth$/);

    const enAuthH1 = await page.getByTestId('auth-heading').textContent();
    await page.screenshot({ path: path.join(SHOT_DIR, 'auth-en.png'), fullPage: true });

    await switchLang('ur');
    expect(await page.getByTestId('auth-heading').textContent()).not.toBe(enAuthH1);
    await page.screenshot({ path: path.join(SHOT_DIR, 'auth-ur.png'), fullPage: true });

    await switchLang('sd');
    await page.screenshot({ path: path.join(SHOT_DIR, 'auth-sd.png'), fullPage: true });

    await switchLang('en');
    await page.getByTestId('demo-name-input').fill('Amina Bibi');
    await page.getByTestId('demo-signin-btn').click();
    await expect(page).toHaveURL(/\/onboarding\/language$/);

    // 3. ONBOARDING: Language -> Profile (Child + Consent) -> Area (Punjab / Multan) -> Livelihoods -> Placement
    await page.getByTestId('onboarding-next-btn').click();
    await expect(page).toHaveURL(/\/onboarding\/profile$/);

    await page.getByTestId('profile-name-input').fill('Zainab');
    await page.getByTestId('role-child').click();
    await page.getByTestId('child-consent-checkbox').check();
    await page.getByTestId('create-profile-submit').click();
    await expect(page).toHaveURL(/\/onboarding\/area$/);

    await page.getByTestId('province-select').selectOption('punjab');
    await page.getByTestId('district-search-input').fill('Multan');
    await page.getByTestId('district-option-multan').click();
    await expect(page.getByTestId('district-tier-banner')).toBeVisible();

    // Capture Onboarding Area screen in en, ur, sd
    await page.screenshot({ path: path.join(SHOT_DIR, 'onboarding-area-en.png'), fullPage: true });
    await switchLang('ur');
    await page.screenshot({ path: path.join(SHOT_DIR, 'onboarding-area-ur.png'), fullPage: true });
    await switchLang('sd');
    await page.screenshot({ path: path.join(SHOT_DIR, 'onboarding-area-sd.png'), fullPage: true });
    await switchLang('en');

    await page.getByTestId('area-continue-btn').click();
    await expect(page).toHaveURL(/\/onboarding\/livelihoods$/);

    await page.getByTestId('livelihood-orchards').click();
    await page.getByTestId('livelihood-livestock').click();
    await page.getByTestId('livelihoods-continue-btn').click();
    await expect(page).toHaveURL(/\/onboarding\/placement$/);

    await page.getByTestId('finish-onboarding-btn').click();
    await expect(page).toHaveURL(/\/home$/);

    // 4. HOME SCREEN in en, ur, sd + persistence across reload
    const enHomeH1 = await page.getByTestId('home-heading').textContent();
    expect(enHomeH1).toContain('Zainab');
    await page.screenshot({ path: path.join(SHOT_DIR, 'home-en.png'), fullPage: true });

    await switchLang('ur');
    const urHomeH1 = await page.getByTestId('home-heading').textContent();
    expect(urHomeH1).not.toBe(enHomeH1);
    expect(urHomeH1).toContain('Zainab');
    await page.screenshot({ path: path.join(SHOT_DIR, 'home-ur.png'), fullPage: true });

    await switchLang('sd');
    const sdHomeH1 = await page.getByTestId('home-heading').textContent();
    expect(sdHomeH1).not.toBe(urHomeH1);
    await page.screenshot({ path: path.join(SHOT_DIR, 'home-sd.png'), fullPage: true });

    // Reload preserves Sindhi language & profile
    await page.reload();
    await expect(page.locator('html')).toHaveAttribute('lang', 'sd');
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await expect(page.getByTestId('home-heading')).toContainText('Zainab');

    // 5. SETTINGS: Sign out returns to landing
    await page.getByTestId('nav-settings-link').click();
    await expect(page).toHaveURL(/\/settings$/);
    await page.getByTestId('signout-btn').click();
    await expect(page).toHaveURL(/\/$/);
  });
});
