import React, { useCallback, useState, useSyncExternalStore } from 'react';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import { tts, type ReadingMode, type SpeechHint } from '../services/tts';
import { Volume2, ChevronDown } from 'lucide-react';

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
  const { lang } = useLanguage();
  const [menuOpen, setMenuOpen] = useState(false);
  const [usedApprox, setUsedApprox] = useState(false);

  const getVersion = useCallback(() => tts.getSnapshotVersion(), []);
  useSyncExternalStore(tts.subscribe.bind(tts), getVersion, () => 0);

  const prefs = tts.getPreferences();

  const modeLabel = (mode: ReadingMode): string => {
    if (mode === 'hindi') return t('common:voiceModeHindiShort');
    if (mode === 'indian_en') return t('common:voiceModeIndianEnShort');
    return t('common:voiceModeNativeShort');
  };

  const handleSpeak = () => {
    const res = tts.speakWithResult(text, lang, { speechHint });
    setUsedApprox(res.usedApproximateFallback);
  };

  const handleSelectMode = (mode: ReadingMode) => {
    tts.setPreferences({ mode, voiceURI: undefined });
    setMenuOpen(false);
    setUsedApprox(mode === 'hindi' && (lang === 'ur' || lang === 'sd'));
  };

  return (
    <div className="relative inline-flex flex-col items-end gap-1">
      <div className="inline-flex items-stretch rounded-xl border border-teal-200 bg-teal-50 overflow-hidden">
        <button
          type="button"
          data-testid={testId}
          onClick={handleSpeak}
          className={`inline-flex items-center gap-2 hover:bg-teal-100 text-teal-950 font-bold min-h-[44px] transition-colors ${
            compact ? 'px-3 text-xs' : 'px-4 text-sm'
          }`}
        >
          <Volume2 className="w-4 h-4 shrink-0" />
          <span>{t('lessons:listenAudio')}</span>
          <span
            data-testid={`${testId}-mode`}
            className="px-2 py-0.5 rounded-md bg-white border border-teal-200 text-[11px] font-semibold text-teal-900"
          >
            {modeLabel(prefs.mode)}
          </span>
        </button>

        <button
          type="button"
          data-testid={`${testId}-menu-toggle`}
          aria-expanded={menuOpen}
          aria-label={t('common:voiceModeLabel')}
          onClick={() => setMenuOpen((o) => !o)}
          className="px-2.5 border-s border-teal-200 hover:bg-teal-100 text-teal-900 min-h-[44px] flex items-center justify-center"
        >
          <ChevronDown className="w-4 h-4" />
        </button>
      </div>

      {usedApprox && (
        <span
          data-testid={`${testId}-approx-badge`}
          className="text-[11px] font-medium text-amber-900 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded-md"
        >
          {t('common:voiceApproxBadge')}
        </span>
      )}

      {menuOpen && (
        <div
          role="menu"
          data-testid={`${testId}-menu`}
          className="absolute end-0 top-12 z-50 w-64 rounded-xl bg-white border border-stone-200 shadow-lg p-1.5 space-y-1"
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
                className={`w-full text-start px-3 py-2.5 rounded-lg text-xs font-semibold min-h-[44px] ${
                  active
                    ? 'bg-teal-900 text-white'
                    : 'text-stone-800 hover:bg-stone-100'
                }`}
              >
                {t(`common:${opt.labelKey}`)}
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
};
