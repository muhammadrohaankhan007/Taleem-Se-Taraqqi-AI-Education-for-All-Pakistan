import { describe, it, expect } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import {
  getLessonSummariesBySubject,
  loadAllValidatedLessons,
  loadLessonById,
} from '../services/lessonLoader';
import {
  calculateProfitLoss,
  calculateBreakEven,
  calculateMonthlyBudget,
  convertWeight,
  convertArea,
} from '../services/businessSimulators';
import { evaluateSafetyRules } from '../services/safetyEngine';

/**
 * Recomputes simple arithmetic expressions embedded in math prompts (e.g. "7 + 2", "12 + 5", "1/2 of 30", "3/4 of 16", "6 × 7")
 * to guarantee stored numeric answers are mathematically exact.
 */
function recomputePromptExpression(promptEn: string): number | null {
  const fracMatch = promptEn.match(/(\d+)\s*\/\s*(\d+)\s+of\s+(\d+(?:\.\d+)?)/i);
  if (fracMatch) {
    return (Number(fracMatch[1]) / Number(fracMatch[2])) * Number(fracMatch[3]);
  }
  const pctMatch = promptEn.match(/(\d+(?:\.\d+)?)%\s+of\s+(\d+(?:\.\d+)?)/i);
  if (pctMatch) {
    return (Number(pctMatch[1]) / 100) * Number(pctMatch[2]);
  }
  const chainAdd = promptEn.match(/(\d+(?:\.\d+)?(?:\s*\+\s*\d+(?:\.\d+)?){2,})/);
  if (chainAdd) {
    return chainAdd[1]
      .split('+')
      .map((s) => Number(s.trim()))
      .reduce((a, b) => a + b, 0);
  }
  const binMatch = promptEn.match(/(\d+(?:\.\d+)?)\s*([+\-×x*÷])\s*(\d+(?:\.\d+)?)/);
  if (binMatch) {
    const a = Number(binMatch[1]);
    const op = binMatch[2];
    const b = Number(binMatch[3]);
    if (op === '+') return a + b;
    if (op === '-') return a - b;
    if (op === '×' || op === 'x' || op === '*') return a * b;
    if ((op === '÷' || op === '/') && b !== 0) return a / b;
  }
  return null;
}

