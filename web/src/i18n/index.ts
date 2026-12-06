import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import en from './locales/en.json';
import ur from './locales/ur.json';
import sd from './locales/sd.json';
import type { Language } from '../types';
import { getStoredLanguage } from '../services/storage';

export const NAMESPACES = [
  'common',
  'landing',
  'auth',
  'onboarding',
  'home',
  'lessons',
  'district',
  'business',
  'health',
  'dashboard',
  'errors',
] as const;

export type Namespace = (typeof NAMESPACES)[number];

export const resources = {
  en: {
    common: en.common,
    landing: en.landing,
    auth: en.auth,
    onboarding: en.onboarding,
    home: en.home,
    lessons: en.lessons,
    district: en.district,
    business: en.business,
    health: en.health,
    dashboard: en.dashboard,
    errors: en.errors,
  },
  ur: {
    common: ur.common,
    landing: ur.landing,
    auth: ur.auth,
    onboarding: ur.onboarding,
    home: ur.home,
    lessons: ur.lessons,
    district: ur.district,
    business: ur.business,
    health: ur.health,
    dashboard: ur.dashboard,
    errors: ur.errors,
  },
  sd: {
    common: sd.common,
    landing: sd.landing,
    auth: sd.auth,
    onboarding: sd.onboarding,
    home: sd.home,
    lessons: sd.lessons,
    district: sd.district,
    business: sd.business,
    health: sd.health,
    dashboard: sd.dashboard,
    errors: sd.errors,
  },
} as const;

const initialLng: Language = getStoredLanguage();

if (!i18n.isInitialized) {
  void i18n.use(initReactI18next).init({
    resources,
    lng: initialLng,
    fallbackLng: false,
    defaultNS: 'common',
    ns: [...NAMESPACES],
    interpolation: {
      escapeValue: false,
    },
    parseMissingKeyHandler: (key) => `[Not yet translated: ${key}]`,
  });
}

export default i18n;
