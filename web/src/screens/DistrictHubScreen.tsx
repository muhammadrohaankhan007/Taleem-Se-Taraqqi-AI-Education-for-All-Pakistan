import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import {
  loadDistrictProfile,
  loadProvinceProfile,
  saveDataCorrectionFeedback,
} from '../services/districtLoader';
import type { DistrictProfile, ProvinceProfile } from '../schemas/districtSchema';
import sourcesData from '../data/sources.json';
import { ArrowLeft, MapPin, Wheat, Flag, Database, CheckCircle2 } from 'lucide-react';

export const DistrictHubScreen: React.FC = () => {
  const { t } = useTranslation(['district', 'landing', 'common']);
  const { activeProfile } = useAuth();
  const { lang, formatNumber } = useLanguage();

  const [loadedKey, setLoadedKey] = useState<string>('');
  const [district, setDistrict] = useState<DistrictProfile | null>(null);
  const [province, setProvince] = useState<ProvinceProfile | null>(null);

  const [showReportForm, setShowReportForm] = useState(false);
  const [reportText, setReportText] = useState('');
  const [reportSaved, setReportSaved] = useState(false);

  const districtId = activeProfile?.districtId ?? null;
  const provinceId = activeProfile?.provinceId ?? null;
  const currentKey = `${provinceId ?? ''}:${districtId ?? ''}`;
  const loading = loadedKey !== currentKey;

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      districtId ? loadDistrictProfile(districtId) : Promise.resolve(null),
      provinceId ? loadProvinceProfile(provinceId) : Promise.resolve(null),
    ]).then(([d, p]) => {
      if (cancelled) return;
      setDistrict(d);
      setProvince(p);
      setLoadedKey(currentKey);
    });
    return () => {
      cancelled = true;
    };
  }, [districtId, provinceId, currentKey]);

  const sourceTitle = (sourceId: string): string => {
    const found = sourcesData.sources.find((s) => s.source_id === sourceId);
    return found ? found.title : sourceId;
  };

  const seasonLabel = (season: string): string => {
    if (season === 'kharif') return t('district:seasonKharif');
    if (season === 'rabi') return t('district:seasonRabi');
    return t('district:seasonAnnual');
  };

  const handleReportSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!reportText.trim()) return;
    saveDataCorrectionFeedback({
      districtId: districtId || 'none',
      provinceId: provinceId || 'none',
      note: reportText.trim(),
    });
    setReportText('');
    setReportSaved(true);
    setShowReportForm(false);
  };

  const demoFacts = district?.facts.filter((f) => f.category === 'demographics') ?? [];
  const livestockFacts = district?.facts.filter((f) => f.category === 'livestock') ?? [];
  const cropAreaFacts =
    district?.facts.filter(
      (f) => (f.category === 'crops' || f.category === 'fruits_vegetables') && f.id.endsWith('.area'),
    ) ?? [];
  const cropProdByKey = new Map(
    (district?.facts ?? [])
      .filter(
        (f) =>
          (f.category === 'crops' || f.category === 'fruits_vegetables') &&
          f.id.endsWith('.production'),
      )
      .map((f) => [f.id.replace(/\.production$/, ''), f]),
  );

  const needsProvincialFallback =
    !district || cropAreaFacts.length === 0 || livestockFacts.length === 0;

  return (
    <div className="max-w-5xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link
          to="/home"
          className="inline-flex items-center gap-1.5 text-xs font-bold text-stone-600 hover:text-teal-900 min-h-[44px]"
        >
          <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
          <span>{t('common:navHome')}</span>
        </Link>

        {district && (
          <span
            data-testid="district-freshness-bar"
            className="text-xs font-semibold text-teal-900 bg-teal-50 border border-teal-200 px-3 py-1.5 rounded-full inline-flex items-center gap-1.5"
          >
            <Database className="w-3.5 h-3.5" />
            <span>{t('district:freshnessBar', { date: district.retrieved_on })}</span>
          </span>
        )}
      </div>

      {/* Header */}
      <div className="bg-white border border-stone-200 rounded-2xl p-6 space-y-2">
        <h1
          data-testid="district-hub-heading"
          className="text-2xl font-bold text-stone-950 flex items-center gap-2"
        >
          <MapPin className="w-5 h-5 text-teal-800 shrink-0" />
          <span>
            {t('district:title')}
            {district ? ` — ${district.name[lang]}` : province ? ` — ${province.name[lang]}` : ''}
          </span>
        </h1>
        <p className="text-xs text-stone-600">{t('district:phaseBNotice')}</p>
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-stone-500">{t('common:loading')}</div>
      ) : (
        <>
          {/* SECTION A: Verified Demographics (Census 2023) */}
          <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
            <h2
              data-testid="section-demographics-heading"
              className="text-base font-bold text-stone-950"
            >
              {t('district:demographicsHeading')}
            </h2>

            {demoFacts.length > 0 ? (
              <>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  {demoFacts.map((fact) => (
                    <div
                      key={fact.id}
                      data-testid={`fact-${fact.id}`}
                      className="p-4 rounded-xl bg-stone-50 border border-stone-200"
                    >
                      <span className="text-xs font-semibold text-stone-600 block">
                        {fact.label[lang]}
                      </span>
                      <span className="text-2xl font-bold text-stone-950 mt-1 block tabular-nums">
                        {fact.value !== null ? formatNumber(fact.value) : t('common:dataPending')}
                        {fact.unit === '%' ? '%' : ''}
                      </span>
                    </div>
                  ))}
                </div>
                <p className="text-xs text-stone-500 leading-relaxed">
                  <strong className="me-1">{t('landing:previewSourceLabel')}:</strong>
                  <bdi dir="ltr">
                    {sourceTitle(demoFacts[0].source_id)} ({demoFacts[0].source_ref}) ·{' '}
                    {demoFacts[0].year} · {demoFacts[0].retrieved_on}
                  </bdi>
                </p>
              </>
            ) : (
              <p className="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-xl p-4">
                <strong>{t('common:dataPending')}:</strong> {t('district:tierBanner')}
              </p>
            )}
          </section>

          {/* SECTION B: Crops & Fruits (MNFSR CAP 2024-25) */}
          <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
            <h2
              data-testid="section-crops-heading"
              className="text-base font-bold text-stone-950 flex items-center gap-2"
            >
              <Wheat className="w-4 h-4 text-teal-800" />
              <span>{t('district:cropsHeading')}</span>
            </h2>

            {district && district.derived.top_crops_by_area.length > 0 && (
              <div className="p-4 rounded-xl bg-teal-50/70 border border-teal-200 space-y-2">
                <h3 className="text-xs font-bold text-teal-950">
                  {t('district:topCropsHeading')}
                </h3>
                <div className="flex flex-wrap gap-2">
                  {district.derived.top_crops_by_area.map((tc) => (
                    <span
                      key={tc.crop_key}
                      className="px-3 py-1 rounded-full bg-white border border-teal-200 text-xs font-semibold text-teal-950"
                    >
                      {tc.label[lang]} ({formatNumber(tc.area_acres)})
                    </span>
                  ))}
                </div>
              </div>
            )}

            {cropAreaFacts.length > 0 ? (
              <div className="overflow-x-auto">
                <table className="w-full text-xs sm:text-sm text-start border-collapse">
                  <thead>
                    <tr className="border-b border-stone-200 text-stone-600">
                      <th className="py-2.5 pe-3 text-start font-bold">{t('district:cropColName')}</th>
                      <th className="py-2.5 pe-3 text-start font-bold">{t('district:cropColSeason')}</th>
                      <th className="py-2.5 pe-3 text-end font-bold">{t('district:cropColArea')}</th>
                      <th className="py-2.5 pe-3 text-end font-bold">{t('district:cropColProd')}</th>
                      <th className="py-2.5 text-start font-bold">{t('district:cropColSource')}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-stone-100">
                    {cropAreaFacts.map((af) => {
                      const pf = cropProdByKey.get(af.id.replace(/\.area$/, ''));
                      return (
                        <tr key={af.id}>
                          <td className="py-2.5 pe-3 font-semibold text-stone-900">
                            {af.label[lang]}
                          </td>
                          <td className="py-2.5 pe-3 text-stone-600">{seasonLabel(af.season)}</td>
                          <td className="py-2.5 pe-3 text-end font-mono tabular-nums text-stone-900">
                            {af.value !== null ? formatNumber(af.value) : t('common:dataPending')}
                          </td>
                          <td className="py-2.5 pe-3 text-end font-mono tabular-nums text-stone-900">
                            {pf && pf.value !== null
                              ? `${formatNumber(pf.value)} ${pf.unit}`
                              : t('common:dataPending')}
                          </td>
                          <td className="py-2.5 text-xs text-stone-500">
                            {af.source_ref} ({af.year})
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
                <p className="text-xs text-stone-500 mt-3 leading-relaxed">
                  <strong className="me-1">{t('landing:previewSourceLabel')}:</strong>
                  <bdi dir="ltr">
                    {sourceTitle(cropAreaFacts[0].source_id)} ({cropAreaFacts[0].source_ref}) ·{' '}
                    {cropAreaFacts[0].year} · {cropAreaFacts[0].retrieved_on}
                  </bdi>
                </p>
              </div>
            ) : (
              <p className="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-xl p-4">
                <strong>{t('common:dataPending')}:</strong> {t('district:noDistrictCropData')}
              </p>
            )}
          </section>

          {/* SECTION C: Livestock Holdings (PBS Ag Census 2024-25) */}
          <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
            <h2
              data-testid="section-livestock-heading"
              className="text-base font-bold text-stone-950"
            >
              {t('district:livestockHeading')}
            </h2>

            {livestockFacts.length > 0 ? (
              <>
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
                  {livestockFacts.map((lf) => (
                    <div
                      key={lf.id}
                      className="p-3.5 rounded-xl bg-stone-50 border border-stone-200"
                    >
                      <span className="text-xs font-semibold text-stone-600 block">
                        {lf.label[lang]}
                      </span>
                      <span className="text-lg font-bold text-stone-950 mt-1 block">
                        {lf.value !== null ? formatNumber(lf.value) : t('common:dataPending')}
                      </span>
                    </div>
                  ))}
                </div>
                <p className="text-xs text-stone-500 leading-relaxed">
                  <strong className="me-1">{t('landing:previewSourceLabel')}:</strong>
                  <bdi dir="ltr">
                    {sourceTitle(livestockFacts[0].source_id)} ({livestockFacts[0].source_ref}) ·{' '}
                    {livestockFacts[0].year} · {livestockFacts[0].retrieved_on}
                  </bdi>
                </p>
              </>
            ) : (
              <p className="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-xl p-4">
                <strong>{t('common:dataPending')}:</strong> {t('district:noDistrictLivestockData')}
              </p>
            )}
          </section>

          {/* SECTION D: Market Rates (AMIS) & Local Trades */}
          <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-2">
            <h2 className="text-base font-bold text-stone-950">{t('district:marketsHeading')}</h2>
            <p className="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-xl p-4">
              <strong>{t('common:dataPending')}:</strong> {t('district:marketsPending')}
            </p>
          </section>

          {/* SECTION E: Provincial Context Fallback */}
          {needsProvincialFallback && province && province.facts.length > 0 && (
            <section className="bg-stone-50/70 border border-stone-300 rounded-2xl p-6 space-y-4">
              <div className="space-y-1">
                <h2 className="text-base font-bold text-stone-950">
                  {t('district:provincialSectionHeading')} — {province.name[lang]}
                </h2>
                <p className="text-xs text-stone-700 font-medium">{t('district:tierBanner')}</p>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                {province.facts.slice(0, 6).map((pf) => (
                  <div key={pf.id} className="p-3.5 rounded-xl bg-white border border-stone-200">
                    <span className="text-xs font-semibold text-stone-600 block">
                      {pf.label[lang]}
                    </span>
                    <span className="text-lg font-bold text-stone-950 mt-1 block tabular-nums">
                      {pf.value !== null ? formatNumber(pf.value) : t('common:dataPending')}
                    </span>
                    <span className="text-[11px] text-stone-500 block mt-0.5">
                      {pf.source_ref} ({pf.year})
                    </span>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* SECTION F: Report Wrong Data */}
          <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <button
                type="button"
                data-testid="report-wrong-data-btn"
                onClick={() => setShowReportForm((v) => !v)}
                className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-stone-100 hover:bg-stone-200 text-stone-800 text-xs font-bold min-h-[44px]"
              >
                <Flag className="w-4 h-4 text-amber-700" />
                <span>{t('district:reportWrongData')}</span>
              </button>

              {reportSaved && (
                <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-teal-800">
                  <CheckCircle2 className="w-4 h-4" />
                  <span>{t('district:reportSaved')}</span>
                </span>
              )}
            </div>

            {showReportForm && (
              <form onSubmit={handleReportSubmit} className="space-y-3 pt-2">
                <label
                  htmlFor="district-report-textarea"
                  className="block text-xs font-semibold text-stone-700"
                >
                  {t('district:reportPrompt')}
                </label>
                <textarea
                  id="district-report-textarea"
                  rows={3}
                  value={reportText}
                  onChange={(e) => setReportText(e.target.value)}
                  className="w-full p-3 rounded-xl border border-stone-300 text-sm focus:outline-none focus:ring-2 focus:ring-teal-700"
                />
                <button
                  type="submit"
                  className="px-5 py-2.5 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-xs font-bold min-h-[44px]"
                >
                  {t('district:reportSubmit')}
                </button>
              </form>
            )}
          </section>
        </>
      )}
    </div>
  );
};
