import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import { getLessonSummariesBySubject } from '../services/lessonLoader';
import { resolveLocalized } from '../schemas/lessonSchema';
import { evaluateSafetyRules } from '../services/safetyEngine';
import type { SafetyRuleMatch } from '../types';
import { ArrowLeft, ArrowRight, ShieldPlus, ShieldAlert, BookOpen } from 'lucide-react';

export const HealthHubScreen: React.FC = () => {
  const { t } = useTranslation(['health', 'lessons', 'common']);
  const { lang } = useLanguage();
  const missingLabel = t('common:notYetTranslated');

  const healthLessons = getLessonSummariesBySubject('health');
  const [query, setQuery] = useState('');
  const [match, setMatch] = useState<SafetyRuleMatch | null>(null);

  const handleCheck = (e: React.FormEvent) => {
    e.preventDefault();
    setMatch(evaluateSafetyRules(query));
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-6 sm:py-8 space-y-6">
      <Link
        to="/home"
        className="inline-flex items-center gap-1.5 text-xs font-bold text-stone-600 hover:text-teal-900 min-h-[44px]"
      >
        <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
        <span>{t('common:navHome')}</span>
      </Link>

      <header className="bg-white border border-stone-200 rounded-2xl p-6 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h1
            data-testid="health-heading"
            className="text-2xl font-bold text-stone-950 flex items-center gap-2"
          >
            <ShieldPlus className="w-5 h-5 text-rose-700" />
            <span>{t('health:title')}</span>
          </h1>
          <span className="px-2.5 py-1 rounded-full bg-amber-50 border border-amber-200 text-amber-900 text-[11px] font-bold">
            {t('common:aiDraftBadge')}
          </span>
        </div>
        <p className="text-xs sm:text-sm text-rose-950 bg-rose-50 border border-rose-200 rounded-xl p-4 font-bold">
          {t('health:disclaimer')}
        </p>
      </header>

      {/* Health & Safety Lessons */}
      <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-bold text-stone-950 flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-teal-800" />
            <span>{t('health:lessonsHeading')}</span>
          </h2>
          <Link
            to="/curriculum/health"
            className="inline-flex items-center gap-1.5 text-xs font-bold text-teal-900 hover:underline min-h-[40px]"
          >
            <span>{t('health:openAllHealthLessons')}</span>
            <ArrowRight className="w-3.5 h-3.5 rtl:-scale-x-100" />
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {healthLessons.map((lesson) => (
            <Link
              key={lesson.id}
              to={`/lesson/${lesson.id}`}
              className="p-4 rounded-xl border border-stone-200 hover:border-teal-700 bg-stone-50 hover:bg-white transition-colors space-y-1"
            >
              <span className="text-[11px] font-bold text-teal-800">
                {lesson.level} · #{lesson.order}
              </span>
              <h3 className="text-sm font-bold text-stone-950">
                {resolveLocalized(lesson.title, lang, missingLabel)}
              </h3>
              <p className="text-xs text-stone-600 line-clamp-2">
                {resolveLocalized(lesson.objective, lang, missingLabel)}
              </p>
            </Link>
          ))}
        </div>
      </section>

      {/* Interactive Deterministic Safety Rule Engine */}
      <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
        <h2 className="text-lg font-bold text-stone-950 flex items-center gap-2">
          <ShieldAlert className="w-5 h-5 text-rose-700" />
          <span>{t('health:safetyCheckerHeading')}</span>
        </h2>
        <p className="text-xs sm:text-sm text-stone-600">{t('health:safetyCheckerIntro')}</p>

        <form onSubmit={handleCheck} className="flex flex-wrap gap-2">
          <input
            type="text"
            data-testid="safety-checker-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={t('health:safetyInputPlaceholder')}
            className="flex-1 min-w-[220px] min-h-[44px] px-3.5 rounded-xl border border-stone-300 text-sm"
          />
          <button
            type="submit"
            data-testid="safety-checker-btn"
            className="px-5 py-2.5 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-xs font-bold min-h-[44px]"
          >
            {t('health:safetyCheckBtn')}
          </button>
        </form>

        {match && (
          <div
            role="status"
            data-testid="safety-checker-result"
            className={`p-4 rounded-xl border text-xs sm:text-sm space-y-2 ${
              match.matched
                ? 'bg-rose-50 border-rose-300 text-rose-950'
                : 'bg-emerald-50 border-emerald-200 text-emerald-950'
            }`}
          >
            {match.matched ? (
              <>
                <p className="font-bold">
                  {lang === 'ur' ? match.titleUr : lang === 'sd' ? match.titleSd : match.titleEn}
                </p>
                <p className="whitespace-pre-line">
                  {lang === 'ur'
                    ? match.instructionsUr
                    : lang === 'sd'
                    ? match.instructionsSd
                    : match.instructionsEn}
                </p>
                {match.referralTarget && (
                  <p className="font-bold">
                    {t('health:referralLabel')}: {match.referralTarget}
                  </p>
                )}
              </>
            ) : (
              <p>{t('health:safetySafeMsg')}</p>
            )}
          </div>
        )}
      </section>
    </div>
  );
};
