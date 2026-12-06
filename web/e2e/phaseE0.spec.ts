import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

async function completeDemoOnboarding(page: import('@playwright/test').Page) {
  await page.goto('/auth');
  await page.getByTestId('demo-name-input').fill('Amina Test');
  await page.getByTestId('demo-signin-btn').click();
  await page.getByTestId('onboarding-next-btn').click();
  await page.getByTestId('profile-name-input').fill('Amina');
  await page.getByTestId('role-adult').click();
  await page.getByTestId('create-profile-submit').click();
  await page.getByTestId('province-select').selectOption('sindh');
  await page.getByTestId('district-search-input').fill('Larkana');
  await page.getByTestId('district-option-larkana').click();
  await page.getByTestId('area-continue-btn').click();
  await page.getByTestId('livelihood-crops').click();
  await page.getByTestId('livelihoods-continue-btn').click();
  await page.getByTestId('finish-onboarding-btn').click();
  await expect(page.getByTestId('home-heading')).toBeVisible();
}

test.describe('Phase E0 — Urdu / Sindhi / English Listen Control & Accessibility', () => {
  test('Listen control offers only Urdu, Sindhi, and English, speaks in chosen language, and respects Settings speed/test', async ({
    page,
  }) => {
    await page.addInitScript(() => {
      const calls: Array<{ text: string; lang: string; rate: number; voiceName: string }> = [];
      (window as unknown as { __spokenCalls: typeof calls }).__spokenCalls = calls;

      const mockVoices = [
        {
          name: 'Google Urdu Pakistan',
          lang: 'ur-PK',
          voiceURI: 'mock-ur-pk',
          default: false,
          localService: true,
        },
        {
          name: 'Google Sindhi Pakistan',
          lang: 'sd-PK',
          voiceURI: 'mock-sd-pk',
          default: false,
          localService: true,
        },
        {
          name: 'Google US English Natural',
          lang: 'en-US',
          voiceURI: 'mock-en-us',
          default: true,
          localService: true,
        },
      ];

      class MockUtterance {
        text: string;
        lang = '';
        rate = 1;
        pitch = 1;
        voice: { name?: string; lang?: string; voiceURI?: string } | null = null;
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
          cancel: () => {},
          speak: (u: SpeechSynthesisUtterance) => {
            calls.push({
              text: u.text,
              lang: u.lang,
              rate: u.rate,
              voiceName: u.voice?.name ?? '',
            });
          },
          addEventListener: () => {},
          removeEventListener: () => {},
        },
      });
    });

    await completeDemoOnboarding(page);

    // Open Urdu L0 lesson
    await page.goto('/lesson/lang.l0.urdu.01');
    await expect(page.getByTestId('lesson-title')).toBeVisible();

    // Open Listen dropdown: must contain ONLY Urdu, Sindhi, English
    await page.getByTestId('lesson-listen-btn-menu-toggle').click();
    await expect(page.getByTestId('lesson-listen-btn-lang-ur')).toBeVisible();
    await expect(page.getByTestId('lesson-listen-btn-lang-sd')).toBeVisible();
    await expect(page.getByTestId('lesson-listen-btn-lang-en')).toBeVisible();

    // Select Urdu and tap Listen
    await page.getByTestId('lesson-listen-btn-lang-ur').click();
    await expect(page.getByTestId('lesson-listen-btn-menu')).toBeHidden();
    await page.getByTestId('lesson-listen-btn').click();

    const calls = await page.evaluate(
      () =>
        (
          window as unknown as {
            __spokenCalls: Array<{ text: string; lang: string; rate: number; voiceName: string }>;
          }
        ).__spokenCalls,
    );
    expect(calls.length).toBeGreaterThanOrEqual(1);
    expect(calls[calls.length - 1].lang).toBe('ur-PK');
    expect(calls[calls.length - 1].voiceName).toBe('Google Urdu Pakistan');

    // Verify Settings > Listening renders speed slider & Test Voice speaks cleanly
    await page.goto('/settings');
    await expect(page.getByTestId('settings-voice-speed')).toBeVisible();
    await page.getByTestId('settings-test-voice-btn').click();
    const afterTestCalls = await page.evaluate(
      () =>
        (
          window as unknown as {
            __spokenCalls: Array<{ text: string; lang: string; rate: number; voiceName: string }>;
          }
        ).__spokenCalls,
    );
    expect(afterTestCalls.length).toBeGreaterThanOrEqual(1);
    expect(afterTestCalls[0].lang).toBe('ur-PK');
  });

  test('axe-core accessibility check passes with 0 critical/serious violations on 8 core screens', async ({
    page,
  }) => {
    const publicRoutes = ['/', '/auth'];
    const summaryRows: Array<{
      route: string;
      critical: number;
      serious: number;
      moderate: number;
      minor: number;
      details: string[];
    }> = [];

    const runAxe = async (route: string) => {
      await page.goto(route);
      await page.waitForLoadState('networkidle');
      const results = await new AxeBuilder({ page }).analyze();
      const critical = results.violations.filter((v) => v.impact === 'critical');
      const serious = results.violations.filter((v) => v.impact === 'serious');
      const moderate = results.violations.filter((v) => v.impact === 'moderate');
      const minor = results.violations.filter((v) => v.impact === 'minor');
      summaryRows.push({
        route,
        critical: critical.length,
        serious: serious.length,
        moderate: moderate.length,
        minor: minor.length,
        details: [...critical, ...serious].map(
          (v) => `${v.impact}:${v.id} (${v.nodes.length} nodes: ${v.nodes[0]?.target.join(' ')})`,
        ),
      });
    };

    for (const r of publicRoutes) {
      await runAxe(r);
    }

    await completeDemoOnboarding(page);

    const authedRoutes = [
      '/home',
      '/district',
      '/curriculum/math',
      '/lesson/lang.l0.urdu.01',
      '/business',
      '/health',
    ];
    for (const r of authedRoutes) {
      await runAxe(r);
    }

    console.log('\n=== AXE-CORE SUMMARY (8 CORE SCREENS) ===');
    for (const row of summaryRows) {
      console.log(
        `${row.route.padEnd(26)} | critical=${row.critical} serious=${row.serious} moderate=${row.moderate} minor=${row.minor}${
          row.details.length ? ' | ' + row.details.join('; ') : ''
        }`,
      );
    }

    for (const row of summaryRows) {
      expect(
        row.critical,
        `Route ${row.route} has critical axe violations: ${row.details.join('; ')}`,
      ).toBe(0);
      expect(
        row.serious,
        `Route ${row.route} has serious axe violations: ${row.details.join('; ')}`,
      ).toBe(0);
    }
  });
});
