import React, { useCallback, useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import { tts, type SpeechHint } from '../services/tts';
import type { Language } from '../types';
import { Volume2, VolumeX, ChevronDown, Check } from 'lucide-react';

interface ListenButtonProps {
  text: string;
  speechHint?: SpeechHint;
  testId?: string;
  compact?: boolean;
}

const AUDIO_LANGUAGES: {
  code: Language;
  labelKey: 'langNativeUr' | 'langNativeSd' | 'langNativeEn';
}[] = [
  { code: 'ur', labelKey: 'langNativeUr' },
  { code: 'sd', labelKey: 'langNativeSd' },
  { code: 'en', labelKey: 'langNativeEn' },
];

export const ListenButton: React.FC<ListenButtonProps> = ({
  text,
  speechHint,
  testId = 'lesson-listen-btn',
  compact = false,
}) => {
  const { t } = useTranslation(['lessons', 'common']);
  const { lang, setLang, muted } = useLanguage();
  const [menuOpen, setMenuOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement | null>(null);

  const getVersion = useCallback(() => tts.getSnapshotVersion(), []);
  useSyncExternalStore(tts.subscribe.bind(tts), getVersion, () => 0);

  useEffect(() => {
    if (!menuOpen) return;
    const handlePointerDown = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setMenuOpen(false);
      }
    };
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setMenuOpen(false);
      }
    };
    document.addEventListener('mousedown', handlePointerDown);
    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('mousedown', handlePointerDown);
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [menuOpen]);

  const activeLangLabel =
    lang === 'ur'
      ? t('common:langNativeUr')
      : lang === 'sd'
      ? t('common:langNativeSd')
      : t('common:langNativeEn');

  const voiceStatus = tts.getVoiceStatus(lang);
  const remoteActive = Boolean(tts.getRemoteEndpoint());

  const handleSpeak = () => {
    setMenuOpen(false);
    if (muted) {
      tts.cancel();
      return;
    }
    void tts.speakAsync(text, lang, { speechHint });
  };

  const handleSelectLanguage = (nextLang: Language) => {
    setMenuOpen(false);
    tts.cancel();
    setLang(nextLang);
  };

  return (
    <div ref={containerRef} className="relative inline-flex flex-col items-end gap-1 z-30">
      <div className="inline-flex items-stretch rounded-control border border-brand-200 bg-brand-100">
        <button
          type="button"
          data-testid={testId}
          onClick={handleSpeak}
          className={`inline-flex items-center gap-2 hover:bg-brand-200/60 text-brand-800 font-semibold min-h-[44px] rounded-s-control transition-colors duration-150 cursor-pointer ${
            compact ? 'px-3 type-caption' : 'px-4 type-small'
          }`}
        >
          {muted ? (
            <VolumeX strokeWidth={1.75} className="w-4 h-4 shrink-0 text-ink-muted" />
          ) : (
            <Volume2 strokeWidth={1.75} className="w-4 h-4 shrink-0" />
          )}
          <span>{t('lessons:listenAudio')}</span>
          <span
            data-testid={`${testId}-lang`}
            className="px-2 py-0.5 rounded bg-surface-raised border border-brand-200 type-caption font-semibold text-brand-800"
          >
            {activeLangLabel}
          </span>
        </button>

        <button
          type="button"
          data-testid={`${testId}-menu-toggle`}
          aria-expanded={menuOpen}
          aria-haspopup="menu"
          aria-label={t('common:changeLanguage')}
          onClick={() => setMenuOpen((o) => !o)}
          className="px-2.5 border-s border-brand-200 hover:bg-brand-200/60 text-brand-800 min-h-[44px] rounded-e-control flex items-center justify-center cursor-pointer"
        >
          <ChevronDown
            strokeWidth={1.75}
            className={`w-4 h-4 transition-transform duration-150 ${menuOpen ? 'rotate-180' : ''}`}
          />
        </button>
      </div>

      {!muted && (remoteActive || voiceStatus === 'none') && (
        <span
          data-testid={`${testId}-status`}
          className={`type-caption font-medium px-2 py-0.5 rounded-control border ${
            remoteActive
              ? 'bg-brand-100 border-brand-200 text-brand-800'
              : 'bg-warning-bg border-warning-border text-warning-ink'
          }`}
        >
          {remoteActive ? t('common:voiceGuideRemoteProvider') : t('common:voiceNoticeLabel')}
        </span>
      )}

      {menuOpen && (
        <div
          role="menu"
          data-testid={`${testId}-menu`}
          className="absolute end-0 top-full mt-1.5 z-50 w-48 rounded-card bg-surface-raised border border-border-strong shadow-overlay p-1.5 space-y-1"
        >
          {AUDIO_LANGUAGES.map((opt) => {
            const active = lang === opt.code;
            return (
              <button
                key={opt.code}
                type="button"
                role="menuitemradio"
                aria-checked={active}
                data-testid={`${testId}-lang-${opt.code}`}
                onClick={() => handleSelectLanguage(opt.code)}
                className={`w-full text-start px-3 py-2.5 rounded-control type-small font-semibold min-h-[44px] flex items-center justify-between gap-2 cursor-pointer transition-colors duration-150 ${
                  active
                    ? 'bg-brand-700 text-ink-inverse'
                    : 'text-ink hover:bg-surface-subtle'
                }`}
              >
                <span>{t(`common:${opt.labelKey}`)}</span>
                {active && <Check strokeWidth={2.25} className="w-4 h-4 shrink-0" />}
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
};
