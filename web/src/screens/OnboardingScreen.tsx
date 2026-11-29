import React, { useMemo, useRef, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useLanguage } from '../context/LanguageContext';
import { useAuth } from '../context/AuthContext';
import { MAX_FAMILY_PROFILES, type LearnerRole } from '../services/accountStorage';
import type { Language } from '../types';
import geoData from '../data/geo/districts.json';
import { ArrowLeft, ArrowRight, Check, ShieldCheck, HelpCircle, MapPin } from 'lucide-react';

const AVATARS = ['👧', '👦', '👩', '👨', '🧕', '🧑‍🌾', '👵', '👴'];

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
  const [avatar, setAvatar] = useState(AVATARS[0]);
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
      const idxToPick = highlightedIdx >= 0 && highlightedIdx < filteredDistricts.length ? highlightedIdx : 0;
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
    <div className="max-w-2xl mx-auto px-4 py-8 space-y-6">
      {/* Step Progress Header */}
      <div className="space-y-2">
        <div className="flex items-center justify-between text-xs font-bold text-stone-600">
          <span>
            {t('onboarding:stepIndicator', {
              current: stepIndex + 1,
              total: STEPS.length,
            })}
          </span>
          {stepIndex > 0 && (
            <button
              type="button"
              onClick={() => goStep(STEPS[stepIndex - 1])}
              className="inline-flex items-center gap-1 text-teal-900 hover:underline min-h-[36px]"
            >
              <ArrowLeft className="w-3.5 h-3.5 rtl:rotate-180" />
              <span>{t('common:back')}</span>
            </button>
          )}
        </div>
        <div className="w-full h-2 rounded-full bg-stone-200 overflow-hidden">
          <div
            className="h-full bg-teal-800 transition-all"
            style={{ width: `${((stepIndex + 1) / STEPS.length) * 100}%` }}
          />
        </div>
      </div>

      <div className="bg-white border border-stone-200 rounded-2xl p-6 sm:p-8 shadow-xs space-y-6">
        {/* STEP 1: LANGUAGE */}
        {step === 'language' && (
          <div className="space-y-5">
            <div>
              <h1 data-testid="onboarding-heading" className="text-2xl font-bold text-stone-950">
                {t('onboarding:langTitle')}
              </h1>
              <p className="text-sm text-stone-600 mt-1">{t('onboarding:langSubtitle')}</p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              {(
                [
                  { code: 'ur', key: 'langNativeUr', font: 'font-urdu-naskh text-xl' },
                  { code: 'sd', key: 'langNativeSd', font: 'font-sindhi text-xl' },
                  { code: 'en', key: 'langNativeEn', font: 'font-sans text-lg' },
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
                    className={`min-h-[72px] p-4 rounded-xl border-2 font-bold flex items-center justify-between transition-colors ${item.font} ${active
                      ? 'border-teal-800 bg-teal-50 text-teal-950'
                      : 'border-stone-200 bg-white hover:border-teal-400 text-stone-800'
                      }`}
                  >
                    <span>{t(`common:${item.key}`)}</span>
                    {active && <Check className="w-5 h-5 text-teal-800" />}
                  </button>
                );
              })}
            </div>

            <div className="flex justify-end pt-2">
              <button
                type="button"
                data-testid="onboarding-next-btn"
                onClick={() => goStep('profile')}
                className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 text-white font-bold text-sm min-h-[48px]"
              >
                <span>{t('common:continue')}</span>
                <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 2: WHO IS LEARNING? (FAMILY PROFILES + CHILD CONSENT) */}
        {step === 'profile' && (
          <div className="space-y-5">
            <div>
              <h1 data-testid="onboarding-heading" className="text-2xl font-bold text-stone-950">
                {t('onboarding:profileTitle')}
              </h1>
              <p className="text-sm text-stone-600 mt-1">{t('onboarding:profileSubtitle')}</p>
            </div>

            {accountData && accountData.profiles.length > 0 && (
              <div className="space-y-2 pb-4 border-b border-stone-200">
                <h2 className="text-xs font-bold uppercase tracking-wider text-stone-500">
                  {t('onboarding:existingProfiles')} ({accountData.profiles.length} / {MAX_FAMILY_PROFILES})
                </h2>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                  {accountData.profiles.map((p) => (
                    <button
                      key={p.id}
                      type="button"
                      onClick={() => {
                        selectProfile(p.id);
                        goStep('area');
                      }}
                      className="p-3 rounded-xl border border-stone-200 hover:border-teal-700 bg-stone-50 flex items-center justify-between text-start min-h-[56px]"
                    >
                      <span className="flex items-center gap-2.5">
                        <span className="text-2xl">{p.avatar}</span>
                        <span className="text-sm font-bold text-stone-900">{p.name}</span>
                      </span>
                      <span className="text-xs font-semibold text-teal-800">
                        {t('onboarding:selectExisting')}
                      </span>
                    </button>
                  ))}
                </div>
              </div>
            )}

            <form onSubmit={handleProfileSubmit} className="space-y-4">
              <div>
                <label
                  htmlFor="profile-name"
                  className="block text-xs font-bold text-stone-800 mb-1.5"
                >
                  {t('onboarding:profileNameLabel')}
                </label>
                <input
                  id="profile-name"
                  data-testid="profile-name-input"
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder={t('onboarding:profileNamePlaceholder')}
                  className="w-full min-h-[48px] px-3.5 py-2.5 rounded-xl border border-stone-300 text-sm focus:outline-none focus:ring-2 focus:ring-teal-700"
                />
              </div>

              <div>
                <span className="block text-xs font-bold text-stone-800 mb-1.5">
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
                      className={`p-3 rounded-xl border-2 text-xs font-bold min-h-[48px] transition-colors ${role === r.id
                        ? 'border-teal-800 bg-teal-50 text-teal-950'
                        : 'border-stone-200 bg-white text-stone-700 hover:border-stone-400'
                        }`}
                    >
                      {t(`onboarding:${r.key}`)}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <span className="block text-xs font-bold text-stone-800 mb-1.5">
                  {t('onboarding:avatarLabel')}
                </span>
                <div className="flex flex-wrap gap-2">
                  {AVATARS.map((av) => (
                    <button
                      key={av}
                      type="button"
                      aria-pressed={avatar === av}
                      onClick={() => setAvatar(av)}
                      className={`w-12 h-12 rounded-xl border-2 text-2xl flex items-center justify-center ${avatar === av
                        ? 'border-teal-800 bg-teal-50'
                        : 'border-stone-200 bg-white hover:border-stone-400'
                        }`}
                    >
                      {av}
                    </button>
                  ))}
                </div>
              </div>

              {/* Section 4: Plain-language Guardian Consent before creating a child profile */}
              {role === 'child' && (
                <div className="p-4 rounded-xl bg-teal-50 border border-teal-200 space-y-2.5">
                  <h3 className="text-xs font-bold text-teal-950 flex items-center gap-1.5">
                    <ShieldCheck className="w-4 h-4 text-teal-800" />
                    <span>{t('onboarding:childConsentTitle')}</span>
                  </h3>
                  <p className="text-xs text-teal-900 leading-relaxed">
                    {t('onboarding:childConsentBody')}
                  </p>
                  <label className="flex items-start gap-2.5 text-xs font-bold text-stone-900 cursor-pointer pt-1">
                    <input
                      type="checkbox"
                      data-testid="child-consent-checkbox"
                      checked={consentChecked}
                      onChange={(e) => setConsentChecked(e.target.checked)}
                      className="mt-0.5 w-4 h-4 accent-teal-800"
                    />
                    <span>{t('onboarding:childConsentCheck')}</span>
                  </label>
                </div>
              )}

              {formError && (
                <p role="alert" className="text-xs font-semibold text-rose-700">
                  {formError}
                </p>
              )}

              <div className="flex justify-end pt-2">
                <button
                  type="submit"
                  data-testid="create-profile-submit"
                  className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 text-white font-bold text-sm min-h-[48px]"
                >
                  <span>{t('onboarding:addProfile')}</span>
                  <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
                </button>
              </div>
            </form>
          </div>
        )}

        {/* STEP 3: AREA SELECTION (PROVINCE -> DISTRICT) */}
        {step === 'area' && (
          <div className="space-y-5">
            <div>
              <h1 data-testid="onboarding-heading" className="text-2xl font-bold text-stone-950">
                {t('onboarding:areaTitle')}
              </h1>
              <p className="text-sm text-stone-600 mt-1">{t('onboarding:areaSubtitle')}</p>
            </div>

            <div className="space-y-4">
              <div>
                <label
                  htmlFor="province-select"
                  className="block text-xs font-bold text-stone-800 mb-1.5"
                >
                  {t('onboarding:provinceLabel')}
                </label>
                <select
                  id="province-select"
                  data-testid="province-select"
                  value={provinceId}
                  onChange={(e) => {
                    setProvinceId(e.target.value);
                    setDistrictId('');
                    setDistrictQuery('');
                    setHighlightedIdx(-1);
                    setFormError(null);
                  }}
                  className="w-full min-h-[48px] px-3.5 py-2.5 rounded-xl border border-stone-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-teal-700"
                >
                  <option value="">{t('onboarding:provincePlaceholder')}</option>
                  {geoData.provinces.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.name[lang]}
                    </option>
                  ))}
                </select>
              </div>

              {selectedProvince && selectedProvince.districtListComplete && (
                <div className="space-y-2.5">
                  <label
                    htmlFor="district-search"
                    className="block text-xs font-bold text-stone-800"
                  >
                    {t('onboarding:districtLabel')}
                  </label>
                  <input
                    id="district-search"
                    data-testid="district-search-input"
                    type="search"
                    value={districtQuery}
                    onChange={(e) => {
                      setDistrictQuery(e.target.value);
                      setHighlightedIdx(0);
                    }}
                    onKeyDown={handleDistrictKeyDown}
                    placeholder={t('onboarding:districtSearchPlaceholder')}
                    className="w-full min-h-[48px] px-3.5 py-2.5 rounded-xl border border-stone-300 text-sm focus:outline-none focus:ring-2 focus:ring-teal-700"
                  />
                  <div
                    role="listbox"
                    tabIndex={0}
                    aria-label={t('onboarding:districtLabel')}
                    data-testid="district-listbox"
                    onKeyDown={handleDistrictKeyDown}
                    className="max-h-[244px] overflow-y-auto overscroll-contain touch-pan-y scroll-py-1 border border-stone-200 rounded-xl divide-y divide-stone-100 bg-white"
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
                          className={`w-full px-4 py-3 text-start text-sm flex items-center justify-between gap-2 min-h-[48px] select-none cursor-pointer touch-manipulation transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-teal-700 ${
                            active
                              ? 'bg-teal-50 text-teal-950 font-bold'
                              : highlighted
                              ? 'bg-stone-100 text-stone-950'
                              : 'bg-white hover:bg-stone-50 text-stone-800'
                          }`}
                        >
                          <span className="flex items-center gap-2.5 pointer-events-none min-w-0">
                            <MapPin
                              data-testid={`district-pin-${d.id}`}
                              className="w-4 h-4 text-teal-700 shrink-0"
                            />
                            <span data-testid={`district-name-${d.id}`} className="truncate">
                              {d.name[lang]}
                            </span>
                          </span>
                          <span className="flex items-center gap-2 pointer-events-none shrink-0">
                            <span
                              data-testid={`district-tier-${d.id}`}
                              className="text-[11px] font-semibold text-stone-500"
                            >
                              {d.tier === 'tier_a'
                                ? 'Tier A'
                                : d.tier === 'tier_b'
                                ? 'Tier B'
                                : 'Tier C'}
                            </span>
                            {active && (
                              <Check
                                data-testid={`district-check-${d.id}`}
                                className="w-4 h-4 text-teal-800 shrink-0"
                              />
                            )}
                          </span>
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Visible selected-district confirmation + honest Tier A / B / C banner */}
              {selectedDistrict && (
                <div
                  data-testid="district-tier-banner"
                  className={`p-3.5 rounded-xl border text-xs space-y-1 ${
                    selectedDistrict.tier === 'tier_a'
                      ? 'bg-teal-50 border-teal-200 text-teal-950'
                      : 'bg-amber-50 border-amber-200 text-amber-950'
                  }`}
                >
                  <p
                    data-testid="selected-district-summary"
                    className="font-bold flex items-center gap-1.5"
                  >
                    <Check className="w-4 h-4 text-teal-800 shrink-0" />
                    <span>
                      {t('onboarding:selectedDistrictLabel', {
                        name: selectedDistrict.name[lang],
                      })}
                    </span>
                  </p>
                  <p className="font-semibold">
                    {selectedDistrict.tier === 'tier_a'
                      ? t('onboarding:tierABadge')
                      : selectedDistrict.tier === 'tier_b'
                      ? t('onboarding:tierBBadge')
                      : t('onboarding:tierCBadge')}
                  </p>
                </div>
              )}

              {selectedProvince && !selectedProvince.districtListComplete && (
                <div className="p-3.5 rounded-xl bg-amber-50 border border-amber-200 text-xs font-semibold text-amber-900">
                  {t('onboarding:tierCBadge')}
                </div>
              )}

              {/* Optional Tehsil / Town */}
              <div>
                <label
                  htmlFor="tehsil-input"
                  className="block text-xs font-bold text-stone-800 mb-1.5"
                >
                  {t('onboarding:tehsilLabel')}
                </label>
                <input
                  id="tehsil-input"
                  type="text"
                  value={tehsil}
                  onChange={(e) => setTehsil(e.target.value)}
                  placeholder={t('onboarding:tehsilPlaceholder')}
                  className="w-full min-h-[48px] px-3.5 py-2.5 rounded-xl border border-stone-300 text-sm"
                />
              </div>

              {/* "I don't know my district" helper */}
              <div>
                <button
                  type="button"
                  onClick={() => setShowHelp((prev) => !prev)}
                  className="inline-flex items-center gap-1.5 text-xs font-bold text-teal-900 hover:underline min-h-[40px]"
                >
                  <HelpCircle className="w-4 h-4" />
                  <span>{t('onboarding:dontKnowDistrict')}</span>
                </button>
                {showHelp && (
                  <p className="text-xs text-stone-600 bg-stone-50 border border-stone-200 rounded-xl p-3 mt-1">
                    {t('onboarding:dontKnowHelp')}
                  </p>
                )}
              </div>

              <p className="text-[11px] text-stone-500">{t('onboarding:geoSourceNote')}</p>

              {formError && (
                <p role="alert" className="text-xs font-semibold text-rose-700">
                  {formError}
                </p>
              )}

              <div className="flex justify-end pt-2">
                <button
                  type="button"
                  data-testid="area-continue-btn"
                  onClick={handleAreaContinue}
                  className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 text-white font-bold text-sm min-h-[48px]"
                >
                  <span>{t('common:continue')}</span>
                  <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
                </button>
              </div>
            </div>
          </div>
        )}

        {/* STEP 4: CONFIRM LOCAL LIVELIHOODS */}
        {step === 'livelihoods' && (
          <div className="space-y-5">
            <div>
              <h1 data-testid="onboarding-heading" className="text-2xl font-bold text-stone-950">
                {t('onboarding:livelihoodTitle')}
              </h1>
              <p className="text-sm text-stone-600 mt-1">{t('onboarding:livelihoodSubtitle')}</p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {LIVELIHOOD_KEYS.map((item) => {
                const checked = selectedLivelihoods.includes(item.id);
                return (
                  <label
                    key={item.id}
                    data-testid={`livelihood-${item.id}`}
                    className={`p-3.5 rounded-xl border-2 text-xs sm:text-sm font-semibold flex items-start gap-3 cursor-pointer min-h-[56px] transition-colors ${checked
                      ? 'border-teal-800 bg-teal-50 text-teal-950'
                      : 'border-stone-200 bg-white hover:border-stone-400 text-stone-800'
                      }`}
                  >
                    <input
                      type="checkbox"
                      checked={checked}
                      onChange={() => toggleLivelihood(item.id)}
                      className="mt-0.5 w-4 h-4 accent-teal-800 shrink-0"
                    />
                    <span>{t(`onboarding:${item.key}`)}</span>
                  </label>
                );
              })}
            </div>

            {formError && (
              <p role="alert" className="text-xs font-semibold text-rose-700">
                {formError}
              </p>
            )}

            <div className="flex justify-end pt-2">
              <button
                type="button"
                data-testid="livelihoods-continue-btn"
                onClick={handleLivelihoodsContinue}
                className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 text-white font-bold text-sm min-h-[48px]"
              >
                <span>{t('common:continue')}</span>
                <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 5: PLACEMENT ENTRY */}
        {step === 'placement' && (
          <div className="space-y-5">
            <div>
              <h1 data-testid="onboarding-heading" className="text-2xl font-bold text-stone-950">
                {t('onboarding:placementTitle')}
              </h1>
              <p className="text-sm text-stone-600 mt-1">{t('onboarding:placementSubtitle')}</p>
            </div>

            <div className="flex flex-wrap items-center justify-end gap-3 pt-2">
              <button
                type="button"
                data-testid="start-placement-onboarding-btn"
                onClick={() => {
                  updateActiveProfile({ onboardingComplete: true });
                  navigate('/placement');
                }}
                className="inline-flex items-center gap-2 px-5 py-3 rounded-xl border border-teal-700 bg-teal-50 hover:bg-teal-100 text-teal-950 font-bold text-sm min-h-[48px]"
              >
                <span>{t('onboarding:placementTitle')}</span>
                <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
              </button>
              <button
                type="button"
                data-testid="finish-onboarding-btn"
                onClick={handleFinish}
                className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 text-white font-bold text-sm min-h-[48px]"
              >
                <span>{t('onboarding:finishSetup')}</span>
                <ArrowRight className="w-4 h-4 rtl:-scale-x-100" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
