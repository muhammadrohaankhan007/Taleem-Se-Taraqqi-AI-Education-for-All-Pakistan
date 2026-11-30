import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import siteData from '../content/site.json';
import geoData from '../data/geo/districts.json';
import { ArrowRight } from 'lucide-react';

interface Props {
  onOpenLimits: () => void;
}

export const LandingScreen: React.FC<Props> = ({ onOpenLimits }) => {
  const { t } = useTranslation(['landing', 'common']);
  const { lang, formatNumber } = useLanguage();

  const tierAPreviews = geoData.tierAPreviews;
  const [selectedDistrictId, setSelectedDistrictId] = useState<string>(tierAPreviews[0].id);
  const selectedDistrict =
    tierAPreviews.find((d) => d.id === selectedDistrictId) ?? tierAPreviews[0];

  const sourceMeta =
    geoData.sources[selectedDistrict.census2023.source_id as keyof typeof geoData.sources];

  return (
    <div className="bg-[#FAF8F4] text-stone-900">
      {/* 1. Concise, Concrete Hero — ONE primary action */}
      <section className="max-w-3xl mx-auto px-4 pt-10 pb-12 border-b border-stone-200 space-y-6">
        <p className="text-xs font-bold uppercase tracking-wider text-teal-900">
          {t('landing:mastheadEdition')}
        </p>
        <h1
          data-testid="landing-heading"
          className="text-2xl sm:text-4xl font-bold tracking-tight text-stone-950 leading-snug"
        >
          {t('landing:heroTitle')}
        </h1>
        <p className="text-base sm:text-lg text-stone-700 leading-relaxed">
          {t('landing:heroSubtitle')}
        </p>
        <div className="pt-2">
          <Link
            to="/auth"
            data-testid="cta-start-journey"
            className="inline-flex items-center gap-2.5 px-6 py-3.5 rounded-xl bg-teal-900 hover:bg-teal-950 text-white font-bold text-base min-h-[48px] transition-colors"
          >
            <span>{t('landing:ctaStart')}</span>
            <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
          </Link>
        </div>
      </section>

      {/* 2. Cited District Data Preview (Real PBS Census 2023 facts) */}
      <section className="max-w-3xl mx-auto px-4 py-10 border-b border-stone-200 space-y-5">
        <div className="space-y-1">
          <h2 className="text-xl font-bold text-stone-950">{t('landing:previewHeading')}</h2>
          <p className="text-sm text-stone-700">{t('landing:previewSubtitle')}</p>
        </div>

        <div
          className="flex flex-wrap gap-2"
          role="tablist"
          aria-label={t('landing:previewHeading')}
        >
          {tierAPreviews.map((d) => {
            const active = d.id === selectedDistrict.id;
            return (
              <button
                key={d.id}
                type="button"
                role="tab"
                aria-selected={active}
                data-testid={`preview-district-${d.id}`}
                onClick={() => setSelectedDistrictId(d.id)}
                className={`px-4 py-2 rounded-xl text-sm font-semibold border min-h-[44px] transition-colors ${
                  active
                    ? 'bg-teal-900 text-white border-teal-900'
                    : 'bg-white text-stone-800 border-stone-300 hover:border-teal-700'
                }`}
              >
                {d.name[lang]}
              </button>
            );
          })}
        </div>

        <div className="bg-white border border-stone-200 rounded-xl p-5 space-y-4">
          <dl className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <dt className="text-xs font-semibold text-stone-600">{t('landing:previewFact1')}</dt>
              <dd
                data-testid="preview-fact-population"
                className="text-2xl font-bold text-stone-950 tabular-nums mt-0.5"
              >
                {formatNumber(selectedDistrict.census2023.population)}
              </dd>
            </div>
            <div>
              <dt className="text-xs font-semibold text-stone-600">{t('landing:previewFact2')}</dt>
              <dd className="text-2xl font-bold text-stone-950 tabular-nums mt-0.5">
                {formatNumber(selectedDistrict.census2023.areaSqKm)}
              </dd>
            </div>
            <div>
              <dt className="text-xs font-semibold text-stone-600">{t('landing:previewFact3')}</dt>
              <dd className="text-2xl font-bold text-stone-950 tabular-nums mt-0.5">
                {formatNumber(selectedDistrict.census2023.urbanPct)}%
              </dd>
            </div>
          </dl>

          <p className="text-xs text-stone-600 border-t border-stone-100 pt-3">
            <strong>{t('landing:previewSourceLabel')}:</strong> {sourceMeta?.title} (
            {selectedDistrict.census2023.source_ref}) · {selectedDistrict.census2023.year} ·{' '}
            {selectedDistrict.census2023.retrieved_on}
          </p>
        </div>
      </section>

      {/* 3. Concise Official Sources & Privacy Commitments */}
      <section className="max-w-3xl mx-auto px-4 py-10 border-b border-stone-200 space-y-4">
        <h2 className="text-lg font-bold text-stone-950">{t('landing:sourcesHeading')}</h2>
        <p className="text-sm text-stone-700 leading-relaxed">
          {siteData.officialDataSources.map((s) => s.name).join(' · ')}
        </p>
        <ul className="space-y-1.5 text-sm text-stone-700 list-disc ps-5">
          <li>{t('landing:safetyNoAds')}</li>
          <li>{t('landing:safetyNoGps')}</li>
          <li>{t('landing:safetyChildren')}</li>
          <li>{t('landing:safetyHealth')}</li>
        </ul>
      </section>

      {/* 4. Calm Footer */}
      <footer className="max-w-3xl mx-auto px-4 py-8 space-y-3 text-sm text-stone-600">
        <button
          type="button"
          onClick={onOpenLimits}
          className="text-teal-900 hover:underline font-semibold min-h-[44px]"
        >
          {t('landing:limitsLinkLabel')}
        </button>
        <p className="text-xs text-stone-600">
          {siteData.project.team} · {siteData.pilotPlan[lang]}
        </p>
      </footer>
    </div>
  );
};