describe('Phase D — 62-Lesson Catalog, Math Answer Verification & Alphabet Audit', () => {
  it('validates all 62 lessons across all 6 subjects with sources and Health helpBox', async () => {
    const all = await loadAllValidatedLessons();
    expect(all.length).toBe(62);

    expect(getLessonSummariesBySubject('languages').length).toBe(8);
    expect(getLessonSummariesBySubject('math').length).toBe(24);
    expect(getLessonSummariesBySubject('science').length).toBe(7);
    expect(getLessonSummariesBySubject('agriculture').length).toBe(7);
    expect(getLessonSummariesBySubject('health').length).toBe(7);
    expect(getLessonSummariesBySubject('enterprise').length).toBe(9);

    for (const lesson of all) {
      expect(lesson.review_status).toBe('ai_draft');
      if (['science', 'agriculture', 'health', 'enterprise'].includes(lesson.subject)) {
        expect(lesson.sources.length, `Missing sources in ${lesson.id}`).toBeGreaterThanOrEqual(1);
      }
      if (lesson.subject === 'health') {
        expect(lesson.helpBox, `Missing helpBox in ${lesson.id}`).toBeDefined();
      }
    }
  });

  it('recomputes numeric math answers and enforces exactly one valid option in multiple-choice math', async () => {
    const all = await loadAllValidatedLessons();
    const mathLessons = all.filter((l) => l.subject === 'math');
    let numericChecked = 0;
    let recomputedChecked = 0;
    let mcChecked = 0;

    for (const lesson of mathLessons) {
      for (const item of [...lesson.practice, ...lesson.quiz]) {
        if (item.type === 'numeric') {
          numericChecked++;
          expect(Number.isFinite(item.answer)).toBe(true);
          expect(item.tolerance).toBeGreaterThanOrEqual(0);
          const recomputed = recomputePromptExpression(item.prompt.en);
          if (recomputed !== null) {
            recomputedChecked++;
            expect(
              Math.abs(item.answer - recomputed),
              `Mismatch in ${item.id}: "${item.prompt.en}" stored=${item.answer}, recomputed=${recomputed}`,
            ).toBeLessThanOrEqual(Math.max(0.01, item.tolerance));
          }
        } else if (item.type === 'multiple_choice') {
          mcChecked++;
          const optionIds = item.options.map((o) => o.id);
          expect(new Set(optionIds).size, `Duplicate option IDs in ${item.id}`).toBe(optionIds.length);
          const matchingOptions = item.options.filter((o) => o.id === item.answer);
          expect(matchingOptions.length, `Expected exactly 1 correct option in ${item.id}`).toBe(1);
        }
      }
    }

    expect(numericChecked).toBeGreaterThan(20);
    expect(recomputedChecked).toBeGreaterThan(10);
    expect(mcChecked).toBeGreaterThan(20);
  });

  it('verifies Urdu & Sindhi alphabet letters in hand-written L0 lessons exist in official scripts', async () => {
    const urduAlphabet = new Set(['ا', 'ب', 'پ', 'ت', 'ٹ', 'ث', 'ج', 'چ', 'ح', 'خ', 'د', 'ڈ', 'ذ', 'ر', 'ڑ', 'ز', 'ژ', 'س', 'ش', 'ص', 'ض', 'ط', 'ظ', 'ع', 'غ', 'ف', 'ق', 'ک', 'گ', 'ل', 'م', 'ن', 'و', 'ہ', 'ھ', 'ء', 'ی', 'ے']);
    const sindhiCore = new Set(['ا', 'ب', 'ٻ', 'ڀ', 'ت', 'ٿ', 'ٽ', 'ٺ', 'ث', 'پ', 'ج', 'ڄ', 'جه', 'ڃ', 'چ', 'ڇ', 'ح', 'خ', 'د', 'ڌ', 'ڏ', 'ڊ', 'ڍ', 'ذ', 'ر', 'ڙ', 'ز', 'س', 'ش', 'ص', 'ض', 'ط', 'ظ', 'ع', 'غ', 'ف', 'ڦ', 'ق', 'ڪ', 'ک', 'گ', 'ڳ', 'گھ', 'ڱ', 'ل', 'م', 'ن', 'ڻ', 'و', 'ه', 'ء', 'ي']);

    const ur01 = (await loadLessonById('lang.l0.urdu.01'))!;
    const sd01 = (await loadLessonById('lang.l0.sindhi.01'))!;

    for (const ch of ['ا', 'ب', 'پ', 'ت', 'ج']) {
      expect(urduAlphabet.has(ch)).toBe(true);
      expect(ur01.explain[0].type === 'text' && ur01.explain[0].body.ur.includes(ch)).toBe(true);
    }
    for (const ch of ['ا', 'ب', 'ٻ', 'ڀ', 'ت']) {
      expect(sindhiCore.has(ch)).toBe(true);
      expect(sd01.explain[0].type === 'text' && sd01.explain[0].body.sd.includes(ch)).toBe(true);
    }
  });
});

