import { test, expect } from '@playwright/test';

test.describe('Trilingual Explanatory Voice Guide (en / ur / sd)', () => {
  test('renders and speaks explanatory guidance on Auth, Onboarding Area, and Lesson Exercise without errors', async ({
    page,
  }) => {
    const pageErrors: string[] = [];
    page.on('pageerror', (err) => pageErrors.push(err.message));

    await page.addInitScript(() => {
      const calls: Array<{ text: string; lang: string }> = [];
      let cancelCount = 0;
      (window as unknown as { __vgCalls: typeof calls }).__vgCalls = calls;
      (window as unknown as { __vgCancels: () => number }).__vgCancels = () => cancelCount;

      const mockVoices = [
        { name: 'English India', lang: 'en-IN', voiceURI: 'en-in', default: true, localService: true },
        { name: 'Urdu Pakistan', lang: 'ur-PK', voiceURI: 'ur-pk', default: false, localService: true },
      ];

      class MockUtterance {
        text: string;
        lang = '';
        rate = 1;
        pitch = 1;
        voice: unknown = null;
        onend: (() => void) | null = null;
        onerror: (() => void) | null = null;
        constructor(text: string) {
          this.text = text;
        }
      }
      Object.defineProperty(window, 'SpeechSynthesisUtterance', {
        configurable: true,
        writable: true,
        value: MockUtterance,
      });
      Object.defineProperty(window, 'speechSynthesis', {
        configurable: true,
        value: {
          getVoices: () => mockVoices,
          cancel: () => {
            cancelCount += 1;
          },
          speak: (u: SpeechSynthesisUtterance) => {
            calls.push({ text: u.text, lang: u.lang });
          },
          addEventListener: () => {},
          removeEventListener: () => {},
        },
      });
    });

    // 1. Auth screen in EN, UR, SD
    await page.goto('/auth');
    await page.getByTestId('lang-btn-en').click();
    await expect(page.getByTestId('auth-voice-guide-caption')).toContainText('Family Learning Account');
    await page.getByTestId('auth-voice-guide-play').click();

    const enCalls = await page.evaluate(
      () => (window as unknown as { __vgCalls: Array<{ text: string; lang: string }> }).__vgCalls,
    );
    expect(enCalls.length).toBeGreaterThanOrEqual(1);
    expect(enCalls[0].text).toContain('Family Learning Account');

    // Switch to Urdu -> cancels stale audio, applies Gulzar primary font, and updates caption
    await page.getByTestId('lang-btn-ur').click();
    await expect(page.locator('body')).toHaveClass(/font-gulzar/);
    await expect(page.getByTestId('auth-voice-guide-caption')).toContainText('فیملی لرننگ اکاؤنٹ');
    await page.getByTestId('auth-voice-guide-play').click();

    // Switch to Sindhi -> cancels stale audio, applies Gulzar primary font, and updates caption
    await page.getByTestId('lang-btn-sd').click();
    await expect(page.locator('body')).toHaveClass(/font-gulzar/);
    await expect(page.getByTestId('auth-voice-guide-caption')).toContainText('فيملي لرننگ اڪائونٽ');

    const cancels = await page.evaluate(
      () => (window as unknown as { __vgCancels: () => number }).__vgCancels(),
    );
    expect(cancels).toBeGreaterThanOrEqual(2);

    // Return to English and complete Demo onboarding through Area step (picking SVG farmer avatar)
    await page.getByTestId('lang-btn-en').click();
    await page.getByTestId('demo-name-input').fill('Tariq Guide');
    await page.getByTestId('demo-signin-btn').click();
    await page.getByTestId('onboarding-next-btn').click();
    await page.getByTestId('profile-name-input').fill('Sana');
    await page.getByTestId('role-adult').click();
    await page.getByTestId('avatar-option-farmer').click();
    await expect(page.getByTestId('avatar-option-farmer')).toHaveAttribute('aria-pressed', 'true');
    await page.getByTestId('create-profile-submit').click();

    // 2. Onboarding Area explanatory guidance
    await expect(page.getByTestId('onboarding-area-voice-guide-caption')).toContainText(
      'province and district',
    );

    await page.getByTestId('province-select').selectOption('sindh');
    await page.getByTestId('district-search-input').fill('Larkana');
    await page.getByTestId('district-option-larkana').click();
    await page.getByTestId('area-continue-btn').click();
    await page.getByTestId('livelihood-crops').click();
    await page.getByTestId('livelihoods-continue-btn').click();
    await page.getByTestId('finish-onboarding-btn').click();

    // 3. Lesson Explain + Exercise Hint & Feedback guidance + Global Mute check
    await page.goto('/lesson/math.l1.counting.01');
    await page.getByTestId('lesson-step-tab-explain').click();
    await expect(page.getByTestId('lesson-explain-voice-guide-caption')).toContainText(
      'worked example',
    );

    // Toggle Global Mute in header and verify Listen button does not call speak()
    await page.getByTestId('global-mute-btn').click();
    await expect(page.getByTestId('global-mute-btn')).toHaveAttribute('aria-pressed', 'true');
    const callsBeforeMute = await page.evaluate(
      () => (window as unknown as { __vgCalls: Array<{ text: string; lang: string }> }).__vgCalls.length,
    );
    await page.getByTestId('lesson-listen-btn').click();
    const callsAfterMute = await page.evaluate(
      () => (window as unknown as { __vgCalls: Array<{ text: string; lang: string }> }).__vgCalls.length,
    );
    expect(callsAfterMute).toBe(callsBeforeMute);
    await page.getByTestId('global-mute-btn').click();

    // Verify Listen dropdown offers only Urdu / Sindhi / English, switches cleanly, and closes
    await page.getByTestId('lesson-listen-btn-menu-toggle').click();
    await expect(page.getByTestId('lesson-listen-btn-menu')).toBeVisible();
    await expect(page.getByTestId('lesson-listen-btn-lang-ur')).toBeVisible();
    await expect(page.getByTestId('lesson-listen-btn-lang-sd')).toBeVisible();
    await expect(page.getByTestId('lesson-listen-btn-lang-en')).toBeVisible();
    await page.getByTestId('lesson-listen-btn-lang-en').click();
    await expect(page.getByTestId('lesson-listen-btn-menu')).toBeHidden();

    await page.getByTestId('lesson-step-tab-guided').click();
    const firstHintBtn = page.locator('[data-testid$="-hint-btn"]').first();
    await firstHintBtn.click();
    await expect(page.locator('[data-testid$="-guide-caption"]').first()).toContainText(
      'step-by-step hint',
    );

    expect(pageErrors).toEqual([]);
  });
});
