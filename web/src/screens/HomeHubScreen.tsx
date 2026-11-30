import React from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import geoData from '../data/geo/districts.json';
import { getAllLessonSummaries } from '../services/lessonLoader';
import { getDueReviewItems, recommendNextLesson } from '../services/spacedReview';
import { resolveLocalized } from '../schemas/lessonSchema';
import { ArrowRight, RefreshCw, Compass } from 'lucide-react';

export const HomeHubScreen: React.FC = () => {
  const { t } = useTranslation(['home', 'onboarding', 'lessons', 'common']);
  const { activeProfile } = useAuth();
  const { lang } = useLanguage();
  const missingLabel = t('common:notYetTranslated');

  const province = geoData.provinces.find((p) => p.id === activeProfile?.provinceId);
  const district = geoData.districts.find((d) => d.id === activeProfile?.districtId);

  const masteryMap = activeProfile?.lessonMastery ?? {};
  const masteredCount = Object.values(masteryMap).filter((m) => m.passed).length;
  const dueReviews = getDueReviewItems(activeProfile?.reviewQueue ?? []);
  const gentleStreak = activeProfile?.gentleStreakDays ?? 0;

  const recommended = recommendNextLesson(
    getAllLessonSummaries(),
    masteryMap,
    activeProfile?.subjectLevels ?? {},
    activeProfile?.livelihoods ?? [],
  );

  const subjects = [
    { to: '/curriculum/languages', label: t('lessons:subjectLanguages') },
    { to: '/curriculum/math', label: t('lessons:subjectMath') },
    { to: '/curriculum/science', label: t('lessons:subjectScience') },
    { to: '/curriculum/agriculture', label: t('lessons:subjectAgriculture') },
    { to: '/curriculum/health', label: t('lessons:subjectHealth') },
    { to: '/curriculum/enterprise', label: t('lessons:subjectEnterprise') },
  ];

  return (
    <div className="max-w-3xl mx-auto px-4 py-8 space-y-8">
      {/* Calm Greeting */}
      <header className="space-y-1">
        <h1 data-testid="home-heading" className="text-2xl font-bold text-stone-950">
          {t('home:welcomeHeading', { name: activeProfile?.name || '' })}
        </h1>
        {province && (
          <p className="text-sm text-stone-600">
            {t('home:districtSummary', {
              district: district ? district.name[lang] : t('common:dataPending'),
              province: province.name[lang],
            })}
          </p>
        )}
      </header>

      {/* 1. Primary Action: Continue Learning */}
      {recommended && (
        <section className="bg-white border-2 border-teal-800 rounded-2xl p-6 space-y-4">
          <div className="space-y-1">
            <span className="text-xs font-bold uppercase tracking-wider text-teal-900">
              {t('home:recommendedNext')}
            </span>
            <h2 className="text-xl font-bold text-stone-950">
              {resolveLocalized(recommended.lesson.title, lang, missingLabel)}
            </h2>
            <p className="text-sm text-stone-700">{t(`lessons:${recommended.reasonKey}`)}</p>
          </div>
          <Link
            to={`/lesson/${recommended.lesson.id}`}
            className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-sm font-bold min-h-[48px]"
          >
            <span>{t('home:startLesson')}</span>
            <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
          </Link>
        </section>
      )}

      {/* 2. Due Reviews & Simple Progress */}
      <section className="bg-white border border-stone-200 rounded-2xl p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap gap-6 text-sm text-stone-800">
            <span>{t('home:masteredCount', { count: masteredCount })}</span>
            <span>{t('home:gentleStreak', { count: gentleStreak })}</span>
          </div>
          <Link
            to="/review"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-teal-50 hover:bg-teal-100 border border-teal-200 text-teal-950 text-sm font-semibold min-h-[44px]"
          >
            <RefreshCw className="w-4 h-4" />
            <span>{t('home:dueReviewsCount', { count: dueReviews.length })}</span>
          </Link>
        </div>

        <div className="flex flex-wrap gap-3 pt-3 border-t border-stone-100 text-sm">
          <Link
            to="/placement"
            className="inline-flex items-center gap-1.5 text-teal-900 font-semibold hover:underline min-h-[44px]"
          >
            <Compass className="w-4 h-4" />
            <span>{t('home:retakePlacement')}</span>
          </Link>
          <Link
            to="/lessons"
            className="inline-flex items-center gap-1.5 text-teal-900 font-semibold hover:underline min-h-[44px]"
          >
            <span>{t('home:openLessons')}</span>
          </Link>
        </div>
      </section>

      {/* 3. Subjects List */}
      <section className="space-y-3">
        <h2 className="text-lg font-bold text-stone-950">{t('lessons:title')}</h2>
        <div className="bg-white border border-stone-200 rounded-2xl divide-y divide-stone-100">
          {subjects.map((s) => (
            <Link
              key={s.to}
              to={s.to}
              className="px-5 py-4 flex items-center justify-between gap-3 hover:bg-stone-50 transition-colors min-h-[56px]"
            >
              <span className="text-base font-semibold text-stone-900">{s.label}</span>
              <ArrowRight className="w-4 h-4 text-teal-800 rtl:-scale-x-100 shrink-0" />
            </Link>
          ))}
        </div>
      </section>

      {/* Mobile quick links for District / Business / Health (since top nav collapses on small phones) */}
      <nav aria-label={t('common:navDistrict')} className="md:hidden space-y-2">
        <div className="bg-white border border-stone-200 rounded-2xl divide-y divide-stone-100">
          {[
            { to: '/district', label: t('home:openDistrictHub') },
            { to: '/business', label: t('home:openBusiness') },
            { to: '/health', label: t('home:openHealth') },
          ].map((item) => (
            <Link
              key={item.to}
              to={item.to}
              className="px-5 py-3.5 flex items-center justify-between text-sm font-semibold text-stone-800 min-h-[48px]"
            >
              <span>{item.label}</span>
              <ArrowRight className="w-4 h-4 text-teal-800 rtl:-scale-x-100" />
            </Link>
          ))}
        </div>
      </nav>
    </div>
  );
};
