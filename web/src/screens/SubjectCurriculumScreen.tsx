import React from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { getAllValidatedLessons, getLessonsBySubject } from '../services/lessonLoader';
import {
  getDueReviewItems,
  isLessonUnlocked,
  recommendNextLesson,
} from '../services/spacedReview';
import {
  resolveLocalized,
  type Lesson,
  type LessonLevel,
  type LessonSubject,
} from '../schemas/lessonSchema';
import { tts } from '../services/tts';
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Lock,
  PlayCircle,
  Volume2,
  RefreshCw,
  Compass,
} from 'lucide-react';

const ACTIVE_SUBJECTS: LessonSubject[] = ['languages', 'math'];

export const SubjectCurriculumScreen: React.FC = () => {
  const { subject: subjectParam } = useParams<{ subject?: string }>();
  const navigate = useNavigate();
  const { t } = useTranslation(['lessons', 'common']);
  const { lang } = useLanguage();
  const { activeProfile } = useAuth();
  const missingLabel = t('common:notYetTranslated');

  const activeSubject: LessonSubject =
    subjectParam === 'languages' || subjectParam === 'math' ? subjectParam : 'math';

  const allLessons = getAllValidatedLessons();
  const subjectLessons = getLessonsBySubject(activeSubject);
  const masteryMap = activeProfile?.lessonMastery ?? {};
  const subjectLevels = activeProfile?.subjectLevels ?? {};
  const dueReviews = getDueReviewItems(activeProfile?.reviewQueue ?? []);

  const recommended = recommendNextLesson(
    allLessons,
    masteryMap,
    subjectLevels,
    activeProfile?.livelihoods ?? [],
  );

  // Group lessons by level
  const levelsOrder: LessonLevel[] = ['L0', 'L1', 'L2', 'L3'];
  const grouped = levelsOrder
    .map((lvl) => ({
      level: lvl,
      lessons: subjectLessons.filter((l) => l.level === lvl),
    }))
    .filter((g) => g.lessons.length > 0);

  const levelHeading = (lvl: LessonLevel): string => {
    switch (lvl) {
      case 'L0':
        return t('lessons:levelL0');
      case 'L1':
        return t('lessons:levelL1');
      case 'L2':
        return t('lessons:levelL2');
      case 'L3':
        return t('lessons:levelL3');
      default:
        return t('lessons:levelLabel', { level: lvl });
    }
  };

  const getPrereqTitle = (lesson: Lesson): string => {
    const firstPre = lesson.prerequisites[0];
    const found = allLessons.find((l) => l.id === firstPre);
    return found ? resolveLocalized(found.title, lang, missingLabel) : firstPre ?? '';
  };

  const recReasonText = recommended ? t(`lessons:${recommended.reasonKey}`) : '';

  return (
    <div className="max-w-5xl mx-auto px-4 py-6 sm:py-8 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link
          to="/home"
          className="inline-flex items-center gap-1.5 text-xs font-bold text-stone-600 hover:text-teal-900 min-h-[44px]"
        >
          <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
          <span>{t('common:navHome')}</span>
        </Link>

        <div className="flex flex-wrap items-center gap-2">
          <Link
            to="/placement"
            data-testid="curriculum-placement-link"
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-stone-300 bg-white hover:border-teal-700 text-stone-800 text-xs font-bold min-h-[40px]"
          >
            <Compass className="w-4 h-4 text-teal-800" />
            <span>{t('lessons:takePlacement')}</span>
          </Link>
          <Link
            to="/review"
            data-testid="curriculum-review-link"
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-teal-50 hover:bg-teal-100 border border-teal-200 text-teal-950 text-xs font-bold min-h-[40px]"
          >
            <RefreshCw className="w-4 h-4" />
            <span>{t('lessons:openReviewQueue', { count: dueReviews.length })}</span>
          </Link>
        </div>
      </div>

      {/* Header */}
      <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h1 data-testid="curriculum-heading" className="text-2xl font-bold text-stone-950 flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-teal-800" />
            <span>{t('lessons:title')}</span>
          </h1>
          <span className="px-2.5 py-1 rounded-full bg-amber-50 border border-amber-200 text-amber-900 text-[11px] font-bold">
            {t('common:aiDraftBadge')}
          </span>
        </div>
        <p className="text-sm text-stone-600">{t('lessons:subtitle')}</p>

        {/* Subject Tabs */}
        <div className="flex flex-wrap gap-2 pt-2">
          {ACTIVE_SUBJECTS.map((subj) => {
            const active = subj === activeSubject;
            return (
              <button
                key={subj}
                type="button"
                data-testid={`subject-tab-${subj}`}
                onClick={() => navigate(`/curriculum/${subj}`)}
                className={`px-4 py-2.5 rounded-xl text-xs sm:text-sm font-bold min-h-[44px] border-2 transition-colors ${
                  active
                    ? 'border-teal-900 bg-teal-900 text-white'
                    : 'border-stone-200 bg-stone-50 text-stone-800 hover:border-teal-700'
                }`}
              >
                {subj === 'languages' ? t('lessons:subjectLanguages') : t('lessons:subjectMath')}
              </button>
            );
          })}
        </div>
      </section>

      {/* Recommended Next Lesson */}
      {recommended && (
        <section
          data-testid="recommended-lesson-card"
          className="bg-teal-50/80 border-2 border-teal-200 rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4"
        >
          <div className="space-y-1.5 max-w-2xl">
            <span className="text-xs font-bold text-teal-800 uppercase tracking-wide">
              {t('lessons:recommendedHeading')}
            </span>
            <h2 className="text-base sm:text-lg font-bold text-stone-950">
              {resolveLocalized(recommended.lesson.title, lang, missingLabel)}
            </h2>
            <p className="text-xs sm:text-sm text-stone-700">{recReasonText}</p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() =>
                tts.speak(
                  `${resolveLocalized(recommended.lesson.title, lang, missingLabel)}. ${recReasonText}`,
                  lang,
                )
              }
              className="inline-flex items-center gap-1.5 px-3.5 py-2.5 rounded-xl bg-white border border-teal-300 text-teal-950 text-xs font-bold min-h-[44px]"
            >
              <Volume2 className="w-4 h-4" />
              <span>{t('lessons:listenReason')}</span>
            </button>
            <Link
              to={`/lesson/${recommended.lesson.id}`}
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-xs font-bold min-h-[44px]"
            >
              <span>{t('lessons:statusUnlocked')}</span>
              <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
            </Link>
          </div>
        </section>
      )}

      {/* Skill Map grouped by Level */}
      <div className="space-y-6">
        {grouped.map((group) => (
          <section key={group.level} className="space-y-3">
            <h2 className="text-base sm:text-lg font-bold text-stone-900">
              {levelHeading(group.level)}
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
              {group.lessons.map((lesson) => {
                const record = masteryMap[lesson.id];
                const mastered = Boolean(record?.passed);
                const unlocked = isLessonUnlocked(
                  lesson,
                  masteryMap,
                  subjectLevels[lesson.subject],
                );
                const title = resolveLocalized(lesson.title, lang, missingLabel);
                const objective = resolveLocalized(lesson.objective, lang, missingLabel);

                if (!unlocked && !mastered) {
                  return (
                    <div
                      key={lesson.id}
                      data-testid={`lesson-card-${lesson.id}`}
                      className="bg-stone-50 border border-stone-200 rounded-2xl p-5 space-y-2 opacity-75"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-bold text-stone-500">
                          {lesson.level} · #{lesson.order}
                        </span>
                        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-stone-200 text-stone-700 text-[11px] font-bold">
                          <Lock className="w-3 h-3" />
                          <span>{t('lessons:statusLocked')}</span>
                        </span>
                      </div>
                      <h3 className="text-sm sm:text-base font-bold text-stone-700">{title}</h3>
                      <p className="text-xs text-stone-500">
                        {t('lessons:prerequisiteLabel', { title: getPrereqTitle(lesson) })}
                      </p>
                    </div>
                  );
                }

                return (
                  <Link
                    key={lesson.id}
                    to={`/lesson/${lesson.id}`}
                    data-testid={`lesson-card-${lesson.id}`}
                    className={`rounded-2xl border-2 p-5 space-y-2 transition-colors block ${
                      mastered
                        ? 'bg-emerald-50/40 border-emerald-200 hover:border-emerald-500'
                        : 'bg-white border-stone-200 hover:border-teal-700'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-bold text-teal-800">
                        {lesson.level} · #{lesson.order}
                      </span>
                      <span
                        className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold ${
                          mastered
                            ? 'bg-emerald-100 text-emerald-900'
                            : 'bg-teal-50 text-teal-900'
                        }`}
                      >
                        {mastered ? (
                          <CheckCircle2 className="w-3.5 h-3.5" />
                        ) : (
                          <PlayCircle className="w-3.5 h-3.5" />
                        )}
                        <span>
                          {mastered ? t('lessons:statusMastered') : t('lessons:statusUnlocked')}
                        </span>
                      </span>
                    </div>
                    <h3 className="text-sm sm:text-base font-bold text-stone-950">{title}</h3>
                    <p className="text-xs text-stone-600 line-clamp-2">{objective}</p>
                  </Link>
                );
              })}
            </div>
          </section>
        ))}
      </div>
    </div>
  );
};
