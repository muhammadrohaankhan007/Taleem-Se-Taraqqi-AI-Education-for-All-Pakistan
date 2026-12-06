import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import {
  getLessonSummariesBySubject,
  loadLessonById,
} from '../services/lessonLoader';
import { resolveLocalized, type Lesson } from '../schemas/lessonSchema';
import { loadDistrictProfile, loadProvinceProfile } from '../services/districtLoader';
import type { DistrictProfile, ProvinceProfile } from '../schemas/districtSchema';
import { evaluateMastery, scheduleReviewItem } from '../services/spacedReview';
import { ExerciseRenderer } from '../components/ExerciseRenderer';
import { ListenButton } from '../components/ListenButton';
import { VoiceGuideBar } from '../components/VoiceGuideBar';
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  AlertTriangle,
  Sparkles,
  RotateCcw,
  ShieldAlert,
} from 'lucide-react';

type LessonStep = 'objective' | 'explain' | 'worked' | 'guided' | 'independent' | 'quiz';

const STEPS: LessonStep[] = ['objective', 'explain', 'worked', 'guided', 'independent', 'quiz'];

function computeNextStreak(lastStudiedDate: string | undefined, currentStreak: number): {
  gentleStreakDays: number;
  lastStudiedDate: string;
} {
  const today = new Date().toISOString().slice(0, 10);
  if (lastStudiedDate === today) {
    return { gentleStreakDays: Math.max(1, currentStreak), lastStudiedDate: today };
  }
  return { gentleStreakDays: Math.max(1, currentStreak + 1), lastStudiedDate: today };
}

