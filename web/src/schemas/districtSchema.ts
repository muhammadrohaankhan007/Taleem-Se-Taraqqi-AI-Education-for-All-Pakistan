import { z } from 'zod';

export const TrilingualTextSchema = z.object({
  en: z.string().min(1),
  ur: z.string().min(1),
  sd: z.string().min(1),
});

export const FactCategorySchema = z.enum([
  'demographics',
  'crops',
  'livestock',
  'fruits_vegetables',
  'markets',
  'industry',
  'risks',
]);

export const SeasonSchema = z.enum(['annual', 'kharif', 'rabi', 'n/a']);

export const ConfidenceSchema = z.enum(['official', 'derived', 'placeholder']);

export const DistrictFactSchema = z.object({
  id: z.string().min(1),
  category: FactCategorySchema,
  label: TrilingualTextSchema,
  value: z.number().nonnegative().nullable(),
  unit: z.string().min(1),
  original_value: z.number().nonnegative().nullable(),
  original_unit: z.string().min(1),
  season: SeasonSchema,
  year: z.string().min(4),
  source_id: z.string().min(1),
  source_ref: z.string().min(1),
  retrieved_on: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  confidence: ConfidenceSchema,
  notes: z.string(),
});

export type DistrictFact = z.infer<typeof DistrictFactSchema>;

export const DerivedTopCropSchema = z.object({
  crop_key: z.string().min(1),
  label: TrilingualTextSchema,
  area_acres: z.number().nonnegative(),
  production_value: z.number().nonnegative(),
  production_unit: z.string().min(1),
  season: SeasonSchema,
  year: z.string().min(4),
  source_id: z.string().min(1),
  confidence: z.literal('derived'),
  notes: z.string().min(1),
});

export const DistrictProfileSchema = z.object({
  id: z.string().min(1),
  province_id: z.string().min(1),
  name: TrilingualTextSchema,
  tier: z.enum(['tier_a', 'tier_b', 'tier_c']),
  review_status: z.literal('ai_draft'),
  retrieved_on: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  facts: z.array(DistrictFactSchema),
  derived: z.object({
    top_crops_by_area: z.array(DerivedTopCropSchema),
  }),
});

export type DistrictProfile = z.infer<typeof DistrictProfileSchema>;

export const ProvinceProfileSchema = z.object({
  id: z.string().min(1),
  name: TrilingualTextSchema,
  review_status: z.literal('ai_draft'),
  retrieved_on: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  district_count: z.number().int().nonnegative(),
  facts: z.array(DistrictFactSchema),
});

export type ProvinceProfile = z.infer<typeof ProvinceProfileSchema>;

export const SourceEntrySchema = z.object({
  source_id: z.string().min(1),
  title: z.string().min(1),
  year: z.string().min(4),
  url: z.string().url(),
  filename: z.string().min(1),
  sha256: z.string().min(16).nullable(),
  bytes: z.number().int().nonnegative(),
  retrieved_on: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  http_status: z.number().int().nullable(),
});

export type SourceEntry = z.infer<typeof SourceEntrySchema>;
