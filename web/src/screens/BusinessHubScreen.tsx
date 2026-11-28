import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { loadDistrictProfile } from '../services/districtLoader';
import { getLessonSummariesBySubject } from '../services/lessonLoader';
import { resolveLocalized } from '../schemas/lessonSchema';
import type { DistrictProfile } from '../schemas/districtSchema';
import {
  calculateProfitLoss,
  calculateBreakEven,
  calculateMonthlyBudget,
  convertWeight,
  convertArea,
  WEIGHT_TO_KG,
  AREA_TO_ACRE,
  type WeightUnit,
  type AreaUnit,
} from '../services/businessSimulators';
import {
  ArrowLeft,
  ArrowRight,
  Briefcase,
  Calculator,
  Wheat,
  AlertCircle,
  BookOpen,
} from 'lucide-react';

type SimTab = 'profit' | 'breakeven' | 'budget' | 'units';

export const BusinessHubScreen: React.FC = () => {
  const { t } = useTranslation(['business', 'lessons', 'common']);
  const { activeProfile } = useAuth();
  const { lang, formatNumber } = useLanguage();
  const missingLabel = t('common:notYetTranslated');

  const districtId = activeProfile?.districtId ?? null;
  const [district, setDistrict] = useState<DistrictProfile | null>(null);
  const [simTab, setSimTab] = useState<SimTab>('profit');

  // Profit & Loss inputs (user-typed, blank/0 default — zero invented prices)
  const [unitCost, setUnitCost] = useState('0');
  const [qty, setQty] = useState('0');
  const [sellPrice, setSellPrice] = useState('0');
  const [extraCosts, setExtraCosts] = useState('0');

  // Break-Even inputs
  const [fixedCosts, setFixedCosts] = useState('0');
  const [varCost, setVarCost] = useState('0');
  const [bePrice, setBePrice] = useState('0');

  // Monthly Budget inputs
  const [monthlyIncome, setMonthlyIncome] = useState('0');
  const [essentials, setEssentials] = useState('0');
  const [otherExp, setOtherExp] = useState('0');
  const [savingsGoal, setSavingsGoal] = useState('0');

  // Unit Converter inputs
  const [weightAmt, setWeightAmt] = useState('1');
  const [weightFrom, setWeightFrom] = useState<WeightUnit>('maund');
  const [weightTo, setWeightTo] = useState<WeightUnit>('kg');
  const [areaAmt, setAreaAmt] = useState('1');
  const [areaFrom, setAreaFrom] = useState<AreaUnit>('acre');
  const [areaTo, setAreaTo] = useState<AreaUnit>('kanal');

  useEffect(() => {
    let active = true;
    async function load() {
      const d = districtId ? await loadDistrictProfile(districtId) : null;
      if (active) setDistrict(d);
    }
    void load();
    return () => {
      active = false;
    };
  }, [districtId]);

  const topCrops = district?.derived.top_crops_by_area.slice(0, 5) ?? [];
  const topLivestock =
    district?.facts
      .filter((f) => f.category === 'livestock' && f.value !== null && f.value > 0)
      .sort((a, b) => (b.value ?? 0) - (a.value ?? 0))
      .slice(0, 4) ?? [];

  const businessLessons = getLessonSummariesBySubject('enterprise');

  const plResult = calculateProfitLoss(
    Number(unitCost),
    Number(qty),
    Number(sellPrice),
    Number(extraCosts),
  );
  const beResult = calculateBreakEven(Number(fixedCosts), Number(varCost), Number(bePrice));
  const budgetResult = calculateMonthlyBudget(
    Number(monthlyIncome),
    Number(essentials),
    Number(otherExp),
    Number(savingsGoal),
  );
  const weightConverted = convertWeight(Number(weightAmt), weightFrom, weightTo);
  const areaConverted = convertArea(Number(areaAmt), areaFrom, areaTo);

  return (
    <div className="max-w-5xl mx-auto px-4 py-6 sm:py-8 space-y-6">
      <Link
        to="/home"
        className="inline-flex items-center gap-1.5 text-xs font-bold text-stone-600 hover:text-teal-900 min-h-[44px]"
      >
        <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
        <span>{t('common:navHome')}</span>
      </Link>

      {/* Header */}
      <header className="bg-white border border-stone-200 rounded-2xl p-6 space-y-2">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h1
            data-testid="business-heading"
            className="text-2xl font-bold text-stone-950 flex items-center gap-2"
          >
            <Briefcase className="w-5 h-5 text-teal-800" />
            <span>{t('business:title')}</span>
          </h1>
          <span className="px-2.5 py-1 rounded-full bg-amber-50 border border-amber-200 text-amber-900 text-[11px] font-bold">
            {t('common:aiDraftBadge')}
          </span>
        </div>
        <p className="text-sm text-stone-600">{t('business:phaseDNotice')}</p>
      </header>

      {/* 1. DISTRICT OPPORTUNITY FINDER */}
      <section
        data-testid="opportunity-finder"
        className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4"
      >
        <h2 className="text-lg font-bold text-stone-950 flex items-center gap-2">
          <Wheat className="w-5 h-5 text-teal-800" />
          <span>
            {t('business:opportunityHeading')}
            {district ? ` — ${district.name[lang]}` : ''}
          </span>
        </h2>

        <p
          data-testid="opportunity-disclaimer"
          className="text-xs font-bold text-amber-950 bg-amber-50 border border-amber-200 rounded-xl p-3.5 flex items-start gap-2"
        >
          <AlertCircle className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
          <span>{t('business:opportunityDisclaimer')}</span>
        </p>

        <p className="text-xs text-stone-500">{t('business:opportunityFormula')}</p>

        {topCrops.length > 0 || topLivestock.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 rounded-xl bg-stone-50 border border-stone-200 space-y-2">
              <h3 className="text-xs font-bold text-stone-700">
                {t('business:opportunityCropsLabel')}
              </h3>
              {topCrops.length > 0 ? (
                <ul className="space-y-1.5 text-xs">
                  {topCrops.map((c) => (
                    <li
                      key={c.crop_key}
                      className="flex items-center justify-between bg-white px-3 py-2 rounded-lg border border-stone-200"
                    >
                      <span className="font-bold text-stone-900">{c.label[lang]}</span>
                      <span className="font-mono text-teal-900">
                        {formatNumber(c.area_acres)} ac
                      </span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-xs text-stone-500">{t('common:dataPending')}</p>
              )}
            </div>

            <div className="p-4 rounded-xl bg-stone-50 border border-stone-200 space-y-2">
              <h3 className="text-xs font-bold text-stone-700">
                {t('business:opportunityLivestockLabel')}
              </h3>
              {topLivestock.length > 0 ? (
                <ul className="space-y-1.5 text-xs">
                  {topLivestock.map((l) => (
                    <li
                      key={l.id}
                      className="flex items-center justify-between bg-white px-3 py-2 rounded-lg border border-stone-200"
                    >
                      <span className="font-bold text-stone-900">{l.label[lang]}</span>
                      <span className="font-mono text-teal-900">
                        {formatNumber(l.value ?? 0)} {l.unit}
                      </span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-xs text-stone-500">{t('common:dataPending')}</p>
              )}
            </div>
          </div>
        ) : (
          <p className="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-xl p-4">
            {t('business:opportunityPending')}
          </p>
        )}

        {/* Honest AMIS market prices block */}
        <div className="p-4 rounded-xl bg-stone-50 border border-stone-200 space-y-1">
          <h3 className="text-xs font-bold text-stone-800">{t('business:marketPricesHeading')}</h3>
          <p data-testid="market-prices-pending" className="text-xs text-stone-600">
            {t('business:marketPricesPending')}
          </p>
        </div>
      </section>

      {/* 2. PRACTICE SIMULATORS */}
      <section
        data-testid="business-simulators"
        className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4"
      >
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-bold text-stone-950 flex items-center gap-2">
            <Calculator className="w-5 h-5 text-teal-800" />
            <span>{t('business:simulatorsHeading')}</span>
          </h2>
          <span
            data-testid="simulators-honesty-banner"
            className="px-3 py-1 rounded-full bg-teal-50 border border-teal-200 text-teal-950 text-xs font-bold"
          >
            {t('business:simulatorsBanner')}
          </span>
        </div>

        <div className="flex flex-wrap gap-2">
          {(
            [
              { id: 'profit', key: 'simTabProfit' },
              { id: 'breakeven', key: 'simTabBreakEven' },
              { id: 'budget', key: 'simTabBudget' },
              { id: 'units', key: 'simTabUnits' },
            ] as const
          ).map((tab) => (
            <button
              key={tab.id}
              type="button"
              data-testid={`sim-tab-${tab.id}`}
              onClick={() => setSimTab(tab.id)}
              className={`px-4 py-2.5 rounded-xl text-xs font-bold min-h-[44px] border-2 ${
                simTab === tab.id
                  ? 'border-teal-900 bg-teal-900 text-white'
                  : 'border-stone-200 bg-stone-50 text-stone-800 hover:border-teal-700'
              }`}
            >
              {t(`business:${tab.key}`)}
            </button>
          ))}
        </div>

        {/* PROFIT & LOSS */}
        {simTab === 'profit' && (
          <div className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
              <label className="block space-y-1 text-xs font-bold text-stone-700">
                <span>{t('business:inputUnitCost')}</span>
                <input
                  type="number"
                  min="0"
                  step="any"
                  data-testid="sim-pl-cost"
                  value={unitCost}
                  onChange={(e) => setUnitCost(e.target.value)}
                  className="w-full min-h-[44px] px-3 rounded-xl border border-stone-300 text-sm font-mono"
                />
              </label>
              <label className="block space-y-1 text-xs font-bold text-stone-700">
                <span>{t('business:inputQuantity')}</span>
                <input
                  type="number"
                  min="0"
                  step="any"
                  data-testid="sim-pl-qty"
                  value={qty}
                  onChange={(e) => setQty(e.target.value)}
                  className="w-full min-h-[44px] px-3 rounded-xl border border-stone-300 text-sm font-mono"
                />
              </label>
              <label className="block space-y-1 text-xs font-bold text-stone-700">
                <span>{t('business:inputSellingPrice')}</span>
                <input
                  type="number"
                  min="0"
                  step="any"
                  data-testid="sim-pl-price"
                  value={sellPrice}
                  onChange={(e) => setSellPrice(e.target.value)}
                  className="w-full min-h-[44px] px-3 rounded-xl border border-stone-300 text-sm font-mono"
                />
              </label>
              <label className="block space-y-1 text-xs font-bold text-stone-700">
                <span>{t('business:inputExtraCosts')}</span>
                <input
                  type="number"
                  min="0"
                  step="any"
                  data-testid="sim-pl-extra"
                  value={extraCosts}
                  onChange={(e) => setExtraCosts(e.target.value)}
                  className="w-full min-h-[44px] px-3 rounded-xl border border-stone-300 text-sm font-mono"
                />
              </label>
            </div>
            {plResult.valid ? (
              <div
                data-testid="sim-pl-result"
                className="grid grid-cols-1 sm:grid-cols-4 gap-3 p-4 rounded-xl bg-stone-50 border border-stone-200 text-xs"
              >
                <div>
                  <span className="text-stone-500 block">{t('business:resultTotalCost')}</span>
                  <strong className="text-base font-mono text-stone-900">
                    {formatNumber(plResult.totalCost)}
                  </strong>
                </div>
                <div>
                  <span className="text-stone-500 block">{t('business:resultTotalRevenue')}</span>
                  <strong className="text-base font-mono text-stone-900">
                    {formatNumber(plResult.totalRevenue)}
                  </strong>
                </div>
                <div>
                  <span className="text-stone-500 block">{t('business:resultNetProfit')}</span>
                  <strong
                    className={`text-base font-mono ${
                      plResult.netProfit < 0 ? 'text-rose-700' : 'text-emerald-800'
                    }`}
                  >
                    {formatNumber(plResult.netProfit)}
                  </strong>
                </div>
                <div>
                  <span className="text-stone-500 block">{t('business:resultMargin')}</span>
                  <strong className="text-base font-mono text-stone-900">
                    {plResult.marginPct !== null ? `${plResult.marginPct}%` : '—'}
                  </strong>
                </div>
              </div>
            ) : (
              <p className="text-xs font-bold text-rose-700">{t('business:invalidNumbers')}</p>
            )}
          </div>
        )}

        {/* BREAK-EVEN */}
        {simTab === 'breakeven' && (
          <div className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <label className="block space-y-1 text-xs font-bold text-stone-700">
                <span>{t('business:inputFixedCosts')}</span>
                <input
                  type="number"
                  min="0"
                  step="any"
                  data-testid="sim-be-fixed"
                  value={fixedCosts}
                  onChange={(e) => setFixedCosts(e.target.value)}
                  className="w-full min-h-[44px] px-3 rounded-xl border border-stone-300 text-sm font-mono"
                />
              </label>
              <label className="block space-y-1 text-xs font-bold text-stone-700">
                <span>{t('business:inputVarCost')}</span>
                <input
                  type="number"
                  min="0"
                  step="any"
                  data-testid="sim-be-var"
                  value={varCost}
                  onChange={(e) => setVarCost(e.target.value)}
                  className="w-full min-h-[44px] px-3 rounded-xl border border-stone-300 text-sm font-mono"
                />
              </label>
              <label className="block space-y-1 text-xs font-bold text-stone-700">
                <span>{t('business:inputSellingPrice')}</span>
                <input
                  type="number"
                  min="0"
                  step="any"
                  data-testid="sim-be-price"
                  value={bePrice}
                  onChange={(e) => setBePrice(e.target.value)}
                  className="w-full min-h-[44px] px-3 rounded-xl border border-stone-300 text-sm font-mono"
                />
              </label>
            </div>
            {beResult.valid ? (
              beResult.achievable ? (
                <div
                  data-testid="sim-be-result"
                  className="grid grid-cols-1 sm:grid-cols-3 gap-3 p-4 rounded-xl bg-stone-50 border border-stone-200 text-xs"
                >
                  <div>
                    <span className="text-stone-500 block">{t('business:resultContribution')}</span>
                    <strong className="text-base font-mono">
                      {formatNumber(beResult.contributionPerUnit)}
                    </strong>
                  </div>
                  <div>
                    <span className="text-stone-500 block">{t('business:resultBreakEvenUnits')}</span>
                    <strong className="text-base font-mono text-teal-900">
                      {formatNumber(beResult.breakEvenUnits ?? 0)}
                    </strong>
                  </div>
                  <div>
                    <span className="text-stone-500 block">
                      {t('business:resultBreakEvenRevenue')}
                    </span>
                    <strong className="text-base font-mono">
                      {formatNumber(beResult.breakEvenRevenue ?? 0)}
                    </strong>
                  </div>
                </div>
              ) : (
                <p className="text-xs font-semibold text-amber-900 bg-amber-50 border border-amber-200 rounded-xl p-3">
                  {t('business:resultNotAchievable')}
                </p>
              )
            ) : (
              <p className="text-xs font-bold text-rose-700">{t('business:invalidNumbers')}</p>
            )}
          </div>
        )}

        {/* MONTHLY BUDGET */}
        {simTab === 'budget' && (
          <div className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
              <label className="block space-y-1 text-xs font-bold text-stone-700">
                <span>{t('business:inputMonthlyIncome')}</span>
                <input
                  type="number"
                  min="0"
                  step="any"
                  value={monthlyIncome}
                  onChange={(e) => setMonthlyIncome(e.target.value)}
                  className="w-full min-h-[44px] px-3 rounded-xl border border-stone-300 text-sm font-mono"
                />
              </label>
              <label className="block space-y-1 text-xs font-bold text-stone-700">
                <span>{t('business:inputEssentials')}</span>
                <input
                  type="number"
                  min="0"
                  step="any"
                  value={essentials}
                  onChange={(e) => setEssentials(e.target.value)}
                  className="w-full min-h-[44px] px-3 rounded-xl border border-stone-300 text-sm font-mono"
                />
              </label>
              <label className="block space-y-1 text-xs font-bold text-stone-700">
                <span>{t('business:inputOtherExpenses')}</span>
                <input
                  type="number"
                  min="0"
                  step="any"
                  value={otherExp}
                  onChange={(e) => setOtherExp(e.target.value)}
                  className="w-full min-h-[44px] px-3 rounded-xl border border-stone-300 text-sm font-mono"
                />
              </label>
              <label className="block space-y-1 text-xs font-bold text-stone-700">
                <span>{t('business:inputSavingsGoal')}</span>
                <input
                  type="number"
                  min="0"
                  step="any"
                  value={savingsGoal}
                  onChange={(e) => setSavingsGoal(e.target.value)}
                  className="w-full min-h-[44px] px-3 rounded-xl border border-stone-300 text-sm font-mono"
                />
              </label>
            </div>
            {budgetResult.valid ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 p-4 rounded-xl bg-stone-50 border border-stone-200 text-xs">
                <div>
                  <span className="text-stone-500 block">{t('business:resultMonthlyNet')}</span>
                  <strong
                    className={`text-base font-mono ${
                      budgetResult.monthlyNet < 0 ? 'text-rose-700' : 'text-emerald-800'
                    }`}
                  >
                    {formatNumber(budgetResult.monthlyNet)}
                  </strong>
                </div>
                <div>
                  <span className="text-stone-500 block">{t('business:resultMonthsToGoal')}</span>
                  <strong className="text-base font-mono text-teal-900">
                    {budgetResult.monthsToGoal !== null
                      ? formatNumber(budgetResult.monthsToGoal)
                      : t('business:resultGoalUnreachable')}
                  </strong>
                </div>
              </div>
            ) : (
              <p className="text-xs font-bold text-rose-700">{t('business:invalidNumbers')}</p>
            )}
          </div>
        )}

        {/* LOCAL UNIT CONVERTER */}
        {simTab === 'units' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 rounded-xl bg-stone-50 border border-stone-200 space-y-3">
              <h3 className="text-xs font-bold text-stone-800">
                {t('business:unitWeightHeading')}
              </h3>
              <div className="grid grid-cols-3 gap-2">
                <input
                  type="number"
                  min="0"
                  step="any"
                  aria-label={t('business:unitAmount')}
                  value={weightAmt}
                  onChange={(e) => setWeightAmt(e.target.value)}
                  className="min-h-[44px] px-2.5 rounded-lg border border-stone-300 bg-white text-sm font-mono"
                />
                <select
                  aria-label={t('business:unitFrom')}
                  value={weightFrom}
                  onChange={(e) => setWeightFrom(e.target.value as WeightUnit)}
                  className="min-h-[44px] px-2 rounded-lg border border-stone-300 bg-white text-xs font-bold"
                >
                  <option value="maund">maund</option>
                  <option value="kg">kg</option>
                  <option value="seer">seer</option>
                </select>
                <select
                  aria-label={t('business:unitTo')}
                  value={weightTo}
                  onChange={(e) => setWeightTo(e.target.value as WeightUnit)}
                  className="min-h-[44px] px-2 rounded-lg border border-stone-300 bg-white text-xs font-bold"
                >
                  <option value="kg">kg</option>
                  <option value="maund">maund</option>
                  <option value="seer">seer</option>
                </select>
              </div>
              <p data-testid="sim-unit-weight-result" className="text-sm font-bold text-teal-950">
                {t('business:unitResult')}:{' '}
                {weightConverted !== null ? formatNumber(weightConverted) : '—'} {weightTo}
              </p>
              <p className="text-[11px] text-stone-500">
                {WEIGHT_TO_KG[weightFrom].citation}
                {WEIGHT_TO_KG[weightFrom].verifyLocally && (
                  <span className="ms-1.5 px-1.5 py-0.5 rounded bg-amber-100 text-amber-900 font-bold">
                    {t('business:verifyLocallyBadge')}
                  </span>
                )}
              </p>
            </div>

            <div className="p-4 rounded-xl bg-stone-50 border border-stone-200 space-y-3">
              <h3 className="text-xs font-bold text-stone-800">{t('business:unitAreaHeading')}</h3>
              <div className="grid grid-cols-3 gap-2">
                <input
                  type="number"
                  min="0"
                  step="any"
                  aria-label={t('business:unitAmount')}
                  value={areaAmt}
                  onChange={(e) => setAreaAmt(e.target.value)}
                  className="min-h-[44px] px-2.5 rounded-lg border border-stone-300 bg-white text-sm font-mono"
                />
                <select
                  aria-label={t('business:unitFrom')}
                  value={areaFrom}
                  onChange={(e) => setAreaFrom(e.target.value as AreaUnit)}
                  className="min-h-[44px] px-2 rounded-lg border border-stone-300 bg-white text-xs font-bold"
                >
                  <option value="acre">acre</option>
                  <option value="kanal">kanal</option>
                  <option value="marla">marla</option>
                  <option value="hectare">hectare</option>
                </select>
                <select
                  aria-label={t('business:unitTo')}
                  value={areaTo}
                  onChange={(e) => setAreaTo(e.target.value as AreaUnit)}
                  className="min-h-[44px] px-2 rounded-lg border border-stone-300 bg-white text-xs font-bold"
                >
                  <option value="kanal">kanal</option>
                  <option value="marla">marla</option>
                  <option value="acre">acre</option>
                  <option value="hectare">hectare</option>
                </select>
              </div>
              <p data-testid="sim-unit-area-result" className="text-sm font-bold text-teal-950">
                {t('business:unitResult')}:{' '}
                {areaConverted !== null ? formatNumber(areaConverted) : '—'} {areaTo}
              </p>
              <p className="text-[11px] text-stone-500">
                {AREA_TO_ACRE[areaFrom].citation}
                {AREA_TO_ACRE[areaFrom].verifyLocally && (
                  <span className="ms-1.5 px-1.5 py-0.5 rounded bg-amber-100 text-amber-900 font-bold">
                    {t('business:verifyLocallyBadge')}
                  </span>
                )}
              </p>
            </div>
          </div>
        )}
      </section>

      {/* 3. BUSINESS BASICS LESSONS */}
      <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-bold text-stone-950 flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-teal-800" />
            <span>{t('business:lessonsHeading')}</span>
          </h2>
          <Link
            to="/curriculum/enterprise"
            className="inline-flex items-center gap-1.5 text-xs font-bold text-teal-900 hover:underline min-h-[40px]"
          >
            <span>{t('business:openAllBusinessLessons')}</span>
            <ArrowRight className="w-3.5 h-3.5 rtl:-scale-x-100" />
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {businessLessons.map((lesson) => (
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
    </div>
  );
};
