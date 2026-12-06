import React, { useCallback, useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import { tts, type ReadingMode, type SpeechHint } from '../services/tts';
import { Volume2, VolumeX, ChevronDown, Check } from 'lucide-react';

interface ListenButtonProps {
  text: string;
  speechHint?: SpeechHint;
  testId?: string;
  compact?: boolean;
}

export const ListenButton: React.FC<ListenButtonProps> = ({
  text,
  speechHint,
  testId = 'lesson-listen-btn',
  compact = false,
}) => {
  const { t } = useTranslation(['lessons', 'common']);
  const { lang, muted } = useLanguage();
  const [menuOpen, setMenuOpen] = useState(false);
  const [usedApprox, setUsedApprox] = useState(false);
  const containerRef = useRef<HTMLDivElement | null>(null);

  const getVersion = useCallback(() => tts.getSnapshotVersion(), []);
  useSyncExternalStore(tts.subscribe.bind(tts), getVersion, () => 0);

  const prefs = tts.getPreferences();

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

  const modeLabel = (mode: ReadingMode): string => {
    if (mode === 'hindi') return t('common:voiceModeHindiShort');
    if (mode === 'indian_en') return t('common:voiceModeIndianEnShort');
    return t('common:voiceModeNativeShort');
  };

  const handleSpeak = () => {
    setMenuOpen(false);
    if (muted) {
      tts.cancel();
      return;
    }
    const res = tts.speakWithResult(text, lang, { speechHint });
    setUsedApprox(res.usedApproximateFallback);
  };

  const handleSelectMode = (mode: ReadingMode) => {
    tts.setPreferences({ mode, voiceURI: undefined });
    setMenuOpen(false);
    setUsedApprox(mode === 'hindi' && (lang === 'ur' || lang === 'sd'));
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
            data-testid={`${testId}-mode`}
            className="px-2 py-0.5 rounded bg-surface-raised border border-brand-200 type-caption font-semibold text-brand-800"
          >
            {modeLabel(prefs.mode)}
          </span>
        </button>

        <button
          type="button"
          data-testid={`${testId}-menu-toggle`}
          aria-expanded={menuOpen}
          aria-haspopup="menu"
          aria-label={t('common:voiceModeLabel')}
          onClick={() => setMenuOpen((o) => !o)}
          className="px-2.5 border-s border-brand-200 hover:bg-brand-200/60 text-brand-800 min-h-[44px] rounded-e-control flex items-center justify-center cursor-pointer"
        >
          <ChevronDown
            strokeWidth={1.75}
            className={`w-4 h-4 transition-transform duration-150 ${menuOpen ? 'rotate-180' : ''}`}
          />
        </button>
      </div>

      {usedApprox && !muted && (
        <span
          data-testid={`${testId}-approx-badge`}
          className="type-caption font-medium text-warning-ink bg-warning-bg border border-warning-border px-2 py-0.5 rounded"
        >
          {t('common:voiceApproxBadge')}
        </span>
      )}

      {menuOpen && (
        <div
          role="menu"
          data-testid={`${testId}-menu`}
          className="absolute end-0 top-full mt-1.5 z-50 w-72 max-w-[calc(100vw-2rem)] rounded-card bg-surface-raised border border-border-strong shadow-overlay p-1.5 space-y-1"
        >
          {(
            [
              { id: 'native', labelKey: 'voiceModeNative' },
              { id: 'hindi', labelKey: 'voiceModeHindi' },
              { id: 'indian_en', labelKey: 'voiceModeIndianEn' },
            ] as const
          ).map((opt) => {
            const active = prefs.mode === opt.id;
            return (
              <button
                key={opt.id}
                type="button"
                role="menuitemradio"
                aria-checked={active}
                data-testid={`${testId}-mode-${opt.id}`}
                onClick={() => handleSelectMode(opt.id)}
                className={`w-full text-start px-3 py-2.5 rounded-control type-caption font-semibold min-h-[44px] flex items-center justify-between gap-2 cursor-pointer transition-colors duration-150 ${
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
