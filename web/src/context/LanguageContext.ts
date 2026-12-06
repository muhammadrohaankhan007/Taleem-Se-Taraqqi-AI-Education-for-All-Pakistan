import { createContext, useContext } from 'react';
import type { Language } from '../types';
import type { TranslationKey } from '../data/translations';
import type { FontStyle, DigitStyle } from '../services/accountStorage';

export interface LanguageContextType {
  lang: Language;
  setLang: (lang: Language) => void;
  dir: 'ltr' | 'rtl';
  fontFamily: string;
  fontStyle: FontStyle;
  setFontStyle: (style: FontStyle) => void;
  digitStyle: DigitStyle;
  setDigitStyle: (style: DigitStyle) => void;
  formatNumber: (value: number | string) => string;
  muted: boolean;
  setMuted: (muted: boolean) => void;
  isUrdu: boolean;
  isSindhi: boolean;
  isEnglish: boolean;
  /** Legacy translation helper kept for untouched Phase C-E screens */
  t: (key: TranslationKey, forLang?: Language) => string;
}

export const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export function useLanguage(): LanguageContextType {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used inside <LanguageProvider>');
  }
  return context;
}
