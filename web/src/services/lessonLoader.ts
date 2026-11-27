import { LessonSchema, type Lesson, type LessonSubject, type LessonLevel } from '../schemas/lessonSchema';

const lessonModules = import.meta.glob('../content/lessons/**/*.json', { eager: true });

const LEVEL_RANK: Record<LessonLevel, number> = {
  L0: 0,
  L1: 1,
  L2: 2,
  L3: 3,
  L4: 4,
  L5: 5,
};

let cachedLessons: Lesson[] | null = null;

export function getAllValidatedLessons(): Lesson[] {
  if (cachedLessons) return cachedLessons;
  const loaded: Lesson[] = [];
  for (const [filePath, mod] of Object.entries(lessonModules)) {
    const raw = (mod as { default?: unknown }).default ?? mod;
    const parsed = LessonSchema.safeParse(raw);
    if (!parsed.success) {
      throw new Error(`Invalid lesson JSON at ${filePath}: ${parsed.error.message}`);
    }
    loaded.push(parsed.data);
  }
  loaded.sort((a, b) => {
    if (a.subject !== b.subject) return a.subject.localeCompare(b.subject);
    if (a.level !== b.level) return LEVEL_RANK[a.level] - LEVEL_RANK[b.level];
    return a.order - b.order;
  });
  cachedLessons = loaded;
  return loaded;
}

export function getLessonsBySubject(subject: LessonSubject): Lesson[] {
  return getAllValidatedLessons().filter((l) => l.subject === subject);
}

export function getLessonById(id: string): Lesson | undefined {
  return getAllValidatedLessons().find((l) => l.id === id);
}
