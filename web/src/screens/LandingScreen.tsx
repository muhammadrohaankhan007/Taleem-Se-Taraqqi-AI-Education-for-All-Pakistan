import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import siteData from '../content/site.json';
import geoData from '../data/geo/districts.json';
import { Card, Notice, Table, Tabs, Chip } from '../components/ui';
import { ArrowRight } from 'lucide-react';

interface Props {
  onOpenLimits: () => void;
}

const SUBJECT_ROWS = [
  { id: 'languages', nameKey: 'lessons:subjectLanguages', descKey: 'landing:e1SubjLangDesc', range: 'L0–L1' },
  { id: 'math', nameKey: 'lessons:subjectMath', descKey: 'landing:e1SubjMathDesc', range: 'L1–L3' },
  { id: 'science', nameKey: 'lessons:subjectScience', descKey: 'landing:e1SubjSciDesc', range: 'L1–L2' },
  { id: 'agriculture', nameKey: 'lessons:subjectAgriculture', descKey: 'landing:e1SubjAgriDesc', range: 'L1–L2' },
  { id: 'health', nameKey: 'lessons:subjectHealth', descKey: 'landing:e1SubjHealthDesc', range: 'L1–L2' },
  { id: 'enterprise', nameKey: 'lessons:subjectEnterprise', descKey: 'landing:e1SubjEntDesc', range: 'L2–L3' },
] as const;

