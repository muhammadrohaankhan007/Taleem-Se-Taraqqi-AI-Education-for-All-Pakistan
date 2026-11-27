import React from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import geoData from '../data/geo/districts.json';
import { getAllValidatedLessons } from '../services/lessonLoader';
import { getDueReviewItems, recommendNextLesson } from '../services/spacedReview';
import { resolveLocalized } from '../schemas/lessonSchema';
import {
  BookOpen,
  MapPin,
  Briefcase,
  ShieldPlus,
  ArrowRight,
  Settings,
  RefreshCw,
  Compass,
  Award,
} from 'lucide-react';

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
    getAllValidatedLessons(),
    masteryMap,
    activeProfile?.subjectLevels ?? {},
    activeProfile?.livelihoods ?? [],
  );

  const cards = [
    { to: '/lessons', title: t('home:openLessons'), icon: BookOpen },
    { to: '/district', title: t('home:openDistrictHub'), icon: MapPin },
    { to: '/business', title: t('home:openBusiness'), icon: Briefcase },
    { to: '/health', title: t('home:openHealth'), icon: ShieldPlus },
  ];

  return (
    <div className="max-w-5xl mx-auto px-4 py-8 space-y-6">
      <section className="bg-white border border-stone-200 rounded-2xl p-6 sm:p-8 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <span className="w-14 h-14 rounded-2xl bg-teal-50 border border-teal-200 flex items-center justify-center text-3xl">
              {activeProfile?.avatar || '🌱'}
            </span>
            <div>
              <h1 data-testid="home-heading" className="text-2xl font-bold text-stone-950">
                {t('home:welcomeHeading', { name: activeProfile?.name || '' })}
              </h1>
              {province && (
                <p className="text-xs sm:text-sm text-stone-600 mt-0.5">
                  {t('home:districtSummary', {
                    district: district ? district.name[lang] : t('common:dataPending'),
                    province: province.name[lang],
                  })}
                </p>
              )}
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Link
              to="/placement"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-teal-50 hover:bg-teal-100 border border-teal-200 text-teal-950 text-xs font-bold min-h-[44px]"
            >
              <Compass className="w-4 h-4" />
              <span>{t('home:retakePlacement')}</span>
            </Link>
            <Link
              to="/settings"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-stone-100 hover:bg-stone-200 text-stone-800 text-xs font-bold min-h-[44px]"
            >
              <Settings className="w-4 h-4" />
              <span>{t('home:switchProfile')}</span>
            </Link>
          </div>
        </div>

        {/* Learning progress stats bar */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2 border-t border-stone-100">
          <div className="p-3 rounded-xl bg-stone-50 border border-stone-200 flex items-center gap-2.5 text-xs font-bold text-stone-800">
            <Award className="w-4 h-4 text-teal-800 shrink-0" />
            <span>{t('home:masteredCount', { count: masteredCount })}</span>
          </div>
          <div className="p-3 rounded-xl bg-stone-50 border border-stone-200 flex items-center gap-2.5 text-xs font-bold text-stone-800">
            <BookOpen className="w-4 h-4 text-amber-700 shrink-0" />
            <span>{t('home:gentleStreak', { count: gentleStreak })}</span>
          </div>
          <Link
            to="/review"
            className="p-3 rounded-xl bg-teal-50 hover:bg-teal-100 border border-teal-200 flex items-center justify-between gap-2 text-xs font-bold text-teal-950"
          >
            <span className="flex items-center gap-2">
              <RefreshCw className="w-4 h-4 shrink-0" />
              <span>{t('home:dueReviewsCount', { count: dueReviews.length })}</span>
            </span>
            <ArrowRight className="w-3.5 h-3.5 rtl:-scale-x-100" />
          </Link>
        </div>

        {activeProfile && activeProfile.livelihoods.length > 0 && (
          <div className="pt-3 border-t border-stone-100 space-y-1.5">
            <span className="text-xs font-bold text-stone-500 block">
              {t('home:livelihoodsLabel')}
            </span>
            <div className="flex flex-wrap gap-2">
              {activeProfile.livelihoods.map((liv) => (
                <span
                  key={liv}
                  className="px-3 py-1 rounded-full bg-teal-50 border border-teal-200 text-teal-900 text-xs font-semibold"
                >
                  {t(
                    `onboarding:livelihood${liv.charAt(0).toUpperCase()}${liv.slice(1)}` as 'onboarding:livelihoodCrops',
                  )}
                </span>
              ))}
            </div>
          </div>
        )}
      </section>

      {recommended && (
        <section className="bg-teal-50/80 border-2 border-teal-200 rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4">
          <div className="space-y-1">
            <span className="text-xs font-bold text-teal-800 uppercase tracking-wide">
              {t('home:recommendedNext')}
            </span>
            <h2 className="text-base sm:text-lg font-bold text-stone-950">
              {resolveLocalized(recommended.lesson.title, lang, missingLabel)}
            </h2>
            <p className="text-xs text-stone-700">{t(`lessons:${recommended.reasonKey}`)}</p>
          </div>
          <Link
            to={`/lesson/${recommended.lesson.id}`}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-xs font-bold min-h-[44px]"
          >
            <span>{t('home:startLesson')}</span>
            <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
          </Link>
        </section>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {cards.map(({ to, title, icon: Icon }) => (
          <Link
            key={to}
            to={to}
            className="bg-white border-2 border-stone-200 hover:border-teal-700 rounded-2xl p-6 flex items-center justify-between gap-4 transition-colors min-h-[88px]"
          >
            <span className="flex items-center gap-3.5">
              <span className="w-11 h-11 rounded-xl bg-teal-50 text-teal-900 flex items-center justify-center">
                <Icon className="w-5 h-5" />
              </span>
              <span className="text-base font-bold text-stone-900">{title}</span>
            </span>
            <ArrowRight className="w-4 h-4 text-teal-800 rtl:-scale-x-100" />
          </Link>
        ))}
      </div>
    </div>
  );
};
