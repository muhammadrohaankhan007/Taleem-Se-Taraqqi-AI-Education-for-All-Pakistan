import React, { useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import { useAuth } from '../context/AuthContext';
import { tts } from '../services/tts';
import type { Language } from '../types';
import { HelpCircle, Settings, LogIn } from 'lucide-react';

interface Props {
  onOpenLimits: () => void;
}

const LANG_OPTIONS: {
  code: Language;
  key: 'langNativeUr' | 'langNativeSd' | 'langNativeEn';
  fontClass: string;
}[] = [
  { code: 'ur', key: 'langNativeUr', fontClass: 'font-urdu-naskh' },
  { code: 'sd', key: 'langNativeSd', fontClass: 'font-sindhi' },
  { code: 'en', key: 'langNativeEn', fontClass: 'font-sans' },
];

export const AppHeader: React.FC<Props> = ({ onOpenLimits }) => {
  const { t } = useTranslation('common');
  const { lang, setLang } = useLanguage();
  const { user, activeProfile } = useAuth();
  const location = useLocation();

  const isLessonFocus = location.pathname.startsWith('/lesson/');

  useEffect(() => {
    tts.setActiveProfileKey(activeProfile?.id);
  }, [activeProfile?.id]);

  return (
    <header className="sticky top-0 z-40 bg-[#FAF8F4]/95 backdrop-blur-md border-b border-stone-200">
      <div className="max-w-5xl mx-auto px-4 py-2.5 flex flex-wrap items-center justify-between gap-3">
        {/* Masthead Brand */}
        <Link
          to={user && activeProfile?.onboardingComplete ? '/home' : '/'}
          className="flex items-center gap-2.5 text-stone-900 hover:text-teal-900 transition-colors min-h-[44px]"
        >
          <span
            aria-hidden="true"
            className="w-8 h-8 rounded-lg bg-teal-900 text-stone-50 flex items-center justify-center font-serif font-bold text-base"
          >
            ت
          </span>
          <span className="font-bold text-base tracking-tight">{t('appName')}</span>
        </Link>

        {/* Global Language Switcher */}
        <div
          role="group"
          aria-label={t('changeLanguage')}
          data-testid="language-switcher"
          className="inline-flex items-center bg-stone-100 p-1 rounded-xl border border-stone-200"
        >
          {LANG_OPTIONS.map((opt) => {
            const active = lang === opt.code;
            return (
              <button
                key={opt.code}
                type="button"
                lang={opt.code}
                data-testid={`lang-btn-${opt.code}`}
                aria-pressed={active}
                onClick={() => setLang(opt.code)}
                className={`min-h-[44px] px-3 py-1 rounded-lg text-sm font-bold transition-colors ${opt.fontClass} ${
                  active
                    ? 'bg-teal-900 text-white'
                    : 'text-stone-700 hover:bg-white hover:text-stone-950'
                }`}
              >
                {t(opt.key)}
              </button>
            );
          })}
        </div>

        {/* Right Controls (hidden nav links in Lesson Focus Mode) */}
        <div className="flex items-center gap-2">
          {!isLessonFocus && user && activeProfile?.onboardingComplete && (
            <nav aria-label={t('navHome')} className="hidden md:flex items-center gap-1">
              {[
                { to: '/home', label: t('navHome') },
                { to: '/district', label: t('navDistrict') },
                { to: '/business', label: t('navBusiness') },
                { to: '/health', label: t('navHealth') },
              ].map((item) => {
                const isActive = location.pathname === item.to;
                return (
                  <Link
                    key={item.to}
                    to={item.to}
                    className={`px-3 py-2 rounded-lg text-sm font-semibold transition-colors min-h-[44px] flex items-center ${
                      isActive
                        ? 'bg-teal-50 text-teal-950 border border-teal-200'
                        : 'text-stone-700 hover:bg-stone-100'
                    }`}
                  >
                    {item.label}
                  </Link>
                );
              })}
            </nav>
          )}

          {user ? (
            <Link
              to="/settings"
              data-testid="nav-settings-link"
              title={t('navSettings')}
              className="inline-flex items-center gap-2 px-3 py-2 rounded-xl bg-white border border-stone-200 hover:border-teal-700 text-stone-800 text-sm font-semibold min-h-[44px]"
            >
              <Settings className="w-4 h-4 text-teal-800" />
              <span className="hidden sm:inline">{activeProfile?.name || user.displayName}</span>
              <span className="sr-only">{t('navSettings')}</span>
            </Link>
          ) : (
            <Link
              to="/auth"
              data-testid="nav-signin-link"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-sm font-semibold min-h-[44px]"
            >
              <LogIn className="w-4 h-4" />
              <span>{t('navSignIn')}</span>
            </Link>
          )}

          <button
            type="button"
            onClick={onOpenLimits}
            data-testid="open-limits-btn"
            aria-label={t('navLimits')}
            title={t('navLimits')}
            className="p-2.5 rounded-xl bg-white border border-stone-200 hover:border-stone-400 text-stone-700 min-h-[44px] min-w-[44px] flex items-center justify-center"
          >
            <HelpCircle className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Single consolidated honesty & draft status line across the app */}
      <div
        data-testid="ai-draft-banner"
        className="bg-stone-100 border-t border-stone-200 px-4 py-1.5 text-xs text-stone-700"
      >
        <div className="max-w-5xl mx-auto flex flex-wrap items-center justify-between gap-2">
          <span>{t('statusBarDraft')}</span>
          <button
            type="button"
            onClick={onOpenLimits}
            className="text-teal-900 font-semibold underline hover:text-teal-950"
          >
            {t('statusBarDetails')}
          </button>
        </div>
      </div>
    </header>
  );
};
