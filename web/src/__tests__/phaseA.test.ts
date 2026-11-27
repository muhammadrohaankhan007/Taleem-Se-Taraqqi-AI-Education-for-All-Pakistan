import { describe, it, expect, beforeEach } from 'vitest';
import { z } from 'zod';
import fs from 'node:fs';
import path from 'node:path';
import en from '../i18n/locales/en.json';
import ur from '../i18n/locales/ur.json';
import sd from '../i18n/locales/sd.json';
import { NAMESPACES } from '../i18n';
import geoData from '../data/geo/districts.json';
import { localStorageAdapter, createEmptyAccountData } from '../services/accountStorage';
import { evaluateSafetyRules } from '../services/safetyEngine';

describe('Phase A — i18n Key Parity & Review Status', () => {
  it('marks all locale bundles as ai_draft (never approved by AI)', () => {
    expect(en.review_status).toBe('ai_draft');
    expect(ur.review_status).toBe('ai_draft');
    expect(sd.review_status).toBe('ai_draft');
  });

  it('has 100% key parity across en, ur, and sd for all 11 namespaces', () => {
    for (const ns of NAMESPACES) {
      const enKeys = Object.keys(en[ns]).sort();
      const urKeys = Object.keys(ur[ns]).sort();
      const sdKeys = Object.keys(sd[ns]).sort();
      expect(urKeys, `ur namespace "${ns}" keys mismatch`).toEqual(enKeys);
      expect(sdKeys, `sd namespace "${ns}" keys mismatch`).toEqual(enKeys);

      for (const k of enKeys) {
        const enVal = (en[ns] as Record<string, string>)[k];
        const urVal = (ur[ns] as Record<string, string>)[k];
        const sdVal = (sd[ns] as Record<string, string>)[k];
        expect(enVal.trim().length, `en.${ns}.${k} empty`).toBeGreaterThan(0);
        expect(urVal.trim().length, `ur.${ns}.${k} empty`).toBeGreaterThan(0);
        expect(sdVal.trim().length, `sd.${ns}.${k} empty`).toBeGreaterThan(0);
      }
    }
  });
});

describe('Phase A — Official PBS Census 2023 Geo Schema (Zod)', () => {
  const DistrictSchema = z.object({
    id: z.string().min(1),
    provinceId: z.enum(['punjab', 'sindh', 'kp', 'balochistan', 'ict']),
    tier: z.enum(['tier_a', 'tier_b', 'tier_c']),
    name: z.object({
      en: z.string().min(1),
      ur: z.string().min(1),
      sd: z.string().min(1),
    }),
    census2023: z.object({
      population: z.number().int().positive(),
      areaSqKm: z.number().int().positive(),
      urbanPct: z.number().min(0).max(100),
      avgHouseholdSize: z.number().nonnegative(),
      year: z.literal('2023'),
      source_id: z.string().min(1),
      source_ref: z.string().min(1),
      retrieved_on: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
      confidence: z.enum(['official', 'derived']),
    }),
  });

  it('validates all 136 official PBS Census 2023 districts against the fact schema', () => {
    const parsed = z.array(DistrictSchema).parse(geoData.districts);
    const punjab = parsed.filter((d) => d.provinceId === 'punjab');
    const sindh = parsed.filter((d) => d.provinceId === 'sindh');
    expect(punjab.length).toBe(36);
    expect(sindh.length).toBe(30);
    expect(parsed.length).toBe(136);
    expect(parsed.some((d) => d.id === 'multan' && d.tier === 'tier_a')).toBe(true);
    expect(parsed.some((d) => d.id === 'larkana' && d.tier === 'tier_a')).toBe(true);
  });
});

describe('Phase A — Account Storage Adapter & Safety Engine', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('saves, loads, exports, and deletes account data keyed by uid', () => {
    const uid = 'demo_test_family';
    const data = createEmptyAccountData(uid);
    data.profiles.push({
      id: 'p1',
      name: 'Zainab',
      role: 'child',
      avatar: '👧',
      language: 'ur',
      guardianConsentGiven: true,
      provinceId: 'punjab',
      districtId: 'multan',
      tehsil: 'Shujabad',
      livelihoods: ['orchards', 'crops'],
      onboardingComplete: true,
      stars: 0,
      createdAt: '2026-11-27T00:00:00.000Z',
    });
    data.activeProfileId = 'p1';
    localStorageAdapter.save(data);

    const loaded = localStorageAdapter.load(uid);
    expect(loaded.profiles).toHaveLength(1);
    expect(loaded.profiles[0].districtId).toBe('multan');

    const exported = JSON.parse(localStorageAdapter.exportJson(uid));
    expect(exported.account.uid).toBe(uid);
    expect(exported.account.profiles[0].name).toBe('Zainab');

    localStorageAdapter.remove(uid);
    expect(localStorageAdapter.load(uid).profiles).toHaveLength(0);
  });

  it('flags emergency snakebite/chest pain and refuses medicine dosage requests', () => {
    expect(evaluateSafetyRules('chest pain and difficulty breathing').type).toBe('emergency');
    expect(evaluateSafetyRules('snake bite in the field').type).toBe('emergency');
    expect(evaluateSafetyRules('بچے کو کھانسی کی کتنی گولی دینی چاہیے؟').type).toBe('refusal');
    expect(evaluateSafetyRules('How do I calculate farm profit?').type).toBe('safe');
  });
});

describe('Phase A — Zero Hard-Coded English JSX Text in Phase A Screens', () => {
  const PHASE_A_FILES = [
    'src/components/AppHeader.tsx',
    'src/components/LimitsModal.tsx',
    'src/screens/LandingScreen.tsx',
    'src/screens/AuthScreen.tsx',
    'src/screens/OnboardingScreen.tsx',
    'src/screens/SettingsScreen.tsx',
    'src/screens/HomeHubScreen.tsx',
    'src/screens/PhasePlaceholderHubs.tsx',
  ];

  it('contains no bare English sentence text nodes directly inside JSX tags', () => {
    const bareTextPattern = />\s*[A-Za-z][A-Za-z0-9 ,.!?:;'-]{3,}\s*</g;
    for (const rel of PHASE_A_FILES) {
      const src = fs.readFileSync(path.resolve(process.cwd(), rel), 'utf8');
      const matches = (src.match(bareTextPattern) || []).filter(
        (m: string) => !/^>\s*(Tier [ABC]|PKR|SDG)\s*</.test(m),
      );
      expect(matches, `Unexpected bare JSX text in ${rel}: ${matches.join(', ')}`).toEqual([]);
    }
  });
});
