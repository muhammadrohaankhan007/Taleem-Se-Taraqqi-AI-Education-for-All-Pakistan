import React, { useMemo, useRef, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import { useAuth } from '../context/AuthContext';
import { MAX_FAMILY_PROFILES, type LearnerRole } from '../services/accountStorage';
import type { Language } from '../types';
import geoData from '../data/geo/districts.json';
import {
  Button,
  Card,
  ChoiceRow,
  Input,
  Notice,
  SearchField,
  Select,
  Stepper,
} from '../components/ui';
import { VoiceGuideBar } from '../components/VoiceGuideBar';
import { AvatarBadge } from '../components/AvatarBadge';
import { AVATAR_OPTIONS, DEFAULT_AVATAR_ID } from '../components/avatarOptions';
import { ArrowLeft, ArrowRight, Check, HelpCircle, MapPin } from 'lucide-react';

const LIVELIHOOD_KEYS = [
  { id: 'crops', key: 'livelihoodCrops' as const },
  { id: 'orchards', key: 'livelihoodOrchards' as const },
  { id: 'livestock', key: 'livelihoodLivestock' as const },
  { id: 'shop', key: 'livelihoodShop' as const },
  { id: 'trades', key: 'livelihoodTrades' as const },
  { id: 'transport', key: 'livelihoodTransport' as const },
  { id: 'digital', key: 'livelihoodDigital' as const },
  { id: 'homemaker', key: 'livelihoodHomemaker' as const },
];

const STEPS = ['language', 'profile', 'area', 'livelihoods', 'placement'] as const;
type StepId = (typeof STEPS)[number];

export const OnboardingScreen: React.FC = () => {
  const { step: rawStep } = useParams<{ step: string }>();
  const step: StepId = STEPS.includes(rawStep as StepId) ? (rawStep as StepId) : 'language';
  const stepIndex = STEPS.indexOf(step);

  const { t } = useTranslation(['onboarding', 'common', 'errors']);
  const { lang, setLang } = useLanguage();
  const { accountData, activeProfile, createProfile, selectProfile, updateActiveProfile } = useAuth();
  const navigate = useNavigate();

  // Step 2: profile form
  const [name, setName] = useState('');
  const [role, setRole] = useState<LearnerRole>('child');
  const [avatar, setAvatar] = useState<string>(DEFAULT_AVATAR_ID);
  const [consentChecked, setConsentChecked] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  // Step 3: area selection
  const [provinceId, setProvinceId] = useState<string>(activeProfile?.provinceId ?? '');
  const [districtId, setDistrictId] = useState<string>(activeProfile?.districtId ?? '');
  const [districtQuery, setDistrictQuery] = useState('');
  const [highlightedIdx, setHighlightedIdx] = useState<number>(-1);
  const [tehsil, setTehsil] = useState<string>(activeProfile?.tehsil ?? '');
  const [showHelp, setShowHelp] = useState(false);
  const optionRefs = useRef<Record<string, HTMLButtonElement | null>>({});

  // Step 4: livelihoods
  const [selectedLivelihoods, setSelectedLivelihoods] = useState<string[]>(
    activeProfile?.livelihoods ?? [],
  );

  const selectedProvince = useMemo(
    () => geoData.provinces.find((p) => p.id === provinceId) ?? null,
    [provinceId],
  );

  const filteredDistricts = useMemo(() => {
    if (!provinceId) return [];
    const q = districtQuery.trim().toLowerCase();
    return geoData.districts.filter((d) => {
      if (d.provinceId !== provinceId) return false;
      if (!q) return true;
      return (
        d.name.en.toLowerCase().includes(q) ||
        d.name.ur.includes(q) ||
        d.name.sd.includes(q)
      );
    });
  }, [provinceId, districtQuery]);

  const selectedDistrict = useMemo(
    () => geoData.districts.find((d) => d.id === districtId) ?? null,
    [districtId],
  );

  const stepperIndex = stepIndex <= 1 ? 0 : stepIndex === 2 ? 1 : 2;
  const stepperItems = [
    { id: 'lang', label: t('onboarding:langTitle') },
    { id: 'area', label: t('onboarding:areaTitle') },
    { id: 'goals', label: t('onboarding:livelihoodTitle') },
  ];

  const goStep = (next: StepId) => {
    setFormError(null);
    navigate(`/onboarding/${next}`);
  };

  const handleLanguageSelect = (code: Language) => {
    setLang(code);
    if (activeProfile) {
      updateActiveProfile({ language: code });
    }
  };

  const handleProfileSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) {
      setFormError(t('errors:required'));
      return;
    }
    if (role === 'child' && !consentChecked) {
      setFormError(t('errors:consentRequired'));
      return;
    }
    const created = createProfile({
      name: name.trim(),
      role,
      avatar,
      language: lang,
      guardianConsentGiven: role === 'child' ? consentChecked : true,
    });
    if (!created) {
      setFormError(t('onboarding:maxProfilesReached'));
      return;
    }
    setName('');
    goStep('area');
  };

  const handleSelectDistrict = (id: string, idx: number) => {
    setDistrictId(id);
    setHighlightedIdx(idx);
    setFormError(null);
  };

  const handleDistrictKeyDown = (e: React.KeyboardEvent) => {
    if (filteredDistricts.length === 0) return;
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      const nextIdx =
        highlightedIdx < filteredDistricts.length - 1 ? highlightedIdx + 1 : 0;
      setHighlightedIdx(nextIdx);
      const target = filteredDistricts[nextIdx];
      if (target) {
        optionRefs.current[target.id]?.scrollIntoView({ block: 'nearest' });
      }
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      const prevIdx =
        highlightedIdx > 0 ? highlightedIdx - 1 : filteredDistricts.length - 1;
      setHighlightedIdx(prevIdx);
      const target = filteredDistricts[prevIdx];
      if (target) {
        optionRefs.current[target.id]?.scrollIntoView({ block: 'nearest' });
      }
    } else if (e.key === 'Enter') {
      const idxToPick =
        highlightedIdx >= 0 && highlightedIdx < filteredDistricts.length ? highlightedIdx : 0;
      const target = filteredDistricts[idxToPick];
      if (target) {
        e.preventDefault();
        handleSelectDistrict(target.id, idxToPick);
      }
    }
  };

  const handleAreaContinue = () => {
    if (!provinceId) {
      setFormError(t('errors:selectProvinceDistrict'));
      return;
    }
    if (selectedProvince?.districtListComplete && !districtId) {
      setFormError(t('errors:selectProvinceDistrict'));
      return;
    }
    updateActiveProfile({
      provinceId,
      districtId: selectedProvince?.districtListComplete ? districtId : null,
      tehsil: tehsil.trim(),
    });
    goStep('livelihoods');
  };

  const toggleLivelihood = (id: string) => {
    setFormError(null);
    setSelectedLivelihoods((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id],
    );
  };

  const handleLivelihoodsContinue = () => {
    if (selectedLivelihoods.length === 0) {
      setFormError(t('onboarding:livelihoodSelectAtLeastOne'));
      return;
    }
    updateActiveProfile({ livelihoods: selectedLivelihoods });
    goStep('placement');
  };

  const handleFinish = () => {
    updateActiveProfile({ onboardingComplete: true });
    navigate('/home', { replace: true });
  };

  return (
    <div className="container-reading py-8 sm:py-10 space-y-6">
      {/* Stepper Header */}
      <div className="space-y-3">
        <div className="flex items-center justify-between gap-2 type-caption text-ink-muted">
          <span className="font-semibold">
            {t('onboarding:stepIndicator', {
              current: stepIndex + 1,
              total: STEPS.length,
            })}
          </span>
          {stepIndex > 0 && (
            <button
              type="button"
              onClick={() => goStep(STEPS[stepIndex - 1])}
              className="inline-flex items-center gap-1 text-brand-600 hover:text-brand-800 font-semibold min-h-[44px] cursor-pointer"
            >
              <ArrowLeft strokeWidth={1.75} className="w-4 h-4 rtl:rotate-180" />
              <span>{t('common:back')}</span>
            </button>
          )}
        </div>
        <Stepper steps={stepperItems} currentIndex={stepperIndex} />
      </div>

      <Card className="space-y-6">
        {/* STEP 1: LANGUAGE */}
        {step === 'language' && (
          <div className="space-y-6">
            <div className="space-y-1">
              <h1 data-testid="onboarding-heading" className="type-h2 text-ink">
                {t('onboarding:langTitle')}
              </h1>
              <p className="type-small text-ink-muted">{t('onboarding:langSubtitle')}</p>
            </div>

            <div className="space-y-2.5">
              {(
                [
                  { code: 'ur', key: 'langNativeUr', font: 'font-urdu-naskh' },
                  { code: 'sd', key: 'langNativeSd', font: 'font-sindhi' },
                  { code: 'en', key: 'langNativeEn', font: 'font-sans' },
                ] as const
              ).map((item) => {
                const active = lang === item.code;
                return (
                  <button
                    key={item.code}
                    type="button"
                    data-testid={`onboarding-lang-${item.code}`}
                    aria-pressed={active}
                    onClick={() => handleLanguageSelect(item.code)}
                    className={`w-full min-h-[56px] px-4 py-3 rounded-control border flex items-center justify-between transition-colors duration-150 cursor-pointer ${item.font} ${active
                      ? 'border-brand-700 bg-brand-100 text-ink font-semibold'
                      : 'border-border bg-surface-raised hover:border-border-strong text-ink'
                      }`}
                  >
                    <span>{t(`common:${item.key}`)}</span>
                    {active && <Check strokeWidth={2.25} className="w-5 h-5 text-brand-700" />}
                  </button>
                );
              })}
            </div>

            <div className="flex justify-end pt-2">
              <Button
                variant="primary"
                data-testid="onboarding-next-btn"
                onClick={() => goStep('profile')}
              >
                <span>{t('common:continue')}</span>
                <ArrowRight strokeWidth={1.75} className="w-4 h-4 rtl:-scale-x-100" />
              </Button>
            </div>
          </div>
        )}

        {/* STEP 2: WHO IS LEARNING? (FAMILY PROFILES + CHILD CONSENT) */}
        {step === 'profile' && (
          <div className="space-y-6">
            <div className="space-y-1">
              <h1 data-testid="onboarding-heading" className="type-h2 text-ink">
                {t('onboarding:profileTitle')}
              </h1>
              <p className="type-small text-ink-muted">{t('onboarding:profileSubtitle')}</p>
            </div>

            {accountData && accountData.profiles.length > 0 && (
              <div className="space-y-2 pb-4 border-b border-border">
                <h2 className="type-caption font-semibold uppercase tracking-wide text-ink-muted">
                  {t('onboarding:existingProfiles')} ({accountData.profiles.length} / {MAX_FAMILY_PROFILES})
                </h2>
                <div className="border border-border rounded-card overflow-hidden divide-y divide-border">
                  {accountData.profiles.map((p) => (
                    <button
                      key={p.id}
                      type="button"
                      onClick={() => {
                        selectProfile(p.id);
                        goStep('area');
                      }}
                      className="w-full px-4 py-3 bg-surface-raised hover:bg-surface-subtle flex items-center justify-between text-start min-h-[52px] cursor-pointer"
                    >
                      <span className="flex items-center gap-3">
                        <AvatarBadge avatarId={p.avatar} size="sm" />
                        <span className="type-small font-semibold text-ink">{p.name}</span>
                      </span>
                      <span className="type-caption font-semibold text-brand-600">
                        {t('onboarding:selectExisting')}
                      </span>
                    </button>
                  ))}
                </div>
              </div>
            )}

            <form onSubmit={handleProfileSubmit} className="space-y-5">
              <Input
                id="profile-name"
                data-testid="profile-name-input"
                type="text"
                label={t('onboarding:profileNameLabel')}
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder={t('onboarding:profileNamePlaceholder')}
              />

              <div className="space-y-2">
                <span className="block type-small font-semibold text-ink">
                  {t('onboarding:profileRoleLabel')}
                </span>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                  {(
                    [
                      { id: 'child', key: 'roleChild' },
                      { id: 'adult', key: 'roleAdult' },
                      { id: 'elder', key: 'roleElder' },
                    ] as const
                  ).map((r) => (
                    <button
                      key={r.id}
                      type="button"
                      data-testid={`role-${r.id}`}
                      aria-pressed={role === r.id}
                      onClick={() => setRole(r.id)}
                      className={`px-3 py-3 rounded-control border type-small font-semibold min-h-[48px] transition-colors duration-150 cursor-pointer ${role === r.id
                        ? 'border-brand-700 bg-brand-100 text-brand-800'
                        : 'border-border bg-surface-raised text-ink hover:border-border-strong'
                        }`}
                    >
                      {t(`onboarding:${r.key}`)}
                    </button>
                  ))}
                </div>
              </div>

              <div className="space-y-2">
                <span className="block type-small font-semibold text-ink">
                  {t('onboarding:avatarLabel')}
                </span>
                <div
                  role="group"
                  aria-label={t('onboarding:avatarLabel')}
                  className="grid grid-cols-3 sm:grid-cols-6 gap-2.5"
                >
                  {AVATAR_OPTIONS.map((av) => {
                    const selected = avatar === av.id;
                    return (
                      <button
                        key={av.id}
                        type="button"
                        data-testid={`avatar-option-${av.id}`}
                        aria-pressed={selected}
                        onClick={() => setAvatar(av.id)}
                        className={`relative min-h-[84px] p-2.5 rounded-card border-2 flex flex-col items-center justify-center gap-1.5 transition-colors duration-150 cursor-pointer ${
                          selected
                            ? 'border-brand-700 bg-brand-100 ring-2 ring-brand-200 text-ink'
                            : 'border-border bg-surface-raised text-ink-muted hover:border-border-strong'
                        }`}
                      >
                        <AvatarBadge avatarId={av.id} size="md" />
                        <span className="type-caption font-semibold text-ink text-center leading-tight">
                          {t(`onboarding:${av.labelKey}`)}
                        </span>
                        {selected && (
                          <span
                            aria-hidden="true"
                            className="absolute top-1.5 end-1.5 w-5 h-5 rounded-full bg-brand-700 text-ink-inverse flex items-center justify-center"
                          >
                            <Check strokeWidth={2.5} className="w-3 h-3" />
                          </span>
                        )}
                      </button>
                    );
                  })}
                </div>
              </div>

              {role === 'child' && (
                <Notice tone="info" title={t('onboarding:childConsentTitle')}>
                  <div className="space-y-2.5">
                    <p>{t('onboarding:childConsentBody')}</p>
                    <label className="flex items-start gap-2.5 type-small font-semibold text-ink cursor-pointer pt-1">
                      <input
                        type="checkbox"
                        data-testid="child-consent-checkbox"
                        checked={consentChecked}
                        onChange={(e) => setConsentChecked(e.target.checked)}
                        className="mt-1 w-4 h-4 accent-brand-700"
                      />
                      <span>{t('onboarding:childConsentCheck')}</span>
                    </label>
                  </div>
                </Notice>
              )}

              {formError && (
                <p role="alert" className="type-caption font-semibold text-danger-ink">
                  {formError}
                </p>
              )}

              <div className="flex justify-end pt-2">
                <Button type="submit" variant="primary" data-testid="create-profile-submit">
                  <span>{t('onboarding:addProfile')}</span>
                  <ArrowRight strokeWidth={1.75} className="w-4 h-4 rtl:-scale-x-100" />
                </Button>
              </div>
            </form>
          </div>
        )}

        {/* STEP 3: AREA SELECTION (PROVINCE -> DISTRICT) */}
        {step === 'area' && (
          <div className="space-y-6">
            <div className="space-y-1">
              <h1 data-testid="onboarding-heading" className="type-h2 text-ink">
                {t('onboarding:areaTitle')}
              </h1>
              <p className="type-small text-ink-muted">{t('onboarding:areaSubtitle')}</p>
            </div>

            <VoiceGuideBar guidanceKey="onboarding.area_guide" testId="onboarding-area-voice-guide" />

            <div className="space-y-4">
              <Select
                id="province-select"
                data-testid="province-select"
                label={t('onboarding:provinceLabel')}
                value={provinceId}
                onChange={(e) => {
                  setProvinceId(e.target.value);
                  setDistrictId('');
                  setDistrictQuery('');
                  setHighlightedIdx(-1);
                  setFormError(null);
                }}
              >
                <option value="">{t('onboarding:provincePlaceholder')}</option>
                {geoData.provinces.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name[lang]}
                  </option>
                ))}
              </Select>

              {selectedProvince && selectedProvince.districtListComplete && (
                <div className="space-y-2.5">
                  <SearchField
                    id="district-search"
                    data-testid="district-search-input"
                    label={t('onboarding:districtLabel')}
                    value={districtQuery}
                    onChange={(e) => {
                      setDistrictQuery(e.target.value);
                      setHighlightedIdx(0);
                    }}
                    onKeyDown={handleDistrictKeyDown}
                    placeholder={t('onboarding:districtSearchPlaceholder')}
                  />
                  <div
                    role="listbox"
                    tabIndex={0}
                    aria-label={t('onboarding:districtLabel')}
                    data-testid="district-listbox"
                    onKeyDown={handleDistrictKeyDown}
                    className="max-h-[244px] overflow-y-auto overscroll-contain touch-pan-y scroll-py-1 border border-border rounded-card divide-y divide-border bg-surface-raised"
                  >
                    {filteredDistricts.map((d, idx) => {
                      const active = d.id === districtId;
                      const highlighted = idx === highlightedIdx;
                      return (
                        <button
                          key={d.id}
                          ref={(el) => {
                            optionRefs.current[d.id] = el;
                          }}
                          type="button"
                          role="option"
                          aria-selected={active}
                          data-testid={`district-option-${d.id}`}
                          onClick={() => handleSelectDistrict(d.id, idx)}
                          className={`w-full px-4 py-3 text-start type-small flex items-center justify-between gap-2 min-h-[48px] select-none cursor-pointer touch-manipulation transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-brand-600 ${active
                            ? 'bg-brand-100 text-ink font-semibold'
                            : highlighted
                              ? 'bg-surface-subtle text-ink'
                              : 'bg-surface-raised hover:bg-surface-subtle text-ink'
                            }`}
                        >
                          <span className="flex items-center gap-2.5 pointer-events-none min-w-0">
                            <MapPin
                              strokeWidth={1.75}
                              data-testid={`district-pin-${d.id}`}
                              className="w-4 h-4 text-brand-600 shrink-0"
                            />
                            <span data-testid={`district-name-${d.id}`} className="truncate">
                              {d.name[lang]}
                            </span>
                          </span>
                          <span className="flex items-center gap-2 pointer-events-none shrink-0">
                            <span
                              data-testid={`district-tier-${d.id}`}
                              className="type-caption font-medium text-ink-muted"
                            >
                              {d.tier === 'tier_a'
                                ? 'Tier A'
                                : d.tier === 'tier_b'
                                  ? 'Tier B'
                                  : 'Tier C'}
                            </span>
                            {active && (
                              <Check
                                strokeWidth={2.25}
                                data-testid={`district-check-${d.id}`}
                                className="w-4 h-4 text-brand-700 shrink-0"
                              />
                            )}
                          </span>
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}

              {selectedDistrict && (
                <Notice
                  tone={selectedDistrict.tier === 'tier_a' ? 'info' : 'warning'}
                  testId="district-tier-banner"
                >
                  <p
                    data-testid="selected-district-summary"
                    className="font-semibold flex items-center gap-1.5"
                  >
                    <Check strokeWidth={2.25} className="w-4 h-4 shrink-0" />
                    <span>
                      {t('onboarding:selectedDistrictLabel', {
                        name: selectedDistrict.name[lang],
                      })}
                    </span>
                  </p>
                  <p className="type-caption mt-1">
                    {selectedDistrict.tier === 'tier_a'
                      ? t('onboarding:tierABadge')
                      : selectedDistrict.tier === 'tier_b'
                        ? t('onboarding:tierBBadge')
                        : t('onboarding:tierCBadge')}
                  </p>
                </Notice>
              )}

              {selectedProvince && !selectedProvince.districtListComplete && (
                <Notice tone="warning">{t('onboarding:tierCBadge')}</Notice>
              )}

              <Input
                id="tehsil-input"
                type="text"
                label={t('onboarding:tehsilLabel')}
                value={tehsil}
                onChange={(e) => setTehsil(e.target.value)}
                placeholder={t('onboarding:tehsilPlaceholder')}
              />

              <div>
                <button
                  type="button"
                  onClick={() => setShowHelp((prev) => !prev)}
                  className="inline-flex items-center gap-1.5 type-small font-semibold text-brand-600 hover:text-brand-800 underline underline-offset-4 min-h-[44px] cursor-pointer"
                >
                  <HelpCircle strokeWidth={1.75} className="w-4 h-4" />
                  <span>{t('onboarding:dontKnowDistrict')}</span>
                </button>
                {showHelp && (
                  <p className="type-caption text-ink-muted bg-surface-subtle border border-border rounded-control p-3 mt-1">
                    {t('onboarding:dontKnowHelp')}
                  </p>
                )}
              </div>

              <p className="type-caption text-ink-muted">{t('onboarding:geoSourceNote')}</p>

              {formError && (
                <p role="alert" className="type-caption font-semibold text-danger-ink">
                  {formError}
                </p>
              )}

              <div className="flex justify-end pt-2">
                <Button
                  variant="primary"
                  data-testid="area-continue-btn"
                  onClick={handleAreaContinue}
                >
                  <span>{t('common:continue')}</span>
                  <ArrowRight strokeWidth={1.75} className="w-4 h-4 rtl:-scale-x-100" />
                </Button>
              </div>
            </div>
          </div>
        )}

        {/* STEP 4: CONFIRM LOCAL LIVELIHOODS */}
        {step === 'livelihoods' && (
          <div className="space-y-6">
            <div className="space-y-1">
              <h1 data-testid="onboarding-heading" className="type-h2 text-ink">
                {t('onboarding:livelihoodTitle')}
              </h1>
              <p className="type-small text-ink-muted">{t('onboarding:livelihoodSubtitle')}</p>
            </div>

            <div className="space-y-2.5">
              {LIVELIHOOD_KEYS.map((item) => (
                <ChoiceRow
                  key={item.id}
                  testId={`livelihood-${item.id}`}
                  label={t(`onboarding:${item.key}`)}
                  selected={selectedLivelihoods.includes(item.id)}
                  onToggle={() => toggleLivelihood(item.id)}
                />
              ))}
            </div>

            {formError && (
              <p role="alert" className="type-caption font-semibold text-danger-ink">
                {formError}
              </p>
            )}

            <div className="flex justify-end pt-2">
              <Button
                variant="primary"
                data-testid="livelihoods-continue-btn"
                onClick={handleLivelihoodsContinue}
              >
                <span>{t('common:continue')}</span>
                <ArrowRight strokeWidth={1.75} className="w-4 h-4 rtl:-scale-x-100" />
              </Button>
            </div>
          </div>
        )}

        {/* STEP 5: PLACEMENT ENTRY */}
        {step === 'placement' && (
          <div className="space-y-6">
            <div className="space-y-1">
              <h1 data-testid="onboarding-heading" className="type-h2 text-ink">
                {t('onboarding:placementTitle')}
              </h1>
              <p className="type-small text-ink-muted">{t('onboarding:placementSubtitle')}</p>
            </div>

            <div className="flex flex-wrap items-center justify-end gap-3 pt-2">
              <Button
                variant="secondary"
                data-testid="start-placement-onboarding-btn"
                onClick={() => {
                  updateActiveProfile({ onboardingComplete: true });
                  navigate('/placement');
                }}
              >
                <span>{t('onboarding:placementTitle')}</span>
                <ArrowRight strokeWidth={1.75} className="w-4 h-4 rtl:-scale-x-100" />
              </Button>
              <Button
                variant="primary"
                data-testid="finish-onboarding-btn"
                onClick={handleFinish}
              >
                <span>{t('onboarding:finishSetup')}</span>
                <ArrowRight strokeWidth={1.75} className="w-4 h-4 rtl:-scale-x-100" />
              </Button>
            </div>
          </div>
        )}
      </Card>
    </div>
  );
};
