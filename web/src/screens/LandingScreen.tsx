import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import siteData from '../content/site.json';
import geoData from '../data/geo/districts.json';
import { ArrowRight, ShieldCheck, BookOpen, MapPin, Database, ExternalLink } from 'lucide-react';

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
      {/* 1. Editorial Hero */}
      <section className="max-w-5xl mx-auto px-4 pt-12 pb-14 border-b border-stone-200">
        <p className="text-xs font-bold uppercase tracking-widest text-teal-800 mb-3">
          {t('landing:mastheadEdition')}
        </p>
        <p className="text-sm font-medium text-stone-600 mb-4">
          {t('landing:heroKicker')}
        </p>
        <h1
          data-testid="landing-heading"
          className="text-3xl sm:text-5xl font-bold tracking-tight text-stone-950 leading-tight max-w-4xl mb-6"
        >
          {t('landing:heroTitle')}
        </h1>
        <p className="text-base sm:text-lg text-stone-700 leading-relaxed max-w-3xl mb-8">
          {t('landing:heroSubtitle')}
        </p>
        <div className="flex flex-wrap items-center gap-4">
          <Link
            to="/auth"
            data-testid="cta-start-journey"
            className="inline-flex items-center gap-2.5 px-6 py-3.5 rounded-xl bg-teal-900 hover:bg-teal-950 text-white font-bold text-sm sm:text-base min-h-[48px] transition-colors"
          >
            <span>{t('landing:ctaStart')}</span>
            <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
          </Link>
          <a
            href="#how-it-works"
            className="inline-flex items-center gap-2 px-5 py-3.5 rounded-xl bg-white hover:bg-stone-100 text-stone-800 border border-stone-300 font-semibold text-sm min-h-[48px] transition-colors"
          >
            <BookOpen className="w-4 h-4 text-teal-800" />
            <span>{t('landing:ctaHowItWorks')}</span>
          </a>
        </div>
      </section>

      {/* 2. Credibility Strip (real facts + explicit {{PLACEHOLDER}} markers from site.json) */}
      <section className="max-w-5xl mx-auto px-4 py-12 border-b border-stone-200 space-y-8">
        <h2 className="text-xl sm:text-2xl font-bold text-stone-950">
          {t('landing:credibilityHeading')}
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Team / Institution / Pilot */}
          <div className="bg-white border border-stone-200 rounded-2xl p-5 space-y-3">
            <dl className="space-y-2.5 text-sm">
              <div>
                <dt className="text-xs font-bold uppercase tracking-wider text-stone-500">
                  {t('landing:credTeamLabel')}
                </dt>
                <dd className="text-stone-900 font-medium">{siteData.project.team}</dd>
              </div>
              <div>
                <dt className="text-xs font-bold uppercase tracking-wider text-stone-500">
                  {t('landing:credInstitutionLabel')}
                </dt>
                <dd className="text-stone-900 font-medium">{siteData.project.institution}</dd>
              </div>
              <div>
                <dt className="text-xs font-bold uppercase tracking-wider text-stone-500">
                  {t('landing:credSupervisorLabel')}
                </dt>
                <dd className="text-stone-900 font-medium">{siteData.project.supervisor}</dd>
              </div>
              <div className="pt-2 border-t border-stone-100">
                <dt className="text-xs font-bold uppercase tracking-wider text-amber-800">
                  {t('landing:credPilotLabel')}
                </dt>
                <dd className="text-stone-800 text-xs sm:text-sm mt-0.5">
                  {siteData.pilotPlan[lang]}
                </dd>
              </div>
            </dl>
          </div>

          {/* Safety & Privacy Commitments */}
          <div className="bg-white border border-stone-200 rounded-2xl p-5 space-y-3">
            <h3 className="text-sm font-bold text-teal-900 flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-teal-800" />
              <span>{t('landing:safetyHeading')}</span>
            </h3>
            <ul className="space-y-2 text-xs sm:text-sm text-stone-700 list-disc ps-5">
              <li>{t('landing:safetyNoAds')}</li>
              <li>{t('landing:safetyNoGps')}</li>
              <li>{t('landing:safetyChildren')}</li>
              <li>{t('landing:safetyHealth')}</li>
            </ul>
          </div>
        </div>

        {/* SDG Alignment (explicitly labelled as aligned goals) */}
        <div className="bg-white border border-stone-200 rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-bold text-stone-900">{t('landing:sdgHeading')}</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
            {siteData.sdgAlignment.map((sdg) => (
              <div
                key={sdg.code}
                className="p-3 rounded-xl bg-stone-50 border border-stone-200 text-xs"
              >
                <span className="font-bold text-teal-900 block mb-1">{sdg.code}</span>
                <span className="text-stone-700 leading-snug">
                  {t(`landing:${sdg.key}` as 'landing:sdg2')}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Official Data Sources Strip */}
        <div className="bg-white border border-stone-200 rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-bold text-stone-900 flex items-center gap-2">
            <Database className="w-4 h-4 text-teal-800" />
            <span>{t('landing:sourcesHeading')}</span>
          </h3>
          <div className="flex flex-wrap gap-2">
            {siteData.officialDataSources.map((src) => (
              <a
                key={src.id}
                href={src.url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-stone-50 hover:bg-teal-50 border border-stone-200 text-xs font-medium text-stone-800"
              >
                <span>{src.name}</span>
                <ExternalLink className="w-3 h-3 text-stone-500" />
              </a>
            ))}
          </div>
        </div>
      </section>

      {/* 3. How It Works (4 steps matching exact journey) */}
      <section id="how-it-works" className="max-w-5xl mx-auto px-4 py-12 border-b border-stone-200 space-y-6">
        <h2 className="text-xl sm:text-2xl font-bold text-stone-950">
          {t('landing:howHeading')}
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {[
            { title: t('landing:step1Title'), body: t('landing:step1Body') },
            { title: t('landing:step2Title'), body: t('landing:step2Body') },
            { title: t('landing:step3Title'), body: t('landing:step3Body') },
            { title: t('landing:step4Title'), body: t('landing:step4Body') },
          ].map((step, idx) => (
            <div
              key={idx}
              className="bg-white border border-stone-200 rounded-2xl p-5 space-y-2"
            >
              <h3 className="text-sm font-bold text-teal-950">{step.title}</h3>
              <p className="text-xs sm:text-sm text-stone-700 leading-relaxed">{step.body}</p>
            </div>
          ))}
        </div>
      </section>

      {/* 4. Interactive Tier-A District Preview (Real PBS Census 2023 facts + cited source/year) */}
      <section className="max-w-5xl mx-auto px-4 py-12 border-b border-stone-200 space-y-6">
        <div className="space-y-1">
          <h2 className="text-xl sm:text-2xl font-bold text-stone-950 flex items-center gap-2">
            <MapPin className="w-5 h-5 text-teal-800" />
            <span>{t('landing:previewHeading')}</span>
          </h2>
          <p className="text-xs sm:text-sm text-stone-600">{t('landing:previewSubtitle')}</p>
        </div>

        <div className="flex flex-wrap gap-2" role="tablist" aria-label={t('landing:previewHeading')}>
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
                className={`px-4 py-2.5 rounded-xl text-xs sm:text-sm font-bold border min-h-[44px] transition-colors ${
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

        <div className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="p-4 rounded-xl bg-stone-50 border border-stone-200">
              <span className="text-xs font-semibold text-stone-500 block">
                {t('landing:previewFact1')}
              </span>
              <span
                data-testid="preview-fact-population"
                className="text-2xl font-bold text-stone-950 mt-1 block"
              >
                {formatNumber(selectedDistrict.census2023.population)}
              </span>
            </div>

            <div className="p-4 rounded-xl bg-stone-50 border border-stone-200">
              <span className="text-xs font-semibold text-stone-500 block">
                {t('landing:previewFact2')}
              </span>
              <span className="text-2xl font-bold text-stone-950 mt-1 block">
                {formatNumber(selectedDistrict.census2023.areaSqKm)}
              </span>
            </div>

            <div className="p-4 rounded-xl bg-stone-50 border border-stone-200">
              <span className="text-xs font-semibold text-stone-500 block">
                {t('landing:previewFact3')}
              </span>
              <span className="text-2xl font-bold text-stone-950 mt-1 block">
                {formatNumber(selectedDistrict.census2023.urbanPct)}%
              </span>
            </div>
          </div>

          <div className="text-xs text-stone-600 flex flex-wrap items-center gap-x-4 gap-y-1 border-t border-stone-100 pt-3">
            <span>
              <strong>{t('landing:previewSourceLabel')}:</strong> {sourceMeta?.title} ({selectedDistrict.census2023.source_ref})
            </span>
            <span>
              <strong>{t('landing:previewYearLabel')}:</strong> {selectedDistrict.census2023.year}
            </span>
            <span className="px-2 py-0.5 rounded bg-teal-50 text-teal-900 font-semibold border border-teal-200">
              {selectedDistrict.census2023.confidence} · {selectedDistrict.census2023.retrieved_on}
            </span>
          </div>

          <p className="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-xl p-3">
            <strong>{t('common:dataPending')}:</strong> {t('landing:previewPendingNote')}
          </p>
        </div>
      </section>

      {/* 5. Limits Link & Editorial Footer */}
      <footer className="max-w-5xl mx-auto px-4 py-10 space-y-6 text-xs text-stone-600">
        <div>
          <button
            type="button"
            onClick={onOpenLimits}
            className="text-teal-900 hover:underline font-bold text-sm min-h-[44px]"
          >
            {t('landing:limitsLinkLabel')}
          </button>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-4 border-t border-stone-200 pt-6">
          <div className="space-y-1">
            <p className="font-bold text-stone-800">{t('common:appName')}</p>
            <p>{t('landing:footerTranslationNote')}</p>
          </div>
          <div className="space-y-1 text-start sm:text-end">
            <p>
              <strong>{t('landing:footerContact')}:</strong> {siteData.project.contact}
            </p>
            <p>{t('landing:footerPrivacy')}</p>
          </div>
        </div>
      </footer>
    </div>
  );
};