export const LandingScreen: React.FC<Props> = ({ onOpenLimits }) => {
  const { t } = useTranslation(['landing', 'lessons', 'common']);
  const { lang, formatNumber } = useLanguage();

  const tierAPreviews = geoData.tierAPreviews;
  const defaultId =
    tierAPreviews.find((d) => d.id === 'rahim-yar-khan')?.id ?? tierAPreviews[0].id;
  const [selectedDistrictId, setSelectedDistrictId] = useState<string>(defaultId);
  const selectedDistrict =
    tierAPreviews.find((d) => d.id === selectedDistrictId) ?? tierAPreviews[0];

  const sourceMeta =
    geoData.sources[selectedDistrict.census2023.source_id as keyof typeof geoData.sources];

  const districtRows = [
    {
      id: 'population',
      metric: t('landing:previewFact1'),
      value: formatNumber(selectedDistrict.census2023.population),
      testId: 'preview-fact-population',
    },
    {
      id: 'area',
      metric: t('landing:previewFact2'),
      value: formatNumber(selectedDistrict.census2023.areaSqKm),
      testId: 'preview-fact-area',
    },
    {
      id: 'urban',
      metric: t('landing:previewFact3'),
      value: `${formatNumber(selectedDistrict.census2023.urbanPct)}%`,
      testId: 'preview-fact-urban',
    },
  ];

  return (
    <div className="bg-surface text-ink">
      {/* HERO — 12-col desktop split with real product preview screenshot */}
      <section className="border-b border-border py-12 md:py-20">
        <div className="container-page grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-center">
          <div className="lg:col-span-6 space-y-6 text-start">
            <h1 data-testid="landing-heading" className="type-display text-ink">
              {t('landing:e1HeroHeadline')}
            </h1>
            <p className="type-lead text-ink-muted max-w-xl">
              {t('landing:e1HeroSubhead')}
            </p>
            <div className="flex flex-wrap items-center gap-4 pt-2">
              <Link
                to="/auth"
                data-testid="cta-start-journey"
                className="inline-flex items-center justify-center gap-2 min-h-[48px] px-6 py-3 rounded-control bg-brand-700 hover:bg-brand-800 text-ink-inverse type-small font-semibold transition-colors duration-150"
              >
                <span>{t('landing:e1CtaStart')}</span>
                <ArrowRight strokeWidth={1.75} className="w-4 h-4 rtl:-scale-x-100" />
              </Link>
              <a
                href="#how-it-works"
                className="inline-flex items-center min-h-[48px] px-2 type-small font-semibold text-brand-600 hover:text-brand-800 underline underline-offset-4"
              >
                {t('landing:e1CtaHow')}
              </a>
            </div>
          </div>

          <figure className="lg:col-span-6 space-y-2">
            <div className="rounded-card border border-border bg-surface-raised overflow-hidden">
              <img
                src="/previews/district-hub-en.png"
                alt={t('landing:e1PreviewAlt')}
                loading="eager"
                className="w-full h-auto block object-cover object-top max-h-[420px]"
              />
            </div>
            <figcaption className="type-caption text-ink-muted text-start">
              {t('landing:e1PreviewCaption')}
            </figcaption>
          </figure>
        </div>
      </section>

      {/* OFFICIAL DATA SOURCE STRIP (plain text, zero logos) */}
      <div className="border-b border-border bg-surface-subtle py-4">
        <div className="container-page">
          <p className="type-caption font-medium text-ink-muted">
            {t('landing:e1SourceStrip')}
          </p>
        </div>
      </div>

      {/* SECTION 1 — HOW IT WORKS (3 numbered steps) */}
      <section id="how-it-works" className="border-b border-border py-12 md:py-20">
        <div className="container-page space-y-8">
          <h2 className="type-h2 text-ink">{t('landing:howHeading')}</h2>
          <ol className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {[
              { n: '1', title: t('landing:e1How1Title'), body: t('landing:e1How1Body') },
              { n: '2', title: t('landing:e1How2Title'), body: t('landing:e1How2Body') },
              { n: '3', title: t('landing:e1How3Title'), body: t('landing:e1How3Body') },
            ].map((step) => (
              <li key={step.n}>
                <Card className="h-full space-y-3">
                  <span className="inline-flex items-center justify-center w-8 h-8 rounded-full bg-brand-100 border border-brand-200 text-brand-800 type-small font-semibold tabular-nums">
                    {step.n}
                  </span>
                  <h3 className="type-h3 text-ink">{step.title}</h3>
                  <p className="type-small text-ink-muted">{step.body}</p>
                </Card>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* SECTION 2 — WHAT YOU CAN LEARN (6 flat subject rows) */}
      <section className="border-b border-border py-12 md:py-20">
        <div className="container-page space-y-8">
          <h2 className="type-h2 text-ink">{t('landing:e1SubjectsHeading')}</h2>
          <div className="border border-border rounded-card bg-surface-raised divide-y divide-border">
            {SUBJECT_ROWS.map((subj) => (
              <div
                key={subj.id}
                className="p-5 sm:p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
              >
                <div className="space-y-1 max-w-2xl">
                  <h3 className="type-h3 text-ink">{t(subj.nameKey)}</h3>
                  <p className="type-small text-ink-muted">{t(subj.descKey)}</p>
                </div>
                <div className="shrink-0">
                  <Chip tone="brand">{subj.range}</Chip>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* SECTION 3 — YOUR DISTRICT, IN NUMBERS (cited Table) */}
      <section className="border-b border-border py-12 md:py-20">
        <div className="container-page space-y-6">
          <div className="space-y-2 max-w-2xl">
            <h2 className="type-h2 text-ink">{t('landing:e1DistrictHeading')}</h2>
            <p className="type-small text-ink-muted">{t('landing:previewSubtitle')}</p>
          </div>

          <Tabs
            ariaLabel={t('landing:e1DistrictHeading')}
            activeId={selectedDistrict.id}
            onChange={setSelectedDistrictId}
            items={tierAPreviews.map((d) => ({
              id: d.id,
              label: d.name[lang],
              testId: `preview-district-${d.id}`,
            }))}
          />

          <Table
            columns={[
              {
                key: 'metric',
                header: t('landing:e1DistrictColMetric'),
                render: (row) => row.metric,
              },
              {
                key: 'value',
                header: t('landing:e1DistrictColValue'),
                numeric: true,
                render: (row) => <span data-testid={row.testId}>{row.value}</span>,
              },
            ]}
            rows={districtRows}
            rowKey={(r) => r.id}
            sourceCaption={
              <>
                <strong className="me-1">{t('landing:previewSourceLabel')}:</strong>
                <bdi dir="ltr">
                  {sourceMeta?.title} ({selectedDistrict.census2023.source_ref}) ·{' '}
                  {selectedDistrict.census2023.year} · {selectedDistrict.census2023.retrieved_on}
                </bdi>
              </>
            }
          />
        </div>
      </section>

      {/* SECTION 4 — HONEST ABOUT WHAT IS READY */}
      <section className="border-b border-border py-12 md:py-16">
        <div className="container-page space-y-4">
          <h2 className="type-h2 text-ink">{t('landing:e1HonestHeading')}</h2>
          <Notice tone="draft" testId="ai-draft-banner">
            <div className="space-y-3">
              <p>{t('landing:e1HonestBody')}</p>
              <button
                type="button"
                onClick={onOpenLimits}
                className="text-brand-600 hover:text-brand-800 font-semibold underline underline-offset-4 min-h-[44px] inline-flex items-center cursor-pointer"
              >
                {t('landing:limitsLinkLabel')}
              </button>
            </div>
          </Notice>
        </div>
      </section>

      {/* FOOTER */}
      <footer className="py-10">
        <div className="container-page space-y-2 type-caption text-ink-muted">
          <p className="font-semibold text-ink">{t('common:appName')}</p>
          <p>
            {siteData.project.team} · {siteData.pilotPlan[lang]}
          </p>
        </div>
      </footer>
    </div>
  );
};
