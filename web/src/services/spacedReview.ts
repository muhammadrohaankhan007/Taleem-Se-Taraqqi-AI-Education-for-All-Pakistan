import type { Lesson, LessonLevel, LessonSubject, LessonSummary } from '../schemas/lessonSchema';

export type LessonLike = Lesson | LessonSummary;

export interface MasteryRecord {
  lessonId: string;
  scorePct: number;
  correctCount: number;
  totalCount: number;
  passed: boolean;
  attempts: number;
  lastAttemptAt: string;
}

export interface SpacedReviewItem {
  lessonId: string;
  skill: string;
  box: number; // Leitner box 1..5
  nextReviewAt: string; // ISO date string
  lastReviewedAt: string;
}

export const MASTERY_THRESHOLD_PCT = 80;
export const LEITNER_INTERVAL_DAYS = [1, 3, 7, 14, 30] as const;

export function evaluateMastery(correctCount: number, totalCount: number): {
  scorePct: number;
  passed: boolean;
  needsRemediation: boolean;
} {
  const safeTotal = Math.max(1, totalCount);
  const scorePct = Math.round((correctCount / safeTotal) * 100);
  const passed = scorePct >= MASTERY_THRESHOLD_PCT;
  return {
    scorePct,
    passed,
    needsRemediation: !passed,
  };
}

export function scheduleReviewItem(
  existing: SpacedReviewItem | undefined,
  lessonId: string,
  skill: string,
  passed: boolean,
  now: Date = new Date(),
): SpacedReviewItem {
  const nextBox = passed ? Math.min(5, (existing?.box ?? 0) + 1) : 1;
  const intervalDays = LEITNER_INTERVAL_DAYS[nextBox - 1] ?? 1;
  const nextDate = new Date(now.getTime() + intervalDays * 24 * 60 * 60 * 1000);
  return {
    lessonId,
    skill,
    box: nextBox,
    lastReviewedAt: now.toISOString(),
    nextReviewAt: nextDate.toISOString(),
  };
}

export function getDueReviewItems(
  items: SpacedReviewItem[],
  now: Date = new Date(),
): SpacedReviewItem[] {
  const nowMs = now.getTime();
  return items
    .filter((item) => new Date(item.nextReviewAt).getTime() <= nowMs)
    .sort((a, b) => new Date(a.nextReviewAt).getTime() - new Date(b.nextReviewAt).getTime());
}

export function isLessonUnlocked(
  lesson: LessonLike,
  masteryMap: Record<string, MasteryRecord>,
  startingLevel?: LessonLevel,
): boolean {
  if (lesson.prerequisites.length === 0) return true;
  // If per-subject placement placed the learner at this level or higher, entry lesson of that level is open
  const levelOrder: Record<LessonLevel, number> = { L0: 0, L1: 1, L2: 2, L3: 3, L4: 4, L5: 5 };
  if (startingLevel && levelOrder[lesson.level] <= levelOrder[startingLevel] && lesson.order === 1) {
    return true;
  }
  return lesson.prerequisites.every((preId) => Boolean(masteryMap[preId]?.passed));
}

export interface PlacementResult {
  languages: LessonLevel;
  math: LessonLevel;
}

export function computePerSubjectPlacement(
  langCorrect: number,
  mathCorrect: number,
): PlacementResult {
  const languages: LessonLevel = langCorrect >= 3 ? 'L1' : 'L0';
  const math: LessonLevel = mathCorrect >= 4 ? 'L3' : mathCorrect >= 2 ? 'L2' : 'L1';
  return { languages, math };
}

export interface RecommendedLesson {
  lesson: LessonLike;
  reasonKey: 'reasonLivelihood' | 'reasonPlacement' | 'reasonNextStep';
}

export function recommendNextLesson(
  lessons: LessonLike[],
  masteryMap: Record<string, MasteryRecord>,
  subjectLevels: Partial<Record<LessonSubject, LessonLevel>>,
  livelihoods: string[],
): RecommendedLesson | null {
  const unlockedUnmastered = lessons.filter(
    (l) => !masteryMap[l.id]?.passed && isLessonUnlocked(l, masteryMap, subjectLevels[l.subject]),
  );
  if (unlockedUnmastered.length === 0) {
    return lessons[0] ? { lesson: lessons[0], reasonKey: 'reasonNextStep' } : null;
  }

  // Prefer a lesson matching confirmed family livelihoods if available
  const hasAgOrShop = livelihoods.some((x) => ['crops', 'orchards', 'livestock', 'shop'].includes(x));
  if (hasAgOrShop) {
    const livelihoodMatch = unlockedUnmastered.find(
      (l) =>
        l.districtContext.uses.includes('crops') ||
        l.districtContext.uses.includes('livestock') ||
        l.districtContext.uses.includes('livelihoods'),
    );
    if (livelihoodMatch) {
      return { lesson: livelihoodMatch, reasonKey: 'reasonLivelihood' };
    }
  }

  // Otherwise prefer the learner's placed starting level
  const placedMatch = unlockedUnmastered.find((l) => subjectLevels[l.subject] === l.level);
  if (placedMatch) {
    return { lesson: placedMatch, reasonKey: 'reasonPlacement' };
  }

  return { lesson: unlockedUnmastered[0], reasonKey: 'reasonNextStep' };
}
