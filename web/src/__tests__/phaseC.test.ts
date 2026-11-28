import { describe, it, expect } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import {
  getAllLessonSummaries,
  getLessonSummariesBySubject,
  loadAllValidatedLessons,
} from '../services/lessonLoader';
import { LessonSchema, resolveLocalized } from '../schemas/lessonSchema';
import {
  evaluateMastery,
  scheduleReviewItem,
  getDueReviewItems,
  computePerSubjectPlacement,
  isLessonUnlocked,
} from '../services/spacedReview';
import enLocale from '../i18n/locales/en.json';
import urLocale from '../i18n/locales/ur.json';
import sdLocale from '../i18n/locales/sd.json';

function flattenKeys(obj: Record<string, unknown>, prefix = ''): string[] {
  return Object.entries(obj).flatMap(([k, v]) => {
    const key = prefix ? `${prefix}.${k}` : k;
    if (v && typeof v === 'object' && !Array.isArray(v)) {
      return flattenKeys(v as Record<string, unknown>, key);
    }
    return [key];
  });
}

describe('Phase C — Lesson Schema, Content Count & Honesty Guarantees', () => {
  it('loads and validates all core Languages (8) & Math (24) lessons via lazy loader', async () => {
    const all = await loadAllValidatedLessons();
    expect(all.length).toBeGreaterThanOrEqual(32);

    const langLessons = getLessonSummariesBySubject('languages');
    const mathLessons = getLessonSummariesBySubject('math');
    expect(langLessons.length).toBe(8);
    expect(mathLessons.length).toBe(24);

    expect(mathLessons.filter((l) => l.level === 'L1').length).toBe(8);
    expect(mathLessons.filter((l) => l.level === 'L2').length).toBe(8);
    expect(mathLessons.filter((l) => l.level === 'L3').length).toBe(8);

    for (const lesson of all) {
      const parsed = LessonSchema.safeParse(lesson);
      expect(parsed.success).toBe(true);
      expect(lesson.review_status).toBe('ai_draft');
      expect(lesson.practice.length).toBeGreaterThanOrEqual(4);
      expect(lesson.practice.length).toBeLessThanOrEqual(6);
      expect(lesson.quiz.length).toBe(5);
      expect(lesson.workedExample.steps.length).toBeGreaterThanOrEqual(2);
      expect(lesson.title.en.trim().length).toBeGreaterThan(0);
      expect(lesson.title.ur.trim().length).toBeGreaterThan(0);
      expect(lesson.title.sd.trim().length).toBeGreaterThan(0);
    }
  });

  it('never silently falls back to English when Urdu or Sindhi is missing', () => {
    const partial = { en: 'English text', ur: '', sd: '   ' };
    expect(resolveLocalized(partial, 'en', 'Not yet translated')).toBe('English text');
    expect(resolveLocalized(partial, 'ur', 'ابھی ترجمہ نہیں ہوا')).toBe('[ابھی ترجمہ نہیں ہوا]');
    expect(resolveLocalized(partial, 'sd', 'اڃا ترجمو ناهي ٿيو')).toBe('[اڃا ترجمو ناهي ٿيو]');
  });
});

describe('Phase C — Mastery Gate, Remediation, Spaced Review & Placement', () => {
  it('enforces >= 80% mastery threshold and triggers remediation below 80%', () => {
    expect(evaluateMastery(5, 5)).toEqual({ scorePct: 100, passed: true, needsRemediation: false });
    expect(evaluateMastery(4, 5)).toEqual({ scorePct: 80, passed: true, needsRemediation: false });
    expect(evaluateMastery(3, 5)).toEqual({ scorePct: 60, passed: false, needsRemediation: true });
    expect(evaluateMastery(0, 5)).toEqual({ scorePct: 0, passed: false, needsRemediation: true });
  });

  it('schedules deterministic Leitner boxes (1, 3, 7, 14, 30 days) and filters due items', () => {
    const baseNow = new Date('2026-11-27T10:00:00.000Z');
    const box1 = scheduleReviewItem(undefined, 'math.l1.counting.01', 'counting', true, baseNow);
    expect(box1.box).toBe(1);
    expect(box1.nextReviewAt).toBe('2026-11-28T10:00:00.000Z');

    const box2 = scheduleReviewItem(box1, 'math.l1.counting.01', 'counting', true, baseNow);
    expect(box2.box).toBe(2);
    expect(box2.nextReviewAt).toBe('2026-11-30T10:00:00.000Z');

    const resetOnFail = scheduleReviewItem(box2, 'math.l1.counting.01', 'counting', false, baseNow);
    expect(resetOnFail.box).toBe(1);

    const dueNow = getDueReviewItems([box1, box2], new Date('2026-11-29T00:00:00.000Z'));
    expect(dueNow.map((i) => i.box)).toEqual([1]);
  });

  it('computes independent per-subject starting levels and unlocks placed entry lesson', () => {
    expect(computePerSubjectPlacement(1, 4)).toEqual({ languages: 'L0', math: 'L3' });
    expect(computePerSubjectPlacement(3, 2)).toEqual({ languages: 'L1', math: 'L2' });
    expect(computePerSubjectPlacement(0, 0)).toEqual({ languages: 'L0', math: 'L1' });

    const l3Entry = getAllLessonSummaries().find((l) => l.id === 'math.l3.decimals.01')!;
    expect(isLessonUnlocked(l3Entry, {}, 'L1')).toBe(false);
    expect(isLessonUnlocked(l3Entry, {}, 'L3')).toBe(true);
  });
});

describe('Phase C — i18n Key Parity & Zero Bare English JSX Check', () => {
  it('maintains 100% key parity across en.json, ur.json, and sd.json', () => {
    const enKeys = flattenKeys(enLocale as unknown as Record<string, unknown>).sort();
    const urKeys = flattenKeys(urLocale as unknown as Record<string, unknown>).sort();
    const sdKeys = flattenKeys(sdLocale as unknown as Record<string, unknown>).sort();
    expect(urKeys).toEqual(enKeys);
    expect(sdKeys).toEqual(enKeys);
  });

  it('contains no bare English sentence text nodes inside Phase C JSX screens', () => {
    const phaseCFiles = [
      'components/ExerciseRenderer.tsx',
      'screens/LessonPlayerScreen.tsx',
      'screens/SubjectCurriculumScreen.tsx',
      'screens/PlacementQuizScreen.tsx',
      'screens/SpacedReviewScreen.tsx',
    ];
    const bareEnglishPattern = />\s*[A-Z][a-z]{2,}\s+[a-z]{2,}/;
    for (const rel of phaseCFiles) {
      const fullPath = path.resolve(process.cwd(), 'src', rel);
      const source = fs.readFileSync(fullPath, 'utf-8');
      expect(bareEnglishPattern.test(source), `Bare English JSX found in ${rel}`).toBe(false);
    }
  });
});
