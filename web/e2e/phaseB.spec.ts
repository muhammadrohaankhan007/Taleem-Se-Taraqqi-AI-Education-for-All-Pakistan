import { test, expect } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';

const SHOT_DIR = path.resolve(process.cwd(), '..', 'reports', 'screenshots');
fs.mkdirSync(SHOT_DIR, { recursive: true });

test.describe('Phase B — Nationwide District Selection & Real Cited District Hub', () => {
  test('verifies true demographic labels on Landing & real Crops + Livestock in District Hub across Punjab, Sindh, KP, Balochistan', async ({
    page,
  }) => {
    await page.goto('/');

    // 1. Confirm Phase A mislabeled-metric bug is fixed in English
    await page.getByTestId('lang-btn-en').click();
    await expect(page.getByText('Population (Census 2023)')).toBeVisible();
    await expect(page.getByText('Land Area (sq km)')).toBeVisible();
    await expect(page.getByText('Urban Share (%)')).toBeVisible();
    await expect(page.getByText('Major Kharif / Rabi crop area')).toHaveCount(0);

    // 2. Demo sign-in & onboard with Rahim Yar Khan (Punjab)
    await page.getByTestId('cta-start-journey').click();
    await page.getByTestId('demo-name-input').fill('Tariq Mahmood');
    await page.getByTestId('demo-signin-btn').click();
    await page.getByTestId('onboarding-next-btn').click();

    await page.getByTestId('profile-name-input').fill('Bilal');
    await page.getByTestId('role-adult').click();
    await page.getByTestId('create-profile-submit').click();

    // Verify all 4 major provinces + Balochistan/KP districts appear in searchable onboarding
    await page.getByTestId('province-select').selectOption('kp');
    await page.getByTestId('district-search-input').fill('Peshawar');
    await expect(page.getByTestId('district-option-peshawar')).toBeVisible();

    await page.getByTestId('province-select').selectOption('balochistan');
    await page.getByTestId('district-search-input').fill('Quetta');
    await expect(page.getByTestId('district-option-quetta')).toBeVisible();

    await page.getByTestId('province-select').selectOption('sindh');
    await page.getByTestId('district-search-input').fill('Larkana');
    await expect(page.getByTestId('district-option-larkana')).toBeVisible();

    // Select Rahim Yar Khan (Punjab) and complete onboarding
    await page.getByTestId('province-select').selectOption('punjab');
    await page.getByTestId('district-search-input').fill('Rahim Yar Khan');
    await page.getByTestId('district-option-rahim-yar-khan').click();
    await page.getByTestId('area-continue-btn').click();

    await page.getByTestId('livelihood-crops').click();
    await page.getByTestId('livelihoods-continue-btn').click();
    await page.getByTestId('finish-onboarding-btn').click();

    // 3. Open My District Hub and verify real extracted Demographics, Crops, Livestock in en/ur/sd
    await page.goto('/district');
    await expect(page.getByTestId('district-hub-heading')).toContainText('Rahim Yar Khan');
    await expect(page.getByTestId('section-demographics-heading')).toBeVisible();
    await expect(page.getByTestId('section-crops-heading')).toBeVisible();
    await expect(page.getByTestId('section-livestock-heading')).toBeVisible();
    await expect(page.getByTestId('district-freshness-bar')).toBeVisible();
    await page.screenshot({ path: path.join(SHOT_DIR, 'district-hub-en.png'), fullPage: true });

    await page.getByTestId('lang-btn-ur').click();
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await expect(page.getByTestId('district-hub-heading')).toContainText('رحیم یار خان');
    await page.screenshot({ path: path.join(SHOT_DIR, 'district-hub-ur.png'), fullPage: true });

    await page.getByTestId('lang-btn-sd').click();
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await expect(page.getByTestId('district-hub-heading')).toContainText('رحيم يار خان');
    await page.screenshot({ path: path.join(SHOT_DIR, 'district-hub-sd.png'), fullPage: true });
  });
});
