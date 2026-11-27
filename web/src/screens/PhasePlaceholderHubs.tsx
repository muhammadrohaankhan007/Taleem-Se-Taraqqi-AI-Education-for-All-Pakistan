import React from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import geoData from '../data/geo/districts.json';
import { ArrowLeft, MapPin, Briefcase, ShieldPlus, BookOpen } from 'lucide-react';

export const DistrictHubScreen: React.FC = () => {
  const { t } = useTranslation(['district', 'landing', 'common']);
  const { activeProfile } = useAuth();
  const { lang, formatNumber } = useLanguage();

  const district = geoData.districts.find((d) => d.id === activeProfile?.districtId);
  const sourceMeta = district
    ? geoData.sources[district.census2023.source_id as keyof typeof geoData.sources]
    : null;

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <Link
        to="/home"
        className="inline-flex items-center gap-1.5 text-xs font-bold text-stone-600 hover:text-teal-900 min-h-[44px]"
      >
        <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
        <span>{t('common:navHome')}</span>
      </Link>

      <div className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
        <h1 className="text-2xl font-bold text-stone-950 flex items-center gap-2">
          <MapPin className="w-5 h-5 text-teal-800" />
          <span>
            {t('district:title')}
            {district ? ` — ${district.name[lang]}` : ''}
          </span>
        </h1>

        {district ? (
          <>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="p-4 rounded-xl bg-stone-50 border border-stone-200">
                <span className="text-xs font-semibold text-stone-500 block">
                  {t('landing:previewFact1')}
                </span>
                <span className="text-2xl font-bold text-stone-950 mt-1 block">
                  {formatNumber(district.census2023.population)}
                </span>
              </div>
              <div className="p-4 rounded-xl bg-stone-50 border border-stone-200">
                <span className="text-xs font-semibold text-stone-500 block">
                  {t('landing:previewFact2')}
                </span>
                <span className="text-2xl font-bold text-stone-950 mt-1 block">
                  {formatNumber(district.census2023.areaSqKm)}
                </span>
              </div>
              <div className="p-4 rounded-xl bg-stone-50 border border-stone-200">
                <span className="text-xs font-semibold text-stone-500 block">
                  {t('landing:previewFact3')}
                </span>
                <span className="text-2xl font-bold text-stone-950 mt-1 block">
                  {formatNumber(district.census2023.urbanPct)}%
                </span>
              </div>
            </div>
            <p className="text-xs text-stone-600">
              <strong>{t('landing:previewSourceLabel')}:</strong> {sourceMeta?.title} ({district.census2023.source_ref}) · {district.census2023.year} · {district.census2023.retrieved_on}
            </p>
          </>
        ) : (
          <p className="text-sm text-amber-900 bg-amber-50 border border-amber-200 rounded-xl p-4">
            {t('district:tierBanner')}
          </p>
        )}

        <p className="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-xl p-4">
          <strong>{t('common:dataPending')}:</strong> {t('district:phaseBNotice')}
        </p>
      </div>
    </div>
  );
};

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
