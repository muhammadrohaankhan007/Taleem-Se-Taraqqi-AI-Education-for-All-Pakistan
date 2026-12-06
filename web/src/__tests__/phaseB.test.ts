import { describe, it, expect } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import {
  DistrictProfileSchema,
  ProvinceProfileSchema,
  SourceEntrySchema,
} from '../schemas/districtSchema';
import geoData from '../data/geo/districts.json';
import sourcesData from '../data/sources.json';
import en from '../i18n/locales/en.json';

describe('Phase B — Nationwide Pakistan District & Province Data Integrity (Zod)', () => {
  it('fixes the Phase A mislabeled-census-metrics bug in en.json', () => {
    expect(en.landing.previewFact1).toBe('Population (Census 2023)');
    expect(en.landing.previewFact2).toBe('Land Area (sq km)');
    expect(en.landing.previewFact3).toBe('Urban Share (%)');
  });

  it('validates all 11 official sources in sources.json', () => {
    expect(sourcesData.sources.length).toBeGreaterThanOrEqual(11);
    for (const s of sourcesData.sources) {
      SourceEntrySchema.parse(s);
    }
  });

  it('covers all 5 PBS Census 2023 provinces/territories (36 Punjab + 30 Sindh + 35 KP + 34 Balochistan + 1 ICT = 136)', () => {
    const counts: Record<string, number> = {};
    for (const d of geoData.districts) {
      counts[d.provinceId] = (counts[d.provinceId] || 0) + 1;
    }
    expect(counts.punjab).toBe(36);
    expect(counts.sindh).toBe(30);
    expect(counts.kp).toBe(35);
    expect(counts.balochistan).toBe(34);
    expect(counts.ict).toBe(1);
    expect(geoData.districts.length).toBe(136);
  });

  it('validates every generated district JSON against DistrictProfileSchema & verifies derived top-crop ordering', () => {
    const dir = path.resolve(process.cwd(), 'src/data/districts');
    const files = fs.readdirSync(dir).filter((f) => f.endsWith('.json'));
    expect(files.length).toBe(136);

    for (const file of files) {
      const raw = JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8'));
      const parsed = DistrictProfileSchema.parse(raw);

      // Verify derived top_crops_by_area is strictly sorted descending
      const areas = parsed.derived.top_crops_by_area.map((c) => c.area_acres);
      for (let i = 1; i < areas.length; i++) {
        expect(areas[i]).toBeLessThanOrEqual(areas[i - 1]);
      }
    }
  });

  it('validates all 7 province/territory JSON files against ProvinceProfileSchema', () => {
    const dir = path.resolve(process.cwd(), 'src/data/provinces');
    const files = fs.readdirSync(dir).filter((f) => f.endsWith('.json'));
    expect(files.length).toBe(7);

    for (const file of files) {
      const raw = JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8'));
      ProvinceProfileSchema.parse(raw);
    }
  });

  it('confirms Multan, Rahim Yar Khan, Larkana, Peshawar, and Quetta have real extracted crops & livestock', () => {
    const dir = path.resolve(process.cwd(), 'src/data/districts');
    for (const id of ['multan', 'rahim-yar-khan', 'larkana', 'peshawar', 'quetta']) {
      const raw = JSON.parse(fs.readFileSync(path.join(dir, `${id}.json`), 'utf8'));
      const parsed = DistrictProfileSchema.parse(raw);
      expect(parsed.tier, `${id} should be tier_a`).toBe('tier_a');
      expect(parsed.facts.some((f) => f.category === 'livestock')).toBe(true);
      expect(parsed.facts.some((f) => f.category === 'crops')).toBe(true);
    }
  });
});