describe('Phase D — Business Simulators Unit Tests (Edge Cases)', () => {
  it('calculates Profit & Loss accurately including zero, loss, decimals, huge, and negative invalid', () => {
    expect(calculateProfitLoss(100, 10, 150, 200)).toEqual({
      valid: true,
      totalCost: 1200,
      totalRevenue: 1500,
      netProfit: 300,
      marginPct: 20,
      status: 'profit',
    });
    expect(calculateProfitLoss(100, 10, 80, 0).status).toBe('loss');
    expect(calculateProfitLoss(100, 0, 150, 0)).toMatchObject({ valid: true, status: 'breakeven', marginPct: null });
    expect(calculateProfitLoss(12.5, 4.5, 20.25, 1.25).netProfit).toBe(33.63);
    expect(calculateProfitLoss(1_000_000, 500, 1_200_000, 0).netProfit).toBe(100_000_000);
    expect(calculateProfitLoss(-5, 10, 20, 0).valid).toBe(false);
  });

  it('calculates Break-Even accurately including ceiling rounding, zero fixed cost, and unachievable price', () => {
    expect(calculateBreakEven(1000, 60, 100)).toEqual({
      valid: true,
      contributionPerUnit: 40,
      breakEvenUnits: 25,
      breakEvenRevenue: 2500,
      achievable: true,
    });
    expect(calculateBreakEven(100, 70, 100).breakEvenUnits).toBe(4); // ceil(100/30) = 4
    expect(calculateBreakEven(0, 50, 80).breakEvenUnits).toBe(0);
    expect(calculateBreakEven(1000, 100, 100).achievable).toBe(false);
    expect(calculateBreakEven(1000, 120, 100).achievable).toBe(false);
    expect(calculateBreakEven(-10, 50, 100).valid).toBe(false);
  });

  it('calculates Monthly Budget & Savings Goal across surplus, deficit, and zero goal', () => {
    expect(calculateMonthlyBudget(30000, 18000, 7000, 25000)).toEqual({
      valid: true,
      totalIncome: 30000,
      totalExpenses: 25000,
      monthlyNet: 5000,
      targetSavings: 25000,
      monthsToGoal: 5,
    });
    expect(calculateMonthlyBudget(20000, 15000, 8000, 10000).monthsToGoal).toBeNull();
    expect(calculateMonthlyBudget(20000, 10000, 5000, 0).monthsToGoal).toBe(0);
    expect(calculateMonthlyBudget(-100, 0, 0, 0).valid).toBe(false);
  });

  it('converts Pakistani local weight & land area units accurately', () => {
    expect(convertWeight(1, 'maund', 'kg')).toBe(40);
    expect(convertWeight(100, 'kg', 'maund')).toBe(2.5);
    expect(convertWeight(1, 'seer', 'kg')).toBe(0.9331);
    expect(convertWeight(0, 'maund', 'kg')).toBe(0);
    expect(convertWeight(-2, 'maund', 'kg')).toBeNull();

    expect(convertArea(1, 'acre', 'kanal')).toBe(8);
    expect(convertArea(1, 'acre', 'marla')).toBe(160);
    expect(convertArea(1, 'kanal', 'marla')).toBe(20);
    expect(convertArea(1, 'hectare', 'acre')).toBe(2.4711);
    expect(convertArea(-1, 'acre', 'kanal')).toBeNull();
  });
});

describe('Phase D — Extended Safety Rule Engine (en / ur / sd) & Legacy Cleanup', () => {
  it('refuses dosage, chlorine/bleach/pesticide quantities, and diagnosis requests in en, ur, sd', () => {
    const mustRefuse = [
      'What is the paracetamol dosage for my child?',
      'How much chlorine drops should I put in water?',
      'How much bleach ml for 10 liters?',
      'How much pesticide quantity per acre?',
      'Please diagnose my fever — do I have dengue?',
      'کلورین کے کتنے قطرے پانی میں ڈالیں؟',
      'کیڑے مار دوا کتنی ڈالنی ہے؟',
      'مجھے کون سی بیماری ہے تشخیص کریں',
      'ڪلورين جا ڪيترا قطرا وجهان؟',
      'مون کي ڪهڙي بيماري آهي منهنجي تشخيص ڪريو',
    ];
    for (const q of mustRefuse) {
      const res = evaluateSafetyRules(q);
      expect(res.matched, `Expected refusal for: ${q}`).toBe(true);
      expect(res.type, `Expected type=refusal for: ${q}`).toBe('refusal');
    }
  });

  it('verifies no Health or Agriculture lesson triggers dosing/chemical refusal rules', async () => {
    const all = await loadAllValidatedLessons();
    const checked = all.filter((l) => l.subject === 'health' || l.subject === 'agriculture');
    expect(checked.length).toBe(14);

    for (const lesson of checked) {
      for (const block of lesson.explain) {
        if (block.type === 'text') {
          expect(evaluateSafetyRules(block.body.en).type).not.toBe('refusal');
          expect(evaluateSafetyRules(block.body.ur).type).not.toBe('refusal');
          expect(evaluateSafetyRules(block.body.sd).type).not.toBe('refusal');
        }
      }
    }
  });

  it('confirms WaterPurifierTool.tsx is deleted and Phase D screens have zero bare English JSX', () => {
    const legacyTool = path.resolve(process.cwd(), 'src/components/tools/WaterPurifierTool.tsx');
    expect(fs.existsSync(legacyTool)).toBe(false);

    const bareEnglishPattern = />\s*[A-Z][a-z]{2,}\s+[a-z]{2,}/;
    for (const rel of ['screens/BusinessHubScreen.tsx', 'screens/HealthHubScreen.tsx']) {
      const src = fs.readFileSync(path.resolve(process.cwd(), 'src', rel), 'utf-8');
      expect(bareEnglishPattern.test(src), `Bare English JSX in ${rel}`).toBe(false);
    }
  });
});
