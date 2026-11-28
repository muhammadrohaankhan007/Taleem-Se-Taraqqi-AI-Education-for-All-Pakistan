import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { getLessonSummaryById, loadLessonById } from '../services/lessonLoader';
import {
  getDueReviewItems,
  scheduleReviewItem,
  type SpacedReviewItem,
} from '../services/spacedReview';
import { resolveLocalized, type Lesson } from '../schemas/lessonSchema';
import { ExerciseRenderer } from '../components/ExerciseRenderer';
import { ArrowLeft, RefreshCw, CheckCircle2 } from 'lucide-react';

export const SpacedReviewScreen: React.FC = () => {
  const { t } = useTranslation(['lessons', 'common']);
  const { lang } = useLanguage();
  const { activeProfile, updateActiveProfile } = useAuth();
  const missingLabel = t('common:notYetTranslated');

  const queue = activeProfile?.reviewQueue ?? [];
  const dueItems = getDueReviewItems(queue);
  const [activeLesson, setActiveLesson] = useState<Lesson | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const reviewExercise = activeLesson?.quiz[0];

  const handleOpenReview = async (lessonId: string) => {
    setStatusMessage(null);
    const loaded = await loadLessonById(lessonId);
    setActiveLesson(loaded ?? null);
  };

  const handleReviewComplete = (passed: boolean) => {
    if (!activeProfile || !activeLesson) return;
    const prev = queue.find((r) => r.lessonId === activeLesson.id);
    const updatedItem = scheduleReviewItem(
      prev,
      activeLesson.id,
      activeLesson.skills[0] ?? activeLesson.id,
      passed,
    );
    const nextQueue = [
      ...queue.filter((r) => r.lessonId !== activeLesson.id),
      updatedItem,
    ];
    updateActiveProfile({ reviewQueue: nextQueue });
    setStatusMessage(t('lessons:reviewCompleted'));
    setActiveLesson(null);
  };

  const renderQueueCard = (item: SpacedReviewItem) => {
    const summary = getLessonSummaryById(item.lessonId);
    if (!summary) return null;
    const dueDateStr = item.nextReviewAt.slice(0, 10);
    return (
      <div
        key={item.lessonId}
        data-testid={`review-item-${item.lessonId}`}
        className="bg-white border border-stone-200 rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4"
      >
        <div className="space-y-1">
          <h3 className="text-sm sm:text-base font-bold text-stone-950">
            {resolveLocalized(summary.title, lang, missingLabel)}
          </h3>
          <div className="flex flex-wrap items-center gap-2 text-xs text-stone-600">
            <span className="px-2 py-0.5 rounded-full bg-teal-50 text-teal-900 font-bold">
              {t('lessons:reviewBoxLabel', { box: item.box })}
            </span>
            <span>{t('lessons:reviewDueDate', { date: dueDateStr })}</span>
          </div>
        </div>

        <button
          type="button"
          data-testid={`review-now-${item.lessonId}`}
          onClick={() => void handleOpenReview(item.lessonId)}
          className="px-4 py-2.5 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-xs font-bold min-h-[44px]"
        >
          {t('lessons:reviewPracticeNow')}
        </button>
      </div>
    );
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-6 sm:py-8 space-y-6">
      <Link
        to="/lessons"
        className="inline-flex items-center gap-1.5 text-xs font-bold text-stone-600 hover:text-teal-900 min-h-[44px]"
      >
        <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
        <span>{t('lessons:backToCurriculum')}</span>
      </Link>

      <header className="bg-white border border-stone-200 rounded-2xl p-6 space-y-2">
        <h1
          data-testid="review-heading"
          className="text-2xl font-bold text-stone-950 flex items-center gap-2"
        >
          <RefreshCw className="w-5 h-5 text-teal-800" />
          <span>{t('lessons:reviewHeading')}</span>
        </h1>
        <p className="text-sm text-stone-600">{t('lessons:reviewSubtitle')}</p>
      </header>

      {statusMessage && (
        <div
          role="status"
          data-testid="review-status-banner"
          className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-950 text-sm font-bold flex items-center gap-2"
        >
          <CheckCircle2 className="w-4 h-4 text-emerald-700" />
          <span>{statusMessage}</span>
        </div>
      )}

      {activeLesson && reviewExercise && (
        <section className="space-y-3">
          <h2 className="text-base font-bold text-stone-900">
            {resolveLocalized(activeLesson.title, lang, missingLabel)}
          </h2>
          <ExerciseRenderer
            key={`review-ex-${activeLesson.id}`}
            item={reviewExercise}
            showHints
            testIdPrefix="review-ex"
            onResult={(right) => handleReviewComplete(right)}
          />
        </section>
      )}

      {dueItems.length > 0 ? (
        <section className="space-y-3">{dueItems.map(renderQueueCard)}</section>
      ) : (
        <div className="p-5 rounded-2xl bg-stone-50 border border-stone-200 text-sm text-stone-700">
          {t('lessons:reviewEmpty')}
        </div>
      )}

      {queue.length > dueItems.length && (
        <section className="space-y-3">
          <h2 className="text-base font-bold text-stone-900">
            {t('lessons:reviewUpcomingHeading')}
          </h2>
          {queue
            .filter((q) => !dueItems.some((d) => d.lessonId === q.lessonId))
            .map(renderQueueCard)}
        </section>
      )}
    </div>
  );
};