export const LessonPlayerScreen: React.FC = () => {
  const { lessonId } = useParams<{ lessonId: string }>();
  const navigate = useNavigate();
  const { t } = useTranslation(['lessons', 'common', 'errors']);
  const { lang } = useLanguage();
  const { activeProfile, updateActiveProfile } = useAuth();
  const missingLabel = t('common:notYetTranslated');

  const [loadedId, setLoadedId] = useState<string>('');
  const [lesson, setLesson] = useState<Lesson | undefined>(undefined);
  const [loadFailed, setLoadFailed] = useState(false);
  const [reloadNonce, setReloadNonce] = useState(0);
  const [step, setStep] = useState<LessonStep>('objective');
  const [quizScores, setQuizScores] = useState<Record<string, boolean>>({});
  const [quizFinalized, setQuizFinalized] = useState(false);
  const [quizAttemptKey, setQuizAttemptKey] = useState(0);

  const [districtData, setDistrictData] = useState<DistrictProfile | null>(null);
  const [provinceData, setProvinceData] = useState<ProvinceProfile | null>(null);

  const districtId = activeProfile?.districtId ?? null;
  const provinceId = activeProfile?.provinceId ?? null;
  const currentId = `${lessonId ?? ''}:${reloadNonce}`;
  const loadingLesson = loadedId !== currentId;

  useEffect(() => {
    let active = true;
    async function loadCurrent() {
      try {
        const found = lessonId ? await loadLessonById(lessonId) : undefined;
        if (active) {
          setLesson(found);
          setLoadFailed(false);
          setLoadedId(currentId);
          setStep('objective');
          setQuizScores({});
          setQuizFinalized(false);
        }
      } catch {
        if (active) {
          setLesson(undefined);
          setLoadFailed(true);
          setLoadedId(currentId);
        }
      }
    }
    void loadCurrent();
    return () => {
      active = false;
    };
  }, [lessonId, currentId]);

  useEffect(() => {
    let active = true;
    async function loadGeo() {
      const [d, p] = await Promise.all([
        districtId ? loadDistrictProfile(districtId) : Promise.resolve(null),
        provinceId ? loadProvinceProfile(provinceId) : Promise.resolve(null),
      ]);
      if (active) {
        setDistrictData(d);
        setProvinceData(p);
      }
    }
    void loadGeo();
    return () => {
      active = false;
    };
  }, [districtId, provinceId]);

  if (loadingLesson) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-12 text-center text-sm text-stone-500">
        {t('common:loading')}
      </div>
    );
  }

  if (loadFailed) {
    return (
      <div
        role="alert"
        data-testid="lesson-load-error"
        className="max-w-lg mx-auto px-4 py-12 text-center space-y-4"
      >
        <p className="text-sm font-bold text-rose-900 bg-rose-50 border border-rose-200 rounded-xl p-4">
          {t('errors:lessonLoadFailed')}
        </p>
        <div className="flex flex-wrap items-center justify-center gap-3">
          <button
            type="button"
            data-testid="lesson-retry-load-btn"
            onClick={() => setReloadNonce((n) => n + 1)}
            className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-xs font-bold min-h-[44px]"
          >
            <RotateCcw className="w-4 h-4" />
            <span>{t('errors:retryLoad')}</span>
          </button>
          <Link
            to="/lessons"
            className="inline-flex items-center gap-2 px-5 py-3 rounded-xl border border-stone-300 bg-white text-stone-800 text-xs font-bold min-h-[44px]"
          >
            <span>{t('lessons:backToCurriculum')}</span>
          </Link>
        </div>
      </div>
    );
  }

  if (!lesson) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-12 text-center space-y-4">
        <p className="text-base font-bold text-stone-900">{t('lessons:lessonNotFound')}</p>
        <Link
          to="/lessons"
          className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-teal-900 text-white text-xs font-bold min-h-[44px]"
        >
          <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
          <span>{t('lessons:backToCurriculum')}</span>
        </Link>
      </div>
    );
  }

  const subjectLessons = getLessonSummariesBySubject(lesson.subject);
  const currentIdx = subjectLessons.findIndex((l) => l.id === lesson.id);
  const nextLesson = currentIdx >= 0 ? subjectLessons[currentIdx + 1] : undefined;

  const titleText = resolveLocalized(lesson.title, lang, missingLabel);
  const objectiveText = resolveLocalized(lesson.objective, lang, missingLabel);
  const guidedItem = lesson.practice[0];
  const independentItems = lesson.practice.slice(1);

  const stepIndex = STEPS.indexOf(step);
  const stepLabels: Record<LessonStep, string> = {
    objective: t('lessons:step1Objective'),
    explain: t('lessons:step2Explain'),
    worked: t('lessons:step3Worked'),
    guided: t('lessons:step4Guided'),
    independent: t('lessons:step5Independent'),
    quiz: t('lessons:step6Quiz'),
  };

  const answeredQuizCount = Object.keys(quizScores).length;
  const quizCorrectCount = Object.values(quizScores).filter(Boolean).length;
  const quizOutcome = evaluateMastery(quizCorrectCount, lesson.quiz.length);

  const handleFinalizeQuiz = () => {
    setQuizFinalized(true);
    if (!activeProfile) return;

    const existingMastery = activeProfile.lessonMastery?.[lesson.id];
    const updatedMastery = {
      ...(activeProfile.lessonMastery ?? {}),
      [lesson.id]: {
        lessonId: lesson.id,
        scorePct: quizOutcome.scorePct,
        correctCount: quizCorrectCount,
        totalCount: lesson.quiz.length,
        passed: quizOutcome.passed || Boolean(existingMastery?.passed),
        attempts: (existingMastery?.attempts ?? 0) + 1,
        lastAttemptAt: new Date().toISOString(),
      },
    };

    const existingQueue = activeProfile.reviewQueue ?? [];
    const skill = lesson.skills[0] ?? lesson.id;
    const prevReview = existingQueue.find((r) => r.lessonId === lesson.id);
    const nextReview = scheduleReviewItem(prevReview, lesson.id, skill, quizOutcome.passed);
    const updatedQueue = [
      ...existingQueue.filter((r) => r.lessonId !== lesson.id),
      nextReview,
    ];

    const streak = computeNextStreak(
      activeProfile.lastStudiedDate,
      activeProfile.gentleStreakDays ?? 0,
    );

    updateActiveProfile({
      lessonMastery: updatedMastery,
      reviewQueue: updatedQueue,
      stars: activeProfile.stars + (quizOutcome.passed ? 10 : 2),
      gentleStreakDays: streak.gentleStreakDays,
      lastStudiedDate: streak.lastStudiedDate,
    });
  };

  const handleRetryQuiz = () => {
    setQuizScores({});
    setQuizFinalized(false);
    setQuizAttemptKey((k) => k + 1);
  };

  const renderDistrictFactCard = (
    category: 'crops' | 'livestock' | 'demographics',
    introText: string,
  ) => {
    const pickFacts = (profile: DistrictProfile | ProvinceProfile | null) =>
      profile
        ? profile.facts.filter((f) => f.category === category && f.value !== null).slice(0, 3)
        : [];

    const districtFacts = pickFacts(districtData);
    const useDistrict = districtFacts.length > 0 && districtData !== null;
    const chosenFacts = useDistrict ? districtFacts : pickFacts(provinceData);
    const placeName = useDistrict
      ? districtData.name[lang]
      : provinceData
      ? provinceData.name[lang]
      : t('common:dataPending');

    const factLines = chosenFacts.map((f) => ({
      label: f.label[lang],
      value: `${(f.value ?? 0).toLocaleString()} ${f.unit}`,
      source: f.source_ref,
      year: f.year,
    }));

    return (
      <div
        data-testid="lesson-district-fact"
        className="p-4 rounded-xl bg-teal-50/70 border border-teal-200 space-y-2.5"
      >
        <p className="text-xs font-bold text-teal-950">{introText}</p>
        {factLines.length > 0 ? (
          <div className="space-y-1.5">
            {factLines.map((f, i) => (
              <div
                key={i}
                className="flex flex-wrap items-center justify-between gap-2 bg-white border border-teal-100 rounded-lg px-3 py-2 text-xs"
              >
                <span className="font-bold text-stone-900">
                  {placeName} · {f.label}
                </span>
                <span className="font-bold text-teal-900">{f.value}</span>
              </div>
            ))}
            <p className="text-[11px] text-teal-800">
              {t('lessons:districtFactSource', {
                source: factLines[0].source,
                year: factLines[0].year,
              })}
            </p>
          </div>
        ) : (
          <p className="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-lg p-3">
            {t('lessons:districtFactPending')}
          </p>
        )}
      </div>
    );
  };

  const progressPct = Math.round(((stepIndex + 1) / STEPS.length) * 100);

  return (
    <div className="max-w-[720px] mx-auto px-4 py-6 sm:py-8 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link
          to={`/curriculum/${lesson.subject}`}
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-stone-700 hover:text-teal-900 min-h-[44px]"
        >
          <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
          <span>{t('lessons:backToCurriculum')}</span>
        </Link>

        {lesson.illustrativeCurrencyNote && (
          <span className="px-2.5 py-1 rounded-lg bg-stone-100 border border-stone-300 text-stone-700 text-xs font-semibold">
            {t('lessons:illustrativeCurrencyBadge')}
          </span>
        )}
      </div>

      {/* Focus-mode Progress Bar */}
      <div
        className="w-full h-2 rounded-full bg-stone-200 overflow-hidden"
        role="progressbar"
        aria-label={titleText}
        aria-valuenow={progressPct}
        aria-valuemin={0}
        aria-valuemax={100}
      >
        <div
          className="h-full bg-teal-800 transition-all"
          style={{ width: `${progressPct}%` }}
        />
      </div>

      {/* Header card */}
      <header className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="space-y-1">
            <span className="text-xs font-bold text-teal-900 uppercase tracking-wide">
              {t('lessons:levelLabel', { level: lesson.level })}
            </span>
            <h1 data-testid="lesson-title" className="text-xl sm:text-2xl font-bold text-stone-950">
              {titleText}
            </h1>
          </div>
          <ListenButton
            text={`${titleText}. ${objectiveText}`}
            speechHint={lesson.speech}
            testId="lesson-listen-btn"
          />
        </div>

        {/* 6-step navigation pills */}
        <nav aria-label={titleText} className="flex flex-wrap gap-2 pt-2">
          {STEPS.map((s) => {
            const active = s === step;
            return (
              <button
                key={s}
                type="button"
                data-testid={`lesson-step-tab-${s}`}
                onClick={() => setStep(s)}
                className={`px-3 py-2 rounded-xl text-xs font-semibold min-h-[44px] border transition-colors ${
                  active
                    ? 'bg-teal-900 text-white border-teal-900'
                    : 'bg-stone-50 text-stone-700 border-stone-200 hover:border-teal-700'
                }`}
              >
                {stepLabels[s]}
              </button>
            );
          })}
        </nav>
      </header>

      {/* STEP 1: OBJECTIVE */}
      {step === 'objective' && (
        <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
          <h2 className="text-lg font-bold text-stone-950 flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-teal-800" />
            <span>{stepLabels.objective}</span>
          </h2>
          <p className="text-base text-stone-800 leading-relaxed">{objectiveText}</p>
          {lesson.sources.length > 0 && (
            <p className="text-xs text-stone-500 pt-2 border-t border-stone-100 leading-relaxed">
              <strong className="me-1">{t('lessons:sourcesLabel')}:</strong>
              <bdi dir="ltr">{lesson.sources.join(' · ')}</bdi>
            </p>
          )}
        </section>
      )}

      {/* STEP 2: EXPLAIN */}
      {step === 'explain' && (
        <section className="space-y-4">
          <VoiceGuideBar
            guidanceKey="lesson.step_explain"
            testId="lesson-explain-voice-guide"
            compact
          />
          {lesson.explain.map((block, idx) => (
            <div key={idx} className="bg-white border border-stone-200 rounded-2xl p-6 space-y-3">
              <h2 className="text-base sm:text-lg font-bold text-stone-950">
                {resolveLocalized(block.heading, lang, missingLabel)}
              </h2>
              {block.type === 'text' && (
                <p className="text-sm sm:text-base text-stone-700 leading-relaxed">
                  {resolveLocalized(block.body, lang, missingLabel)}
                </p>
              )}
              {block.type === 'diagram' && (
                <div className="space-y-2">
                  <div className="p-4 rounded-xl bg-stone-50 border border-stone-200 text-center text-base sm:text-lg font-bold text-teal-950">
                    {block.visual}
                  </div>
                  <p className="text-xs sm:text-sm text-stone-600">
                    {resolveLocalized(block.caption, lang, missingLabel)}
                  </p>
                </div>
              )}
              {block.type === 'district_fact' &&
                renderDistrictFactCard(
                  block.factCategory,
                  resolveLocalized(block.intro, lang, missingLabel),
                )}
            </div>
          ))}
        </section>
      )}

      {/* STEP 3: WORKED EXAMPLE */}
      {step === 'worked' && (
        <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
          <VoiceGuideBar
            guidanceKey="lesson.step_explain"
            testId="lesson-worked-voice-guide"
            compact
          />
          <h2 className="text-lg font-bold text-stone-950">
            {resolveLocalized(lesson.workedExample.title, lang, missingLabel)}
          </h2>
          <div className="space-y-3">
            {lesson.workedExample.steps.map((st, idx) => (
              <div
                key={idx}
                className="p-4 rounded-xl bg-stone-50 border border-stone-200 space-y-1.5"
              >
                <span className="text-xs font-bold text-teal-800">
                  {t('lessons:workedStepLabel', { num: idx + 1 })}
                </span>
                <p className="text-sm font-bold text-stone-900">
                  {resolveLocalized(st.prompt, lang, missingLabel)}
                </p>
                <p className="text-xs sm:text-sm text-stone-700">
                  {resolveLocalized(st.calculationOrNote, lang, missingLabel)}
                </p>
                <p className="text-sm font-bold text-teal-950">
                  {resolveLocalized(st.result, lang, missingLabel)}
                </p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* STEP 4: GUIDED PRACTICE */}
      {step === 'guided' && guidedItem && (
        <section className="space-y-4">
          <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-xs sm:text-sm text-amber-950 font-semibold">
            {t('lessons:guidedIntro')}
          </div>
          <ExerciseRenderer
            key={`guided-${guidedItem.id}`}
            item={guidedItem}
            showHints
            testIdPrefix="guided"
          />
        </section>
      )}

      {/* STEP 5: INDEPENDENT PRACTICE */}
      {step === 'independent' && (
        <section className="space-y-4">
          {independentItems.map((item) => (
            <ExerciseRenderer
              key={`ind-${item.id}`}
              item={item}
              showHints
              testIdPrefix="independent"
            />
          ))}
        </section>
      )}

      {/* STEP 6: 5-ITEM MASTERY QUIZ */}
      {step === 'quiz' && (
        <section className="space-y-4">
          <div className="p-4 rounded-xl bg-teal-50 border border-teal-200 text-xs sm:text-sm text-teal-950 font-semibold">
            {t('lessons:quizIntro')}
          </div>

          {lesson.quiz.map((qItem, idx) => (
            <div key={`quiz-${quizAttemptKey}-${qItem.id}`} className="space-y-1.5">
              <span className="text-xs font-bold text-stone-500">
                {t('lessons:quizQuestionCounter', { current: idx + 1, total: lesson.quiz.length })}
              </span>
              <ExerciseRenderer
                item={qItem}
                showHints={false}
                testIdPrefix={`quiz-q${idx + 1}`}
                onResult={(right) => {
                  setQuizScores((prev) => ({ ...prev, [qItem.id]: right }));
                }}
              />
            </div>
          ))}

          {!quizFinalized && (
            <div className="flex justify-end">
              <button
                type="button"
                data-testid="submit-quiz-btn"
                disabled={answeredQuizCount < lesson.quiz.length}
                onClick={handleFinalizeQuiz}
                className="px-6 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 disabled:opacity-40 text-white text-sm font-bold min-h-[48px]"
              >
                {t('lessons:submitQuiz')}
              </button>
            </div>
          )}

          {quizFinalized && (
            <div
              data-testid="quiz-result-card"
              className={`rounded-2xl border p-6 space-y-4 ${
                quizOutcome.passed
                  ? 'bg-emerald-50 border-emerald-200 text-emerald-950'
                  : 'bg-amber-50 border-amber-300 text-amber-950'
              }`}
            >
              <div className="flex items-start gap-3">
                {quizOutcome.passed ? (
                  <CheckCircle2 className="w-6 h-6 text-emerald-700 shrink-0 mt-0.5" />
                ) : (
                  <AlertTriangle className="w-6 h-6 text-amber-700 shrink-0 mt-0.5" />
                )}
                <div className="space-y-1">
                  <h3 className="text-lg font-bold">
                    {quizOutcome.passed
                      ? t('lessons:quizPassedTitle')
                      : t('lessons:quizNeedsRemediationTitle')}
                  </h3>
                  <p className="text-sm">
                    {quizOutcome.passed
                      ? t('lessons:quizPassedBody', {
                          correct: quizCorrectCount,
                          total: lesson.quiz.length,
                          pct: quizOutcome.scorePct,
                        })
                      : t('lessons:quizNeedsRemediationBody', {
                          correct: quizCorrectCount,
                          total: lesson.quiz.length,
                          pct: quizOutcome.scorePct,
                        })}
                  </p>
                </div>
              </div>

              {quizOutcome.needsRemediation && (
                <div
                  data-testid="remediation-box"
                  className="bg-white border border-amber-200 rounded-xl p-4 space-y-2 text-stone-900"
                >
                  <h4 className="text-sm font-bold flex items-center gap-1.5 text-amber-950">
                    <Sparkles className="w-4 h-4 text-amber-700" />
                    <span>{resolveLocalized(lesson.remediation.title, lang, missingLabel)}</span>
                  </h4>
                  <p className="text-xs sm:text-sm text-stone-700">
                    {resolveLocalized(lesson.remediation.explanation, lang, missingLabel)}
                  </p>
                  <div className="p-3 rounded-lg bg-stone-50 border border-stone-200 text-xs">
                    <span className="font-bold me-1.5">{t('lessons:remediationExampleLabel')}:</span>
                    <span>{resolveLocalized(lesson.remediation.example, lang, missingLabel)}</span>
                  </div>
                </div>
              )}

              <div className="flex flex-wrap items-center gap-3">
                {quizOutcome.needsRemediation && (
                  <button
                    type="button"
                    data-testid="retry-quiz-btn"
                    onClick={handleRetryQuiz}
                    className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-amber-900 hover:bg-amber-950 text-white text-xs font-bold min-h-[44px]"
                  >
                    <RotateCcw className="w-4 h-4" />
                    <span>{t('lessons:retryQuiz')}</span>
                  </button>
                )}

                {quizOutcome.passed && nextLesson && (
                  <button
                    type="button"
                    data-testid="next-lesson-btn"
                    onClick={() => navigate(`/lesson/${nextLesson.id}`)}
                    className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-xs font-bold min-h-[44px]"
                  >
                    <span>{t('lessons:nextLessonBtn')}</span>
                    <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
                  </button>
                )}

                <Link
                  to={`/curriculum/${lesson.subject}`}
                  className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-white border border-stone-300 text-stone-800 text-xs font-bold min-h-[44px]"
                >
                  <span>{t('lessons:backToCurriculum')}</span>
                </Link>
              </div>
            </div>
          )}
        </section>
      )}

      {/* Required "When to get professional help" box for Health & Safety lessons */}
      {lesson.helpBox && (
        <aside
          data-testid="lesson-help-box"
          className="rounded-2xl bg-rose-50 border border-rose-200 p-5 space-y-2 text-rose-950"
        >
          <h3 className="text-sm font-bold flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-rose-700 shrink-0" />
            <span>{resolveLocalized(lesson.helpBox.title, lang, missingLabel)}</span>
          </h3>
          <p className="text-xs sm:text-sm leading-relaxed">
            {resolveLocalized(lesson.helpBox.body, lang, missingLabel)}
          </p>
          <p className="text-xs font-bold text-rose-900">
            {resolveLocalized(lesson.helpBox.referral, lang, missingLabel)}
          </p>
        </aside>
      )}

      {/* Footer Prev / Next Step controls */}
      <footer className="flex items-center justify-between gap-3 pt-2 border-t border-stone-200">
        <button
          type="button"
          disabled={stepIndex <= 0}
          onClick={() => setStep(STEPS[stepIndex - 1])}
          className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl border border-stone-300 bg-white hover:bg-stone-50 disabled:opacity-40 text-stone-800 text-xs font-bold min-h-[44px]"
        >
          <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
          <span>{t('common:back')}</span>
        </button>

        {stepIndex < STEPS.length - 1 && (
          <button
            type="button"
            data-testid="lesson-next-step-btn"
            onClick={() => setStep(STEPS[stepIndex + 1])}
            className="inline-flex items-center gap-1.5 px-5 py-2.5 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-xs font-bold min-h-[44px]"
          >
            <span>{t('common:next')}</span>
            <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
          </button>
        )}
      </footer>
    </div>
  );
};
