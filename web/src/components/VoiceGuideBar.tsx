import React, { useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import { composeGuidanceText, type GuidanceKey } from '../data/voiceGuidance';
import { useVoiceGuide } from '../hooks/useVoiceGuide';
import { Chip } from './ui';
import { Volume2, VolumeX, Square } from 'lucide-react';

interface VoiceGuideBarProps {
  guidanceKey: GuidanceKey;
  extraContext?: string;
  compact?: boolean;
  testId?: string;
}

/**
 * Calm explanatory voice guide bar showing what/how/when guidance in en/ur/sd,
 * with play/stop, mute toggle, auto-explain toggle, and honest voice-status badge.
 */
export const VoiceGuideBar: React.FC<VoiceGuideBarProps> = ({
  guidanceKey,
  extraContext,
  compact = false,
  testId = 'voice-guide-bar',
}) => {
  const { t } = useTranslation('common');
  const { lang } = useLanguage();
  const {
    speakGuidance,
    stop,
    isSpeaking,
    status,
    provider,
    usedApproximateFallback,
    muted,
    setMuted,
    autoGuide,
    setAutoGuide,
  } = useVoiceGuide();

  const currentCaption = composeGuidanceText(guidanceKey, lang, extraContext);

  useEffect(() => {
    if (autoGuide && !muted) {
      void speakGuidance(guidanceKey, extraContext);
    }
  }, [autoGuide, muted, guidanceKey, extraContext, speakGuidance]);

  return (
    <div
      data-testid={testId}
      className="rounded-card border border-border bg-surface-subtle p-3.5 sm:p-4 space-y-2.5"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            data-testid={`${testId}-play`}
            onClick={() => {
              if (isSpeaking) {
                stop();
              } else {
                void speakGuidance(guidanceKey, extraContext);
              }
            }}
            className="inline-flex items-center gap-2 min-h-[44px] px-3.5 py-2 rounded-control bg-brand-100 hover:bg-brand-200/70 border border-brand-200 text-brand-800 type-caption font-semibold transition-colors duration-150 cursor-pointer"
          >
            {isSpeaking ? (
              <>
                <Square strokeWidth={1.75} className="w-4 h-4 shrink-0" />
                <span>{t('voiceGuideStop')}</span>
              </>
            ) : (
              <>
                <Volume2 strokeWidth={1.75} className="w-4 h-4 shrink-0" />
                <span>{t('voiceGuidePlay')}</span>
              </>
            )}
          </button>

          <button
            type="button"
            data-testid={`${testId}-mute`}
            aria-pressed={muted}
            onClick={() => setMuted(!muted)}
            className="inline-flex items-center gap-1.5 min-h-[44px] px-3 py-2 rounded-control bg-surface-raised hover:bg-surface border border-border text-ink type-caption font-semibold cursor-pointer"
          >
            {muted ? (
              <>
                <VolumeX strokeWidth={1.75} className="w-4 h-4 text-ink-muted shrink-0" />
                <span>{t('voiceGuideUnmute')}</span>
              </>
            ) : (
              <>
                <Volume2 strokeWidth={1.75} className="w-4 h-4 text-brand-600 shrink-0" />
                <span>{t('voiceGuideMute')}</span>
              </>
            )}
          </button>

          {!compact && (
            <label className="inline-flex items-center gap-2 min-h-[44px] px-2.5 type-caption font-semibold text-ink cursor-pointer">
              <input
                type="checkbox"
                data-testid={`${testId}-auto`}
                checked={autoGuide}
                onChange={(e) => setAutoGuide(e.target.checked)}
                className="w-4 h-4 accent-brand-700"
              />
              <span>{t('voiceGuideAuto')}</span>
            </label>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          {provider === 'remote' && <Chip tone="brand">{t('voiceGuideRemoteProvider')}</Chip>}
          {usedApproximateFallback && <Chip tone="warning">{t('voiceApproxBadge')}</Chip>}
          {status === 'none' && <Chip tone="neutral">{t('voiceGuideTextMode')}</Chip>}
        </div>
      </div>

      <p
        data-testid={`${testId}-caption`}
        className="type-caption text-ink-muted leading-relaxed"
      >
        {currentCaption}
      </p>
    </div>
  );
};
