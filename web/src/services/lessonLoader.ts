import manifestData from '../content/lessons/manifest.json';
import {
  LessonSchema,
  type Lesson,
  type LessonSubject,
  type LessonSummary,
} from '../schemas/lessonSchema';

// Lazy dynamic imports: each lesson JSON is split into its own small chunk
const lazyLessonModules = import.meta.glob('../content/lessons/*/*/*.json');

const summaries: LessonSummary[] = manifestData as LessonSummary[];
const loadedCache = new Map<string, Lesson>();

export function getAllLessonSummaries(): LessonSummary[] {
  return summaries;
}

export function getLessonSummariesBySubject(subject: LessonSubject): LessonSummary[] {
  return summaries.filter((s) => s.subject === subject);
}

export function getLessonSummaryById(id: string): LessonSummary | undefined {
  return summaries.find((s) => s.id === id);
}

export async function loadLessonById(id: string): Promise<Lesson | undefined> {
  const cached = loadedCache.get(id);
  if (cached) return cached;

  const summary = getLessonSummaryById(id);
  if (!summary) return undefined;

  const key = `../content/lessons/${summary.path.replace(/^\.\//, '')}`;
  const loader = lazyLessonModules[key];
  if (!loader) return undefined;

  const mod = (await loader()) as { default?: unknown };
  const raw = mod.default ?? mod;
  const parsed = LessonSchema.safeParse(raw);
  if (!parsed.success) {
    throw new Error(`Invalid lesson JSON for ${id}: ${parsed.error.message}`);
  }
  loadedCache.set(id, parsed.data);
  return parsed.data;
}

export async function loadAllValidatedLessons(): Promise<Lesson[]> {
  const results = await Promise.all(summaries.map((s) => loadLessonById(s.id)));
  return results.filter((l): l is Lesson => Boolean(l));
}
