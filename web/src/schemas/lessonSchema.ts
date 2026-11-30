import { z } from 'zod';
import type { Language } from '../types';

export const LocalizedStringSchema = z.object({
  en: z.string(),
  ur: z.string(),
  sd: z.string(),
});

export type LocalizedString = z.infer<typeof LocalizedStringSchema>;

export const SpeechHintSchema = z.object({
  hi: z.string().optional(),
  en: z.string().optional(),
});

export type SpeechHint = z.infer<typeof SpeechHintSchema>;

/**
 * Rule 3: Never silently fall back to English if ur or sd is missing.
 * Show an explicit "Not yet translated" marker instead.
 */
export function resolveLocalized(
  text: LocalizedString,
  lang: Language,
  missingLabel: string,
): string {
  const val = text[lang]?.trim();
  if (val) return val;
  return `[${missingLabel}]`;
}

export const LessonLevelSchema = z.enum(['L0', 'L1', 'L2', 'L3', 'L4', 'L5']);
export type LessonLevel = z.infer<typeof LessonLevelSchema>;

export const LessonSubjectSchema = z.enum([
  'languages',
  'math',
  'science',
  'agriculture',
  'health',
  'enterprise',
]);
export type LessonSubject = z.infer<typeof LessonSubjectSchema>;

export const ExplainBlockSchema = z.discriminatedUnion('type', [
  z.object({
    type: z.literal('text'),
    heading: LocalizedStringSchema,
    body: LocalizedStringSchema,
  }),
  z.object({
    type: z.literal('diagram'),
    heading: LocalizedStringSchema,
    visual: z.string().min(1),
    caption: LocalizedStringSchema,
  }),
  z.object({
    type: z.literal('district_fact'),
    heading: LocalizedStringSchema,
    factCategory: z.enum(['crops', 'livestock', 'demographics']),
    intro: LocalizedStringSchema,
  }),
]);

export const WorkedExampleStepSchema = z.object({
  prompt: LocalizedStringSchema,
  calculationOrNote: LocalizedStringSchema,
  result: LocalizedStringSchema,
});

export const WorkedExampleSchema = z.object({
  title: LocalizedStringSchema,
  steps: z.array(WorkedExampleStepSchema).min(2),
});

const BaseExerciseFields = {
  id: z.string().min(1),
  prompt: LocalizedStringSchema,
  speech: SpeechHintSchema.optional(),
  hints: z.array(LocalizedStringSchema).min(1),
  explanationRight: LocalizedStringSchema,
  explanationWrong: LocalizedStringSchema,
};

export const MultipleChoiceItemSchema = z.object({
  ...BaseExerciseFields,
  type: z.literal('multiple_choice'),
  options: z
    .array(
      z.object({
        id: z.string().min(1),
        label: LocalizedStringSchema,
      }),
    )
    .min(2),
  answer: z.string().min(1),
});

export const NumericItemSchema = z.object({
  ...BaseExerciseFields,
  type: z.literal('numeric'),
  answer: z.number(),
  tolerance: z.number().nonnegative().default(0),
  unitLabel: LocalizedStringSchema.optional(),
});

export const OrderingItemSchema = z.object({
  ...BaseExerciseFields,
  type: z.literal('ordering'),
  items: z
    .array(
      z.object({
        id: z.string().min(1),
        label: LocalizedStringSchema,
      }),
    )
    .min(3),
  correctOrder: z.array(z.string().min(1)).min(3),
});

export const MatchingItemSchema = z.object({
  ...BaseExerciseFields,
  type: z.literal('matching'),
  pairs: z
    .array(
      z.object({
        id: z.string().min(1),
        left: LocalizedStringSchema,
        right: LocalizedStringSchema,
      }),
    )
    .min(2),
});

export const DragToSortItemSchema = z.object({
  ...BaseExerciseFields,
  type: z.literal('drag_to_sort'),
  buckets: z
    .array(
      z.object({
        id: z.string().min(1),
        label: LocalizedStringSchema,
      }),
    )
    .min(2),
  cards: z
    .array(
      z.object({
        id: z.string().min(1),
        label: LocalizedStringSchema,
        bucketId: z.string().min(1),
      }),
    )
    .min(2),
});

export const ExerciseItemSchema = z.discriminatedUnion('type', [
  MultipleChoiceItemSchema,
  NumericItemSchema,
  OrderingItemSchema,
  MatchingItemSchema,
  DragToSortItemSchema,
]);

export type ExerciseItem = z.infer<typeof ExerciseItemSchema>;

export const LessonSchema = z.object({
  id: z.string().min(1),
  subject: LessonSubjectSchema,
  level: LessonLevelSchema,
  order: z.number().int().positive(),
  prerequisites: z.array(z.string()),
  skills: z.array(z.string().min(1)).min(1),
  title: LocalizedStringSchema,
  objective: LocalizedStringSchema,
  speech: SpeechHintSchema.optional(),
  explain: z.array(ExplainBlockSchema).min(2),
  workedExample: WorkedExampleSchema,
  practice: z.array(ExerciseItemSchema).min(4).max(6),
  quiz: z.array(ExerciseItemSchema).length(5),
  remediation: z.object({
    title: LocalizedStringSchema,
    explanation: LocalizedStringSchema,
    example: LocalizedStringSchema,
  }),
  helpBox: z
    .object({
      title: LocalizedStringSchema,
      body: LocalizedStringSchema,
      referral: LocalizedStringSchema,
    })
    .optional(),
  districtContext: z.object({
    uses: z.array(z.enum(['crops', 'livestock', 'demographics', 'livelihoods'])),
    templateKey: z.string().optional(),
  }),
  illustrativeCurrencyNote: z.boolean().optional(),
  review_status: z.literal('ai_draft'),
  sources: z.array(z.string()),
});

export type Lesson = z.infer<typeof LessonSchema>;

export interface LessonSummary {
  id: string;
  subject: LessonSubject;
  level: LessonLevel;
  order: number;
  prerequisites: string[];
  skills: string[];
  title: LocalizedString;
  objective: LocalizedString;
  districtContext: {
    uses: ('crops' | 'livestock' | 'demographics' | 'livelihoods')[];
  };
  review_status: 'ai_draft';
  path: string;
}
