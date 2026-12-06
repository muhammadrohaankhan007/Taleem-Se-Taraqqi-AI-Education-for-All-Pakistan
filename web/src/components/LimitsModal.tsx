import React from 'react';
import { useTranslation } from 'react-i18next';
import { X, CheckCircle2, Info } from 'lucide-react';

interface Props {
  isOpen: boolean;
  onClose: () => void;
}

export const LimitsModal: React.FC<Props> = ({ isOpen, onClose }) => {
  const { t } = useTranslation('common');

  if (!isOpen) return null;

  const realItems = [
    t('limitsRealRouting'),
    t('limitsRealI18n'),
    t('limitsRealGeo'),
    t('limitsRealSafety'),
  ];

  const simItems = [
    t('limitsSimAuth'),
    t('limitsSimDistrictData'),
    t('limitsSimTranslations'),
    t('limitsSimVoice'),
    t('limitsSimHealth'),
  ];

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="limits-modal-title"
      className="fixed inset-0 z-50 bg-stone-950/50 backdrop-blur-xs flex items-center justify-center p-4"
    >
      <div className="bg-white rounded-2xl max-w-2xl w-full max-h-[85vh] overflow-y-auto border border-stone-200 shadow-2xl p-6 space-y-5">
        <div className="flex items-start justify-between gap-4 border-b border-stone-200 pb-3">
          <h2 id="limits-modal-title" className="text-lg font-bold text-stone-900">
            {t('limitsTitle')}
          </h2>
          <button
            type="button"
            onClick={onClose}
            aria-label={t('close')}
            className="p-2 rounded-lg hover:bg-stone-100 text-stone-600 min-h-[44px] min-w-[44px] flex items-center justify-center"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <section className="space-y-2.5">
          <h3 className="text-sm font-bold text-teal-900 flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-teal-700" />
            <span>{t('limitsRealHeading')}</span>
          </h3>
          <ul className="space-y-2 text-xs sm:text-sm text-stone-700 list-disc ps-5">
            {realItems.map((text, idx) => (
              <li key={idx}>{text}</li>
            ))}
          </ul>
        </section>

        <section className="space-y-2.5 border-t border-stone-100 pt-4">
          <h3 className="text-sm font-bold text-amber-900 flex items-center gap-2">
            <Info className="w-4 h-4 text-amber-700" />
            <span>{t('limitsSimHeading')}</span>
          </h3>
          <ul className="space-y-2 text-xs sm:text-sm text-stone-700 list-disc ps-5">
            {simItems.map((text, idx) => (
              <li key={idx}>{text}</li>
            ))}
          </ul>
        </section>

        <div className="pt-2 flex justify-end">
          <button
            type="button"
            onClick={onClose}
            className="px-5 py-2.5 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-xs font-bold min-h-[44px]"
          >
            {t('close')}
          </button>
        </div>
      </div>
    </div>
  );
};
