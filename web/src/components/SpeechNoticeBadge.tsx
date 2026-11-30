import React, { useCallback, useSyncExternalStore } from 'react';
import { VolumeX } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { tts } from '../services/tts';

/**
 * Shown ONLY when no usable voice exists at all for the active language & reading mode.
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
    <div className="max-w-5xl mx-auto w-full px-4 pt-2">
      <div
        role="status"
        className="bg-amber-50 border border-amber-200 text-amber-900 px-3 py-1.5 rounded-lg text-xs font-medium flex items-center justify-between gap-2"
      >
        <div className="flex items-center gap-1.5 min-w-0">
          <VolumeX className="w-4 h-4 text-amber-700 shrink-0" />
          <span>{t('voiceUnavailable')}</span>
        </div>
        <span className="bg-amber-200/80 text-amber-950 px-1.5 py-0.5 rounded text-[11px] font-bold shrink-0">
          {t('voiceNoticeLabel')}
        </span>
      </div>
    </div>
  );
};

export default SpeechNoticeBadge;
