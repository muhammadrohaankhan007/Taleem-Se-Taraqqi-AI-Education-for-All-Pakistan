import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import { resolveLocalized, type ExerciseItem } from '../schemas/lessonSchema';
import { VoiceGuideBar } from './VoiceGuideBar';
import { useVoiceGuide } from '../hooks/useVoiceGuide';
import type { GuidanceKey } from '../data/voiceGuidance';
import {
  CheckCircle2,
  XCircle,
  Lightbulb,
  ArrowUp,
  ArrowDown,
  RotateCcw,
} from 'lucide-react';

interface ExerciseRendererProps {
  item: ExerciseItem;
  showHints?: boolean;
  onResult?: (isCorrect: boolean) => void;
  testIdPrefix?: string;
}

export const ExerciseRenderer: React.FC<ExerciseRendererProps> = ({
  item,
  showHints = true,
  onResult,
  testIdPrefix = 'exercise',
}) => {
  const { t } = useTranslation(['lessons', 'common']);
  const { lang } = useLanguage();
  const { speakGuidance, autoGuide, muted } = useVoiceGuide();
  const missingLabel = t('common:notYetTranslated');

  const [revealedHints, setRevealedHints] = useState(0);
  const [submitted, setSubmitted] = useState(false);
  const [isCorrect, setIsCorrect] = useState(false);

  const activeGuidanceKey: GuidanceKey = submitted
    ? 'exercise.feedback_guide'
    : revealedHints > 0
    ? 'exercise.hint_guide'
    : 'exercise.start_guide';

  // State per exercise type
  const [selectedOption, setSelectedOption] = useState<string>('');
  const [numericValue, setNumericValue] = useState<string>('');
  const [orderIds, setOrderIds] = useState<string[]>(() =>
    item.type === 'ordering' ? item.items.map((i) => i.id) : [],
  );
  const [selectedLeftId, setSelectedLeftId] = useState<string | null>(null);
  const [matchedPairs, setMatchedPairs] = useState<Record<string, string>>({});
  const [sortedBuckets, setSortedBuckets] = useState<Record<string, string>>({});

  const promptText = resolveLocalized(item.prompt, lang, missingLabel);

  const canCheck = (): boolean => {
    switch (item.type) {
      case 'multiple_choice':
        return selectedOption.length > 0;
      case 'numeric':
        return numericValue.trim().length > 0 && !Number.isNaN(Number(numericValue.trim()));
      case 'ordering':
        return orderIds.length === item.items.length;
      case 'matching':
        return Object.keys(matchedPairs).length === item.pairs.length;
      case 'drag_to_sort':
        return Object.keys(sortedBuckets).length === item.cards.length;
    }
  };

  const evaluate = (): boolean => {
    switch (item.type) {
      case 'multiple_choice':
        return selectedOption === item.answer;
      case 'numeric': {
        const parsed = Number(numericValue.trim());
        if (Number.isNaN(parsed)) return false;
        return Math.abs(parsed - item.answer) <= item.tolerance;
      }
      case 'ordering':
        return (
          orderIds.length === item.correctOrder.length &&
          orderIds.every((id, idx) => id === item.correctOrder[idx])
        );
      case 'matching':
        return item.pairs.every((p) => matchedPairs[p.id] === p.id);
      case 'drag_to_sort':
        return item.cards.every((c) => sortedBuckets[c.id] === c.bucketId);
    }
  };

  const handleCheck = () => {
    const right = evaluate();
    setIsCorrect(right);
    setSubmitted(true);
    onResult?.(right);
    if (autoGuide && !muted) {
      const explanation = resolveLocalized(
        right ? item.explanationRight : item.explanationWrong,
        lang,
        missingLabel,
      );
      void speakGuidance('exercise.feedback_guide', explanation);
    }
  };

  const handleReset = () => {
    setSubmitted(false);
    setIsCorrect(false);
    setSelectedOption('');
    setNumericValue('');
    setSelectedLeftId(null);
    setMatchedPairs({});
    setSortedBuckets({});
    if (item.type === 'ordering') {
      setOrderIds(item.items.map((i) => i.id));
    }
  };

  const moveOrderItem = (index: number, delta: -1 | 1) => {
    const target = index + delta;
    if (target < 0 || target >= orderIds.length) return;
    setOrderIds((prev) => {
      const next = [...prev];
      const temp = next[index];
      next[index] = next[target];
      next[target] = temp;
      return next;
    });
  };

  return (
    <div
      data-testid={`${testIdPrefix}-${item.id}`}
      className="bg-white border border-stone-200 rounded-2xl p-5 space-y-4"
    >
      <p className="text-sm sm:text-base font-bold text-stone-900 leading-relaxed">{promptText}</p>
      <VoiceGuideBar
        guidanceKey={activeGuidanceKey}
        compact
        testId={`${testIdPrefix}-${item.id}-guide`}
      />

      {/* MULTIPLE CHOICE */}
      {item.type === 'multiple_choice' && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
          {item.options.map((opt) => {
            const active = selectedOption === opt.id;
            return (
              <button
                key={opt.id}
                type="button"
                disabled={submitted}
                data-testid={`${testIdPrefix}-opt-${opt.id}`}
                aria-pressed={active}
                onClick={() => setSelectedOption(opt.id)}
                className={`p-3.5 rounded-xl border-2 text-start text-sm font-semibold min-h-[48px] transition-colors ${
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
      )}

      {/* NUMERIC */}
      {item.type === 'numeric' && (
        <div className="flex flex-wrap items-center gap-3">
          <input
            type="number"
            inputMode="decimal"
            step="any"
            disabled={submitted}
            data-testid={`${testIdPrefix}-numeric-input`}
            value={numericValue}
            onChange={(e) => setNumericValue(e.target.value)}
            placeholder={t('lessons:numericPlaceholder')}
            className="w-48 min-h-[48px] px-3.5 py-2 rounded-xl border border-stone-300 text-sm font-bold text-stone-900 focus:outline-none focus:ring-2 focus:ring-teal-700"
          />
          {item.unitLabel && (
            <span className="text-xs font-bold text-stone-600">
              {resolveLocalized(item.unitLabel, lang, missingLabel)}
            </span>
          )}
        </div>
      )}

      {/* ORDERING */}
      {item.type === 'ordering' && (
        <div className="space-y-2">
          {orderIds.map((id, idx) => {
            const found = item.items.find((x) => x.id === id);
            if (!found) return null;
            return (
              <div
                key={id}
                className="flex items-center justify-between gap-2 p-3 rounded-xl border border-stone-200 bg-stone-50"
              >
                <span className="text-sm font-bold text-stone-900">
                  {idx + 1}. {resolveLocalized(found.label, lang, missingLabel)}
                </span>
                <div className="flex items-center gap-1.5">
                  <button
                    type="button"
                    disabled={submitted || idx === 0}
                    aria-label={t('lessons:moveUp')}
                    onClick={() => moveOrderItem(idx, -1)}
                    className="w-10 h-10 rounded-lg border border-stone-300 bg-white hover:bg-stone-100 disabled:opacity-40 flex items-center justify-center"
                  >
                    <ArrowUp className="w-4 h-4 text-stone-700" />
                  </button>
                  <button
                    type="button"
                    disabled={submitted || idx === orderIds.length - 1}
                    aria-label={t('lessons:moveDown')}
                    onClick={() => moveOrderItem(idx, 1)}
                    className="w-10 h-10 rounded-lg border border-stone-300 bg-white hover:bg-stone-100 disabled:opacity-40 flex items-center justify-center"
                  >
                    <ArrowDown className="w-4 h-4 text-stone-700" />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* MATCHING */}
      {item.type === 'matching' && (
        <div className="space-y-3">
          <p className="text-xs text-stone-600">{t('lessons:matchingInstruction')}</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="space-y-2">
              {item.pairs.map((p) => {
                const isSel = selectedLeftId === p.id;
                const matchedRightId = matchedPairs[p.id];
                return (
                  <button
                    key={p.id}
                    type="button"
                    disabled={submitted}
                    onClick={() => setSelectedLeftId(p.id)}
                    className={`w-full p-3 rounded-xl border-2 text-start text-xs sm:text-sm font-semibold min-h-[48px] flex items-center justify-between gap-2 ${
                      isSel
                        ? 'border-teal-800 bg-teal-50 text-teal-950'
                        : matchedRightId
                        ? 'border-emerald-300 bg-emerald-50 text-emerald-950'
                        : 'border-stone-200 bg-white text-stone-800'
                    }`}
                  >
                    <span>{resolveLocalized(p.left, lang, missingLabel)}</span>
                    {matchedRightId && (
                      <span className="text-[11px] font-bold text-emerald-800">
                        {t('lessons:matchingMatched')}
                      </span>
                    )}
                  </button>
                );
              })}
            </div>
            <div className="space-y-2">
              {[...item.pairs].reverse().map((p) => {
                const alreadyUsed = Object.values(matchedPairs).includes(p.id);
                return (
                  <button
                    key={p.id}
                    type="button"
                    disabled={submitted || !selectedLeftId}
                    onClick={() => {
                      if (!selectedLeftId) return;
                      setMatchedPairs((prev) => ({ ...prev, [selectedLeftId]: p.id }));
                      setSelectedLeftId(null);
                    }}
                    className={`w-full p-3 rounded-xl border-2 text-start text-xs sm:text-sm font-semibold min-h-[48px] ${
                      alreadyUsed
                        ? 'border-emerald-300 bg-emerald-50 text-emerald-950'
                        : selectedLeftId
                        ? 'border-teal-300 bg-white hover:border-teal-700 text-stone-800'
                        : 'border-stone-200 bg-stone-50 text-stone-500'
                    }`}
                  >
                    {resolveLocalized(p.right, lang, missingLabel)}
                  </button>
                );
              })}
            </div>
          </div>
          {!submitted && Object.keys(matchedPairs).length > 0 && (
            <button
              type="button"
              onClick={() => {
                setMatchedPairs({});
                setSelectedLeftId(null);
              }}
              className="text-xs font-bold text-stone-600 hover:text-stone-900 underline"
            >
              {t('lessons:matchingClear')}
            </button>
          )}
        </div>
      )}

      {/* DRAG TO SORT (Accessible bucket assignment) */}
      {item.type === 'drag_to_sort' && (
        <div className="space-y-3">
          <p className="text-xs text-stone-600">{t('lessons:sortInstruction')}</p>
          <div className="space-y-2.5">
            {item.cards.map((card) => {
              const assigned = sortedBuckets[card.id];
              return (
                <div
                  key={card.id}
                  className="p-3 rounded-xl border border-stone-200 bg-stone-50 flex flex-wrap items-center justify-between gap-3"
                >
                  <span className="text-sm font-bold text-stone-900">
                    {resolveLocalized(card.label, lang, missingLabel)}
                  </span>
                  <div className="flex flex-wrap gap-2">
                    {item.buckets.map((bucket) => {
                      const active = assigned === bucket.id;
                      return (
                        <button
                          key={bucket.id}
                          type="button"
                          disabled={submitted}
                          onClick={() =>
                            setSortedBuckets((prev) => ({ ...prev, [card.id]: bucket.id }))
                          }
                          className={`px-3 py-2 rounded-lg border text-xs font-bold min-h-[40px] ${
                            active
                              ? 'border-teal-800 bg-teal-900 text-white'
                              : 'border-stone-300 bg-white text-stone-800 hover:border-teal-600'
                          }`}
                        >
                          {resolveLocalized(bucket.label, lang, missingLabel)}
                        </button>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* PROGRESSIVE HINTS */}
      {showHints && item.hints.length > 0 && (
        <div className="space-y-2 pt-1">
          <button
            type="button"
            data-testid={`${testIdPrefix}-hint-btn`}
            disabled={revealedHints >= item.hints.length}
            onClick={() => {
              const nextCount = Math.min(item.hints.length, revealedHints + 1);
              setRevealedHints(nextCount);
              if (autoGuide && !muted) {
                const hintText = resolveLocalized(item.hints[nextCount - 1], lang, missingLabel);
                void speakGuidance('exercise.hint_guide', hintText);
              }
            }}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-amber-300 bg-amber-50 hover:bg-amber-100 disabled:opacity-60 text-amber-950 text-xs font-bold min-h-[40px]"
          >
            <Lightbulb className="w-4 h-4 text-amber-700" />
            <span>
              {revealedHints >= item.hints.length
                ? t('lessons:allHintsShown')
                : t('lessons:showHint', { shown: revealedHints, total: item.hints.length })}
            </span>
          </button>

          {revealedHints > 0 && (
            <div className="space-y-1.5" data-testid={`${testIdPrefix}-hints-list`}>
              {item.hints.slice(0, revealedHints).map((hint, idx) => (
                <div
                  key={idx}
                  className="p-3 rounded-xl bg-amber-50/70 border border-amber-200 text-xs text-amber-950"
                >
                  <span className="font-bold me-1.5">
                    {t('lessons:hintLabel', { num: idx + 1 })}:
                  </span>
                  <span>{resolveLocalized(hint, lang, missingLabel)}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* ACTION & FEEDBACK */}
      <div className="flex flex-wrap items-center gap-3 pt-1">
        {!submitted ? (
          <button
            type="button"
            data-testid={`${testIdPrefix}-check-btn`}
            disabled={!canCheck()}
            onClick={handleCheck}
            className="px-5 py-2.5 rounded-xl bg-teal-900 hover:bg-teal-950 disabled:opacity-40 text-white text-xs font-bold min-h-[44px]"
          >
            {t('lessons:checkAnswer')}
          </button>
        ) : (
          <button
            type="button"
            onClick={handleReset}
            className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl border border-stone-300 bg-white hover:bg-stone-50 text-stone-800 text-xs font-bold min-h-[44px]"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>{t('lessons:tryAgain')}</span>
          </button>
        )}
      </div>

      {submitted && (
        <div
          role="status"
          data-testid={`${testIdPrefix}-feedback`}
          className={`p-4 rounded-xl border text-xs sm:text-sm space-y-1 ${
            isCorrect
              ? 'bg-emerald-50 border-emerald-200 text-emerald-950'
              : 'bg-rose-50 border-rose-200 text-rose-950'
          }`}
        >
          <p className="font-bold flex items-center gap-1.5">
            {isCorrect ? (
              <CheckCircle2 className="w-4 h-4 text-emerald-700" />
            ) : (
              <XCircle className="w-4 h-4 text-rose-700" />
            )}
            <span>{isCorrect ? t('lessons:feedbackCorrect') : t('lessons:feedbackIncorrect')}</span>
          </p>
          <p>
            {resolveLocalized(
              isCorrect ? item.explanationRight : item.explanationWrong,
              lang,
              missingLabel,
            )}
          </p>
        </div>
      )}
    </div>
  );
};
