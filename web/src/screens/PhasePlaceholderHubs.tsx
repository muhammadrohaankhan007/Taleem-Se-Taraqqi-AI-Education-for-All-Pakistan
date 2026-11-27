import React from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { ArrowLeft, Briefcase, ShieldPlus, BookOpen } from 'lucide-react';

export const LessonsHubScreen: React.FC = () => {
  const { t } = useTranslation(['lessons', 'common']);
  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <Link
        to="/home"
        className="inline-flex items-center gap-1.5 text-xs font-bold text-stone-600 hover:text-teal-900 min-h-[44px]"
      >
        <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
        <span>{t('common:navHome')}</span>
      </Link>
      <div className="bg-white border border-stone-200 rounded-2xl p-6 space-y-3">
        <h1 className="text-2xl font-bold text-stone-950 flex items-center gap-2">
          <BookOpen className="w-5 h-5 text-teal-800" />
          <span>{t('lessons:title')}</span>
        </h1>
        <p className="text-sm text-stone-600">{t('lessons:subtitle')}</p>
        <p className="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-xl p-4">
          {t('lessons:phaseCNotice')}
        </p>
      </div>
    </div>
  );
};

export const BusinessHubScreen: React.FC = () => {
  const { t } = useTranslation(['business', 'common']);
  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <Link
        to="/home"
        className="inline-flex items-center gap-1.5 text-xs font-bold text-stone-600 hover:text-teal-900 min-h-[44px]"
      >
        <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
        <span>{t('common:navHome')}</span>
      </Link>
      <div className="bg-white border border-stone-200 rounded-2xl p-6 space-y-3">
        <h1 className="text-2xl font-bold text-stone-950 flex items-center gap-2">
          <Briefcase className="w-5 h-5 text-teal-800" />
          <span>{t('business:title')}</span>
        </h1>
        <p className="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-xl p-4">
          {t('business:phaseDNotice')}
        </p>
      </div>
    </div>
  );
};

export const HealthHubScreen: React.FC = () => {
  const { t } = useTranslation(['health', 'common']);
  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <Link
        to="/home"
        className="inline-flex items-center gap-1.5 text-xs font-bold text-stone-600 hover:text-teal-900 min-h-[44px]"
      >
        <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
        <span>{t('common:navHome')}</span>
      </Link>
      <div className="bg-white border border-stone-200 rounded-2xl p-6 space-y-3">
        <h1 className="text-2xl font-bold text-stone-950 flex items-center gap-2">
          <ShieldPlus className="w-5 h-5 text-rose-700" />
          <span>{t('health:title')}</span>
        </h1>
        <p className="text-xs text-rose-900 bg-rose-50 border border-rose-200 rounded-xl p-4 font-semibold">
          {t('health:disclaimer')}
        </p>
      </div>
    </div>
  );
};
