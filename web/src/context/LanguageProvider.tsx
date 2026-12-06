import React, { useCallback, useEffect, useMemo, useState, useSyncExternalStore } from 'react';
import type { Language } from '../types';
import { getStoredLanguage, saveStoredLanguage, LANGUAGE_KEY } from '../services/storage';
import { getTranslation, type TranslationKey } from '../data/translations';
import type { FontStyle, DigitStyle } from '../services/accountStorage';
import { tts } from '../services/tts';
import i18n from '../i18n';
import { LanguageContext, type LanguageContextType } from './LanguageContext';

const FONT_STYLE_KEY = 'tst_font_style_v2';
const DIGIT_STYLE_KEY = 'tst_digit_style_v2';
const ALL_FONT_CLASSES = ['font-sans', 'font-urdu', 'font-urdu-naskh', 'font-sindhi', 'font-gulzar'];
const URDU_DIGITS = ['۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹'];

const isLanguage = (v: unknown): v is Language => v === 'en' || v === 'ur' || v === 'sd';

function getStoredFontStyle(): FontStyle {
  try {
    const raw = localStorage.getItem(FONT_STYLE_KEY);
    if (raw === 'nastaliq' || raw === 'gulzar') return raw;
    return 'naskh';
  } catch {
    return 'naskh';
  }
}

function getStoredDigitStyle(): DigitStyle {
  try {
    return localStorage.getItem(DIGIT_STYLE_KEY) === 'urdu' ? 'urdu' : 'western';
  } catch {
    return 'western';
  }
}

export const LanguageProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [lang, setLangState] = useState<Language>(() => getStoredLanguage());
  const [fontStyle, setFontStyleState] = useState<FontStyle>(() => getStoredFontStyle());
  const [digitStyle, setDigitStyleState] = useState<DigitStyle>(() => getStoredDigitStyle());
  const getMuteSnapshot = useCallback(() => tts.isMuted(), []);
  const muted = useSyncExternalStore(tts.subscribe.bind(tts), getMuteSnapshot, () => false);
  const setMuted = useCallback((next: boolean) => {
    tts.setMuted(next);
  }, []);

  const setLang = useCallback((next: Language) => {
    if (!isLanguage(next)) return;
    tts.stop();
    saveStoredLanguage(next);
    void i18n.changeLanguage(next);
    setLangState(next);
  }, []);

  const setFontStyle = useCallback((next: FontStyle) => {
    try {
      localStorage.setItem(FONT_STYLE_KEY, next);
    } catch {
      // ignore
    }
    setFontStyleState(next);
  }, []);

  const setDigitStyle = useCallback((next: DigitStyle) => {
    try {
      localStorage.setItem(DIGIT_STYLE_KEY, next);
    } catch {
      // ignore
    }
    setDigitStyleState(next);
  }, []);

  const dir: 'ltr' | 'rtl' = lang === 'en' ? 'ltr' : 'rtl';
  const fontFamily =
    lang === 'en'
      ? 'font-sans'
      : fontStyle === 'gulzar'
      ? 'font-gulzar'
      : lang === 'sd'
      ? 'font-sindhi'
      : fontStyle === 'nastaliq'
      ? 'font-urdu'
      : 'font-urdu-naskh';

  useEffect(() => {
    if (i18n.language !== lang) {
      void i18n.changeLanguage(lang);
    }
    const root = document.documentElement;
    root.lang = lang;
    root.dir = dir;
    root.dataset.lang = lang;
    document.body.classList.remove(...ALL_FONT_CLASSES);
    document.body.classList.add(fontFamily);
  }, [lang, dir, fontFamily]);

  useEffect(() => {
    const onStorage = (e: StorageEvent) => {
      if (e.key === LANGUAGE_KEY && isLanguage(e.newValue)) {
        void i18n.changeLanguage(e.newValue);
        setLangState(e.newValue);
      }
    };
    window.addEventListener('storage', onStorage);
    return () => window.removeEventListener('storage', onStorage);
  }, []);

  const formatNumber = useCallback(
    (value: number | string) => {
      const str =
        typeof value === 'number' ? value.toLocaleString('en-US') : String(value);
      if (digitStyle === 'urdu' && lang !== 'en') {
        return str.replace(/\d/g, (d) => URDU_DIGITS[Number(d)] ?? d);
      }
      return str;
    },
    [digitStyle, lang],
  );

  const t = useCallback(
    (key: TranslationKey, forLang?: Language) => getTranslation(key, forLang ?? lang),
    [lang],
  );

  const value = useMemo<LanguageContextType>(
    () => ({
      lang,
      setLang,
      dir,
      fontFamily,
      fontStyle,
      setFontStyle,
      digitStyle,
      setDigitStyle,
      formatNumber,
      muted,
      setMuted,
      isUrdu: lang === 'ur',
      isSindhi: lang === 'sd',
      isEnglish: lang === 'en',
      t,
    }),
    [lang, setLang, dir, fontFamily, fontStyle, setFontStyle, digitStyle, setDigitStyle, formatNumber, muted, setMuted, t],
  );

  return (
    <LanguageContext.Provider value={value}>
      <div className={`min-h-screen bg-[#FAF8F4] text-slate-900 ${fontFamily}`} dir={dir} lang={lang}>
        {children}
      </div>
    </LanguageContext.Provider>
  );
};

export default LanguageProvider;
