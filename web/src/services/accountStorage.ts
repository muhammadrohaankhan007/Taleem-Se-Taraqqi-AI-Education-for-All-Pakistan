import type { Language } from '../types';
import type { LessonLevel, LessonSubject } from '../schemas/lessonSchema';
import type { MasteryRecord, SpacedReviewItem } from './spacedReview';

export type LearnerRole = 'child' | 'adult' | 'elder';
export type FontStyle = 'naskh' | 'nastaliq' | 'gulzar';
export type DigitStyle = 'western' | 'urdu';

export interface FamilyLearnerProfile {
  id: string;
  name: string;
  role: LearnerRole;
  avatar: string;
  language: Language;
  guardianConsentGiven: boolean;
  provinceId: string | null;
  districtId: string | null;
  tehsil: string;
  livelihoods: string[];
  onboardingComplete: boolean;
  stars: number;
  subjectLevels?: Partial<Record<LessonSubject, LessonLevel>>;
  lessonMastery?: Record<string, MasteryRecord>;
  reviewQueue?: SpacedReviewItem[];
  gentleStreakDays?: number;
  lastStudiedDate?: string;
  createdAt: string;
}

export interface AccountData {
  uid: string;
  profiles: FamilyLearnerProfile[];
  activeProfileId: string | null;
  fontStyle: FontStyle;
  digitStyle: DigitStyle;
  updatedAt: string;
}

export interface StorageAdapter {
  load(uid: string): AccountData;
  save(data: AccountData): void;
  remove(uid: string): void;
  exportJson(uid: string): string;
}

export const MAX_FAMILY_PROFILES = 6;
const ACCOUNT_PREFIX = 'tst_account_v2_';

export function createEmptyAccountData(uid: string): AccountData {
  return {
    uid,
    profiles: [],
    activeProfileId: null,
    fontStyle: 'naskh',
    digitStyle: 'western',
    updatedAt: new Date().toISOString(),
  };
}

export const localStorageAdapter: StorageAdapter = {
  load(uid: string): AccountData {
    try {
      const raw = localStorage.getItem(`${ACCOUNT_PREFIX}${uid}`);
      if (!raw) return createEmptyAccountData(uid);
      const parsed = JSON.parse(raw) as Partial<AccountData>;
      return {
        uid,
        profiles: Array.isArray(parsed.profiles) ? parsed.profiles : [],
        activeProfileId: typeof parsed.activeProfileId === 'string' ? parsed.activeProfileId : null,
        fontStyle: parsed.fontStyle === 'nastaliq' ? 'nastaliq' : 'naskh',
        digitStyle: parsed.digitStyle === 'urdu' ? 'urdu' : 'western',
        updatedAt: parsed.updatedAt || new Date().toISOString(),
      };
    } catch {
      return createEmptyAccountData(uid);
    }
  },

  save(data: AccountData): void {
    try {
      const payload: AccountData = {
        ...data,
        updatedAt: new Date().toISOString(),
      };
      localStorage.setItem(`${ACCOUNT_PREFIX}${data.uid}`, JSON.stringify(payload));
    } catch {
      // non-fatal
    }
  },

  remove(uid: string): void {
    try {
      localStorage.removeItem(`${ACCOUNT_PREFIX}${uid}`);
    } catch {
      // ignore
    }
  },

  exportJson(uid: string): string {
    const data = this.load(uid);
    return JSON.stringify(
      {
        exportedAt: new Date().toISOString(),
        schemaVersion: 'phase2-v1',
        account: data,
      },
      null,
      2,
    );
  },
};
