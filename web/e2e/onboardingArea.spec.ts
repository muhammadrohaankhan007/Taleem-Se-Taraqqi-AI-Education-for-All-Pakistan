import { test, expect, type Page } from '@playwright/test';

async function signInToAreaStep(page: Page) {
  await page.goto('/auth');
  await page.getByTestId('lang-btn-en').click();
  await page.getByTestId('demo-name-input').fill('Tariq Mahmood');
  await page.getByTestId('demo-signin-btn').click();
  await page.getByTestId('onboarding-next-btn').click();
  await page.getByTestId('profile-name-input').fill('Zainab');
  await page.getByTestId('role-adult').click();
  await page.getByTestId('create-profile-submit').click();
  await expect(page).toHaveURL(/\/onboarding\/area$/);
}

async function assertSelected(page: Page, districtId: string, expectedName: string) {
  const row = page.getByTestId(`district-option-${districtId}`);
  await expect(row).toHaveAttribute('aria-selected', 'true');
  await expect(page.getByTestId(`district-check-${districtId}`)).toBeVisible();
  await expect(page.getByTestId('selected-district-summary')).toContainText(expectedName);
  const box = await row.boundingBox();
  expect(box?.height ?? 0, `Tap height for ${districtId}`).toBeGreaterThanOrEqual(44);
}

test.describe('Onboarding Area Selection — Desktop (1280x800 mouse) & Phone (390x844 touch)', () => {
  test('desktop 1280x800: selects 5 districts across all 5 regions via text, tier badge, pin icon, scrolled list, search, and keyboard ArrowDown+Enter, and persists on Continue', async ({
    page,
  }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await signInToAreaStep(page);

    // 1. Sindh — scroll listbox down to Tando Muhammad Khan (exact reported bug) & click
    await page.getByTestId('province-select').selectOption('sindh');
    const listbox = page.getByTestId('district-listbox');
    await expect(listbox).toBeVisible();

    // Confirm first row is NOT clipped at scrollTop = 0
    const firstRowBox = await listbox.locator('[role="option"]').first().boundingBox();
    const listBoxRect = await listbox.boundingBox();
    expect((firstRowBox?.y ?? 0) >= (listBoxRect?.y ?? 0)).toBe(true);

    const tmkRow = page.getByTestId('district-option-tando-muhammad-khan');
    await tmkRow.scrollIntoViewIfNeeded();
    await tmkRow.click();
    await assertSelected(page, 'tando-muhammad-khan', 'Tando Muhammad Khan');

    // 2. Punjab — search then click specifically on the row text coordinates
    await page.getByTestId('province-select').selectOption('punjab');
    await page.getByTestId('district-search-input').fill('Rahim Yar Khan');
    const rykNameBox = await page.getByTestId('district-name-rahim-yar-khan').boundingBox();
    expect(rykNameBox).toBeTruthy();
    await page.mouse.click(
      rykNameBox!.x + rykNameBox!.width / 2,
      rykNameBox!.y + rykNameBox!.height / 2,
    );
    await assertSelected(page, 'rahim-yar-khan', 'Rahim Yar Khan');

    // 3. KP — click specifically on the "Tier A" badge coordinates
    await page.getByTestId('province-select').selectOption('kp');
    await page.getByTestId('district-search-input').fill('Peshawar');
    const tierBox = await page.getByTestId('district-tier-peshawar').boundingBox();
    expect(tierBox).toBeTruthy();
    await page.mouse.click(tierBox!.x + tierBox!.width / 2, tierBox!.y + tierBox!.height / 2);
    await assertSelected(page, 'peshawar', 'Peshawar');

    // 4. Balochistan — click specifically on the pin icon coordinates
    await page.getByTestId('province-select').selectOption('balochistan');
    await page.getByTestId('district-search-input').fill('Quetta');
    const pinBox = await page.getByTestId('district-pin-quetta').boundingBox();
    expect(pinBox).toBeTruthy();
    await page.mouse.click(pinBox!.x + pinBox!.width / 2, pinBox!.y + pinBox!.height / 2);
    await assertSelected(page, 'quetta', 'Quetta');

    // 5. ICT — keyboard ArrowDown + Enter from search input
    await page.getByTestId('province-select').selectOption('ict');
    const searchInput = page.getByTestId('district-search-input');
    await searchInput.focus();
    await page.keyboard.press('ArrowDown');
    await page.keyboard.press('Enter');
    await assertSelected(page, 'islamabad', 'Islamabad');

    // Re-select Sindh -> Tando Muhammad Khan, Continue, and verify persistence in /district
    await page.getByTestId('province-select').selectOption('sindh');
    await page.getByTestId('district-option-tando-muhammad-khan').scrollIntoViewIfNeeded();
    await page.getByTestId('district-option-tando-muhammad-khan').click();
    await assertSelected(page, 'tando-muhammad-khan', 'Tando Muhammad Khan');
    await page.getByTestId('area-continue-btn').click();
    await expect(page).toHaveURL(/\/onboarding\/livelihoods$/);
    await page.getByTestId('livelihood-crops').click();
    await page.getByTestId('livelihoods-continue-btn').click();
    await page.getByTestId('finish-onboarding-btn').click();

    await page.goto('/district');
    await expect(page.getByTestId('district-hub-heading')).toContainText('Tando Muhammad Khan');
  });

  test('phone 390x844 (touch): scrolls list and taps 5 districts across all 5 regions and persists on Continue', async ({
    browser,
  }) => {
    const context = await browser.newContext({
      viewport: { width: 390, height: 844 },
      hasTouch: true,
      isMobile: true,
    });
    const page = await context.newPage();

    try {
      await signInToAreaStep(page);

      const cases = [
        { prov: 'sindh', id: 'tando-muhammad-khan', name: 'Tando Muhammad Khan', useSearch: false },
        { prov: 'punjab', id: 'multan', name: 'Multan', useSearch: true },
        { prov: 'kp', id: 'peshawar', name: 'Peshawar', useSearch: true },
        { prov: 'balochistan', id: 'quetta', name: 'Quetta', useSearch: true },
        { prov: 'ict', id: 'islamabad', name: 'Islamabad', useSearch: false },
      ] as const;

      for (const c of cases) {
        await page.getByTestId('province-select').selectOption(c.prov);
        if (c.useSearch) {
          await page.getByTestId('district-search-input').fill(c.name);
        }
        const row = page.getByTestId(`district-option-${c.id}`);
        await row.scrollIntoViewIfNeeded();
        await row.tap();
        await assertSelected(page, c.id, c.name);
      }

      // Final selection: Sindh -> Tando Muhammad Khan via touch tap after scrolling
      await page.getByTestId('province-select').selectOption('sindh');
      const listbox = page.getByTestId('district-listbox');
      await listbox.evaluate((el) => {
        el.scrollTop = el.scrollHeight;
      });
      const tmkRow = page.getByTestId('district-option-tando-muhammad-khan');
      await tmkRow.scrollIntoViewIfNeeded();
      await tmkRow.tap();
      await assertSelected(page, 'tando-muhammad-khan', 'Tando Muhammad Khan');

      await page.getByTestId('area-continue-btn').tap();
      await expect(page).toHaveURL(/\/onboarding\/livelihoods$/);
      await page.getByTestId('livelihood-crops').tap();
      await page.getByTestId('livelihoods-continue-btn').tap();
      await page.getByTestId('finish-onboarding-btn').tap();

      await page.goto('/district');
      await expect(page.getByTestId('district-hub-heading')).toContainText('Tando Muhammad Khan');
    } finally {
      await context.close();
    }
  });
});
