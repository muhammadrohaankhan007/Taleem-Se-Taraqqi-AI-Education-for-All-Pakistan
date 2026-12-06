import type { Language } from '../types';

export const LANGUAGE_KEY = 'tst_preferred_lang';
const LEGACY_LANGUAGE_KEY = 'tst_app_language_v1';
export const DEFAULT_LANGUAGE: Language = 'ur';

export function getStoredLanguage(): Language {
  try {
    const saved =
      localStorage.getItem(LANGUAGE_KEY) ?? localStorage.getItem(LEGACY_LANGUAGE_KEY);
    if (saved === 'ur' || saved === 'sd' || saved === 'en') {
      return saved;
    }
  } catch {
    // localStorage may be unavailable
  }
  return DEFAULT_LANGUAGE;
}

export function saveStoredLanguage(lang: Language): void {
  try {
    localStorage.setItem(LANGUAGE_KEY, lang);
  } catch {
    // non-fatal
  }
}
