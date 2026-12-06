import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { computePerSubjectPlacement, type PlacementResult } from '../services/spacedReview';
import type { LocalizedString } from '../schemas/lessonSchema';
import { resolveLocalized } from '../schemas/lessonSchema';
import { ArrowLeft, ArrowRight, CheckCircle2, Compass } from 'lucide-react';

interface PlacementQuestion {
  id: string;
  subject: 'languages' | 'math';
  prompt: LocalizedString;
  options: { id: string; label: LocalizedString }[];
  answer: string;
}

const PLACEMENT_QUESTIONS: PlacementQuestion[] = [
  {
    id: 'pl-lang-1',
    subject: 'languages',
    prompt: {
      en: 'Which Urdu letter makes the "b" sound (ب)?',
      ur: 'کون سا حرف "ب" کی آواز دیتا ہے؟',
      sd: 'ڪهڙو اکر "ب" جو آواز ڏئي ٿو؟',
    },
    options: [
      { id: 'a', label: { en: 'ب', ur: 'ب', sd: 'ب' } },
      { id: 'b', label: { en: 'س', ur: 'س', sd: 'س' } },
      { id: 'c', label: { en: 'م', ur: 'م', sd: 'م' } },
    ],
    answer: 'a',
  },
  {
    id: 'pl-lang-2',
    subject: 'languages',
    prompt: {
      en: 'Which Sindhi word means "water"?',
      ur: 'سندھی میں "پانی" کو کیا کہتے ہیں؟',
      sd: 'سنڌي ۾ "پاڻي" جو صحيح لفظ ڪهڙو آهي؟',
    },
    options: [
      { id: 'a', label: { en: 'پاڻي', ur: 'پاڻي', sd: 'پاڻي' } },
      { id: 'b', label: { en: 'ڪتاب', ur: 'ڪتاب', sd: 'ڪتاب' } },
      { id: 'c', label: { en: 'گھر', ur: 'گھر', sd: 'گھر' } },
    ],
    answer: 'a',
  },
  {
    id: 'pl-lang-3',
    subject: 'languages',
    prompt: {
      en: 'Read the short sign: "OPEN 9 AM". What does it mean?',
      ur: 'مختصر بورڈ پڑھیں: "OPEN 9 AM"۔ اس کا کیا مطلب ہے؟',
      sd: 'مختصر بورڊ پڙهو: "OPEN 9 AM". هن جو ڇا مطلب آهي؟',
    },
    options: [
      {
        id: 'a',
        label: {
          en: 'The place opens at 9 in the morning',
          ur: 'یہ جگہ صبح ۹ بجے کھلتی ہے',
          sd: 'هي جاءِ صبح ۹ وڳي کلي ٿي',
        },
      },
      {
        id: 'b',
        label: {
          en: 'Closed all day',
          ur: 'سارا دن بند ہے',
          sd: 'سڄو ڏينهن بند آهي',
        },
      },
    ],
    answer: 'a',
  },
  {
    id: 'pl-lang-4',
    subject: 'languages',
    prompt: {
      en: 'Which sentence is complete and clear?',
      ur: 'کون سا جملہ مکمل اور واضح ہے؟',
      sd: 'ڪهڙو جملو مڪمل ۽ صاف آهي؟',
    },
    options: [
      {
        id: 'a',
        label: {
          en: 'The shop sells fresh milk.',
          ur: 'دکان پر تازہ دودھ ملتا ہے۔',
          sd: 'دڪان تي تازو کير ملي ٿو.',
        },
      },
      {
        id: 'b',
        label: {
          en: 'Fresh milk shop',
          ur: 'تازہ دودھ دکان',
          sd: 'تازو کير دڪان',
        },
      },
    ],
    answer: 'a',
  },
  {
    id: 'pl-math-1',
    subject: 'math',
    prompt: {
      en: 'What is 8 + 7?',
      ur: '۸ + ۷ کتنا ہوتا ہے؟',
      sd: '۸ + ۷ ڪيترا ٿيندا؟',
    },
    options: [
      { id: 'a', label: { en: '14', ur: '14', sd: '14' } },
      { id: 'b', label: { en: '15', ur: '15', sd: '15' } },
      { id: 'c', label: { en: '16', ur: '16', sd: '16' } },
    ],
    answer: 'b',
  },
  {
    id: 'pl-math-2',
    subject: 'math',
    prompt: {
      en: 'What is 6 × 7?',
      ur: '۶ × ۷ کتنا ہوتا ہے؟',
      sd: '۶ × ۷ ڪيترا ٿيندا؟',
    },
    options: [
      { id: 'a', label: { en: '36', ur: '36', sd: '36' } },
      { id: 'b', label: { en: '42', ur: '42', sd: '42' } },
      { id: 'c', label: { en: '48', ur: '48', sd: '48' } },
    ],
    answer: 'b',
  },
  {
    id: 'pl-math-3',
    subject: 'math',
    prompt: {
      en: 'Half (1/2) of 40 kg of grain is:',
      ur: '۴۰ کلو اناج کا آدھا (1/2) کتنا ہے؟',
      sd: '۴۰ ڪلو اناج جو اڌ (1/2) ڪيترو آهي؟',
    },
    options: [
      { id: 'a', label: { en: '10 kg', ur: '10 kg', sd: '10 kg' } },
      { id: 'b', label: { en: '20 kg', ur: '20 kg', sd: '20 kg' } },
      { id: 'c', label: { en: '30 kg', ur: '30 kg', sd: '30 kg' } },
    ],
    answer: 'b',
  },
  {
    id: 'pl-math-4',
    subject: 'math',
    prompt: {
      en: 'What is 10% of 500?',
      ur: '۵۰۰ کا ۱۰ فیصد کتنا ہوتا ہے؟',
      sd: '۵۰۰ جو ۱۰ سيڪڙو ڪيترو ٿيندو؟',
    },
    options: [
      { id: 'a', label: { en: '25', ur: '25', sd: '25' } },
      { id: 'b', label: { en: '50', ur: '50', sd: '50' } },
      { id: 'c', label: { en: '100', ur: '100', sd: '100' } },
    ],
    answer: 'b',
  },
];

