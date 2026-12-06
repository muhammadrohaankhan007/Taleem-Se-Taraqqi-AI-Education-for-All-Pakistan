import React, { useCallback, useSyncExternalStore } from 'react';
import { VolumeX } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { tts } from '../services/tts';

/**
 * Shown ONLY when no usable voice exists at all for the active language.
 * Uses generous padding and flex-wrap so Gulzar/Naskh RTL text never clips at edges.
 */
export const SpeechNoticeBadge: React.FC = () => {
  const { lang, t } = useLanguage();

  const getSnapshot = useCallback(
    () => `${tts.getSnapshotVersion()}:${tts.getVoiceStatus(lang)}`,
    [lang],
  );
  const snap = useSyncExternalStore(tts.subscribe.bind(tts), getSnapshot, () => '0:native');
  const status = snap.split(':')[1];

  if (status !== 'none') return null;

  return (
    <div className="container-page pt-3">
      <div
        role="status"
        className="bg-warning-bg border border-warning-border text-warning-ink px-4 py-2.5 rounded-card type-caption font-medium flex flex-wrap items-center justify-between gap-2 leading-relaxed"
      >
        <div className="flex items-start gap-2 min-w-0 flex-1">
          <VolumeX strokeWidth={1.75} className="w-4 h-4 text-warning-ink shrink-0 mt-1" />
          <span className="break-words min-w-0">{t('voiceUnavailable')}</span>
        </div>
        <span className="bg-surface-raised border border-warning-border text-warning-ink px-2.5 py-0.5 rounded-control type-caption font-semibold shrink-0">
          {t('voiceNoticeLabel')}
        </span>
      </div>
    </div>
  );
};

export default SpeechNoticeBadge;
