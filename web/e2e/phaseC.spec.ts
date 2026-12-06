import { test, expect } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';

const SHOT_DIR = path.resolve(process.cwd(), '..', 'reports', 'screenshots');
fs.mkdirSync(SHOT_DIR, { recursive: true });

test.describe('Phase C — Learning Engine, Placement, Mastery Quiz & Spaced Review', () => {
  test('completes placement, navigates skill map, masters a lesson with district fact + hints + quiz, and persists review queue across reload in en/ur/sd', async ({
    page,
  }) => {
    await page.goto('/');
    await page.getByTestId('lang-btn-en').click();

    // 1. Demo sign-in & onboard with Rahim Yar Khan + crop farming
    await page.getByTestId('cta-start-journey').click();
    await page.getByTestId('demo-name-input').fill('Amina Bibi');
    await page.getByTestId('demo-signin-btn').click();
    await page.getByTestId('onboarding-next-btn').click();

    await page.getByTestId('profile-name-input').fill('Zainab');
    await page.getByTestId('role-adult').click();
    await page.getByTestId('create-profile-submit').click();

    await page.getByTestId('province-select').selectOption('punjab');
    await page.getByTestId('district-search-input').fill('Rahim Yar Khan');
    await page.getByTestId('district-option-rahim-yar-khan').click();
    await page.getByTestId('area-continue-btn').click();

    await page.getByTestId('livelihood-crops').click();
    await page.getByTestId('livelihoods-continue-btn').click();

    // Enter per-subject placement directly from onboarding step 5
    await page.getByTestId('start-placement-onboarding-btn').click();
    await expect(page.getByTestId('placement-heading')).toBeVisible();

    // Answer all 8 placement questions (4 lang correct -> L1, 2 math correct -> L2)
    await page.getByTestId('placement-opt-pl-lang-1-a').click();
    await page.getByTestId('placement-opt-pl-lang-2-a').click();
    await page.getByTestId('placement-opt-pl-lang-3-a').click();
    await page.getByTestId('placement-opt-pl-lang-4-a').click();
    await page.getByTestId('placement-opt-pl-math-1-b').click();
    await page.getByTestId('placement-opt-pl-math-2-b').click();
    await page.getByTestId('placement-opt-pl-math-3-a').click();
    await page.getByTestId('placement-opt-pl-math-4-a').click();
    await page.getByTestId('placement-submit-btn').click();

    await expect(page.getByTestId('placement-result-card')).toContainText('L1');
    await expect(page.getByTestId('placement-result-card')).toContainText('L2');
    await page.getByTestId('placement-go-curriculum-btn').click();

    // 2. Skill Map in en, ur, sd + screenshots
    await expect(page.getByTestId('curriculum-heading')).toBeVisible();
    await expect(page.getByTestId('recommended-lesson-card')).toBeVisible();
    await page.screenshot({ path: path.join(SHOT_DIR, 'curriculum-en.png'), fullPage: true });

    await page.getByTestId('lang-btn-ur').click();
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await page.screenshot({ path: path.join(SHOT_DIR, 'curriculum-ur.png'), fullPage: true });

    await page.getByTestId('lang-btn-sd').click();
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await page.screenshot({ path: path.join(SHOT_DIR, 'curriculum-sd.png'), fullPage: true });

    // Switch back to English and open Math L1 Lesson 1
    await page.getByTestId('lang-btn-en').click();
    await page.getByTestId('lesson-card-math.l1.counting.01').click();
    await expect(page.getByTestId('lesson-title')).toContainText('Counting 1 to 20');

    // Step 2: Explain + live Phase B district_fact card
    await page.getByTestId('lesson-step-tab-explain').click();
    await expect(page.getByTestId('lesson-district-fact')).toContainText('Rahim Yar Khan');
    await page.screenshot({ path: path.join(SHOT_DIR, 'lesson-en.png'), fullPage: true });

    // Capture Urdu & Sindhi lesson screenshots on the Explain step
    await page.getByTestId('lang-btn-ur').click();
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await page.screenshot({ path: path.join(SHOT_DIR, 'lesson-ur.png'), fullPage: true });

    await page.getByTestId('lang-btn-sd').click();
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await page.screenshot({ path: path.join(SHOT_DIR, 'lesson-sd.png'), fullPage: true });

    // Back to English: Step 4 Guided Practice -> progressive hint + check + feedback
    await page.getByTestId('lang-btn-en').click();
    await page.getByTestId('lesson-step-tab-guided').click();
    await page.getByTestId('guided-hint-btn').click();
    await expect(page.getByTestId('guided-hints-list')).toBeVisible();
    await page.getByTestId('guided-opt-o2').click();
    await page.getByTestId('guided-check-btn').click();
    await expect(page.getByTestId('guided-feedback')).toContainText('15');

    // Step 6: 5-Item Mastery Quiz -> pass 5/5 (100%)
    await page.getByTestId('lesson-step-tab-quiz').click();
    await page.getByTestId('quiz-q1-opt-o2').click();
    await page.getByTestId('quiz-q1-check-btn').click();

    await page.getByTestId('quiz-q2-numeric-input').fill('9');
    await page.getByTestId('quiz-q2-check-btn').click();

    await page.getByTestId('quiz-q3-opt-o1').click();
    await page.getByTestId('quiz-q3-check-btn').click();

    await page.getByTestId('quiz-q4-numeric-input').fill('17');
    await page.getByTestId('quiz-q4-check-btn').click();

    await page.getByTestId('quiz-q5-opt-o2').click();
    await page.getByTestId('quiz-q5-check-btn').click();

    await page.getByTestId('submit-quiz-btn').click();
    await expect(page.getByTestId('quiz-result-card')).toContainText('Lesson Mastered!');

    // 3. Verify Spaced Review Queue & persistence across reload
    await page.goto('/review');
    await expect(page.getByTestId('review-heading')).toBeVisible();
    await expect(page.getByTestId('review-item-math.l1.counting.01')).toBeVisible();

    await page.reload();
    await expect(page.getByTestId('review-item-math.l1.counting.01')).toBeVisible();
  });
});