export const PlacementQuizScreen: React.FC = () => {
  const { t } = useTranslation(['lessons', 'common']);
  const { lang } = useLanguage();
  const { activeProfile, updateActiveProfile } = useAuth();
  const missingLabel = t('common:notYetTranslated');

  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [result, setResult] = useState<PlacementResult | null>(null);

  const langQs = PLACEMENT_QUESTIONS.filter((q) => q.subject === 'languages');
  const mathQs = PLACEMENT_QUESTIONS.filter((q) => q.subject === 'math');

  const allAnswered = Object.keys(answers).length === PLACEMENT_QUESTIONS.length;

  const handleSubmit = () => {
    const langCorrect = langQs.filter((q) => answers[q.id] === q.answer).length;
    const mathCorrect = mathQs.filter((q) => answers[q.id] === q.answer).length;
    const placement = computePerSubjectPlacement(langCorrect, mathCorrect);
    setResult(placement);

    if (activeProfile) {
      updateActiveProfile({
        subjectLevels: {
          ...(activeProfile.subjectLevels ?? {}),
          languages: placement.languages,
          math: placement.math,
        },
      });
    }
  };

  const renderSection = (title: string, questions: PlacementQuestion[]) => (
    <section className="space-y-3">
      <h2 className="text-base sm:text-lg font-bold text-stone-900">{title}</h2>
      {questions.map((q) => (
        <div
          key={q.id}
          data-testid={`placement-q-${q.id}`}
          className="bg-white border border-stone-200 rounded-2xl p-5 space-y-3"
        >
          <p className="text-sm font-bold text-stone-900">
            {resolveLocalized(q.prompt, lang, missingLabel)}
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
            {q.options.map((opt) => {
              const active = answers[q.id] === opt.id;
              return (
                <button
                  key={opt.id}
                  type="button"
                  data-testid={`placement-opt-${q.id}-${opt.id}`}
                  aria-pressed={active}
                  onClick={() => setAnswers((prev) => ({ ...prev, [q.id]: opt.id }))}
                  className={`p-3 rounded-xl border-2 text-start text-xs sm:text-sm font-semibold min-h-[48px] transition-colors ${
                    active
                      ? 'border-teal-800 bg-teal-50 text-teal-950'
                      : 'border-stone-200 bg-white hover:border-stone-400 text-stone-800'
                  }`}
                >
                  {resolveLocalized(opt.label, lang, missingLabel)}
                </button>
              );
            })}
          </div>
        </div>
      ))}
    </section>
  );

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
        <h1 data-testid="placement-heading" className="text-2xl font-bold text-stone-950 flex items-center gap-2">
          <Compass className="w-5 h-5 text-teal-800" />
          <span>{t('lessons:placementHeading')}</span>
        </h1>
        <p className="text-sm text-stone-600">{t('lessons:placementIntro')}</p>
      </header>

      {!result ? (
        <>
          {renderSection(t('lessons:placementSectionLang'), langQs)}
          {renderSection(t('lessons:placementSectionMath'), mathQs)}
          <div className="flex justify-end pt-2">
            <button
              type="button"
              data-testid="placement-submit-btn"
              disabled={!allAnswered}
              onClick={handleSubmit}
              className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 disabled:opacity-40 text-white text-sm font-bold min-h-[48px]"
            >
              <span>{t('lessons:placementSubmit')}</span>
              <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
            </button>
          </div>
        </>
      ) : (
        <section
          data-testid="placement-result-card"
          className="bg-emerald-50 border border-emerald-200 rounded-2xl p-6 space-y-4 text-emerald-950"
        >
          <div className="flex items-start gap-3">
            <CheckCircle2 className="w-6 h-6 text-emerald-700 shrink-0 mt-0.5" />
            <div className="space-y-1">
              <h2 className="text-lg font-bold">{t('lessons:placementResultTitle')}</h2>
              <p className="text-sm">
                {t('lessons:placementResultBody', {
                  langLevel: result.languages,
                  mathLevel: result.math,
                })}
              </p>
            </div>
          </div>
          <Link
            to="/lessons"
            data-testid="placement-go-curriculum-btn"
            className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-xs font-bold min-h-[44px]"
          >
            <span>{t('lessons:goToLearningPath')}</span>
            <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
          </Link>
        </section>
      )}
    </div>
  );
};
