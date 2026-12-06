import React, { useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import { useAuth } from '../context/AuthContext';
import { tts } from '../services/tts';
import type { Language } from '../types';
import { HelpCircle, Settings, Volume2, VolumeX } from 'lucide-react';

interface Props {
  onOpenLimits: () => void;
}

const LANG_OPTIONS: {
  code: Language;
  key: 'langNativeUr' | 'langNativeSd' | 'langNativeEn';
  fontClass: string;
}[] = [
    { code: 'en', key: 'langNativeEn', fontClass: 'font-sans' },
    { code: 'ur', key: 'langNativeUr', fontClass: 'font-urdu-naskh' },
    { code: 'sd', key: 'langNativeSd', fontClass: 'font-sindhi' },
  ];

export const AppHeader: React.FC<Props> = ({ onOpenLimits }) => {
  const { t } = useTranslation('common');
  const { lang, setLang, muted, setMuted } = useLanguage();
  const { user, activeProfile } = useAuth();
  const location = useLocation();

  const isLanding = location.pathname === '/';
  const isLessonFocus = location.pathname.startsWith('/lesson/');

  useEffect(() => {
    tts.setActiveProfileKey(activeProfile?.id);
  }, [activeProfile?.id]);

  return (
    <header className="md:sticky md:top-0 z-40 bg-surface border-b border-border">
      <div className="container-page py-3 flex flex-wrap items-center justify-between gap-3">
        {/* Wordmark */}
        <Link
          to={user && activeProfile?.onboardingComplete ? '/home' : '/'}
          className="inline-flex items-center gap-2.5 text-ink hover:text-brand-700 transition-colors duration-150 min-h-[44px]"
        >
          <span
            aria-hidden="true"
            className="w-8 h-8 rounded-control bg-brand-700 text-ink-inverse flex items-center justify-center font-arabic font-bold text-base"
          >
            ت
          </span>
          <span className="font-heading font-semibold text-lg tracking-tight text-ink">
            {t('appName')}
          </span>
        </Link>

        {/* Language Switcher (EN | اردو | سنڌي) */}
        <div
          role="group"
          aria-label={t('changeLanguage')}
          data-testid="language-switcher"
          className="inline-flex items-center bg-surface-subtle p-1 rounded-control border border-border"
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
                onClick={() => {
                  tts.cancel();
                  setLang(opt.code);
                }}
                className={`min-h-[44px] px-3 py-1 rounded-control type-small font-semibold transition-colors duration-150 cursor-pointer ${opt.fontClass} ${active
                  ? 'bg-brand-700 text-ink-inverse'
                  : 'text-ink-muted hover:bg-surface-raised hover:text-ink'
                  }`}
              >
                {t(opt.key)}
              </button>
            );
          })}
        </div>

        {/* Right Controls */}
        <div className="flex items-center gap-2">
          {!isLanding && !isLessonFocus && user && activeProfile?.onboardingComplete && (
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
                    className={`px-3 py-2 rounded-control type-small font-semibold transition-colors duration-150 min-h-[44px] flex items-center ${isActive
                      ? 'bg-brand-100 text-brand-800 border border-brand-200'
                      : 'text-ink-muted hover:bg-surface-subtle hover:text-ink'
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
              className="inline-flex items-center gap-2 px-3 py-2 rounded-control bg-surface-raised border border-border hover:border-border-strong text-ink type-small font-semibold min-h-[44px]"
            >
              <Settings strokeWidth={1.75} className="w-4 h-4 text-brand-700" />
              <span className="hidden sm:inline">{activeProfile?.name || user.displayName}</span>
              <span className="sr-only">{t('navSettings')}</span>
            </Link>
          ) : (
            <Link
              to="/auth"
              data-testid="nav-signin-link"
              className="inline-flex items-center justify-center px-3 py-2 rounded-control text-brand-700 hover:bg-surface-subtle type-small font-semibold min-h-[44px] transition-colors duration-150"
            >
              <span>{t('navSignIn')}</span>
            </Link>
          )}

          {!isLanding && (
            <button
              type="button"
              onClick={() => setMuted(!muted)}
              data-testid="global-mute-btn"
              aria-pressed={muted}
              aria-label={muted ? t('globalUnmute') : t('globalMute')}
              title={muted ? t('globalUnmute') : t('globalMute')}
              className={`p-2.5 rounded-control border min-h-[44px] min-w-[44px] flex items-center justify-center cursor-pointer transition-colors duration-150 ${
                muted
                  ? 'bg-warning-bg border-warning-border text-warning-ink'
                  : 'bg-surface-raised border-border hover:border-border-strong text-ink-muted hover:text-ink'
              }`}
            >
              {muted ? (
                <VolumeX strokeWidth={1.75} className="w-5 h-5" />
              ) : (
                <Volume2 strokeWidth={1.75} className="w-5 h-5" />
              )}
            </button>
          )}

          {!isLanding && (
            <button
              type="button"
              onClick={onOpenLimits}
              data-testid="open-limits-btn"
              aria-label={t('navLimits')}
              title={t('navLimits')}
              className="p-2.5 rounded-control bg-surface-raised border border-border hover:border-border-strong text-ink-muted hover:text-ink min-h-[44px] min-w-[44px] flex items-center justify-center cursor-pointer"
            >
              <HelpCircle strokeWidth={1.75} className="w-5 h-5" />
            </button>
          )}
        </div>
      </div>

      {/* Consolidated honesty bar on app screens (Landing shows dedicated Notice section) */}
      {!isLanding && (
        <div
          data-testid="ai-draft-banner"
          className="bg-surface-subtle border-t border-border py-2"
        >
          <div className="container-page flex flex-wrap items-center justify-between gap-x-4 gap-y-1 type-caption text-ink-muted leading-relaxed">
            <span className="min-w-0 break-words">{t('statusBarDraft')}</span>
            <button
              type="button"
              onClick={onOpenLimits}
              className="text-brand-600 font-semibold underline hover:text-brand-800 cursor-pointer shrink-0"
            >
              {t('statusBarDetails')}
            </button>
          </div>
        </div>
      )}
    </header>
  );
};
