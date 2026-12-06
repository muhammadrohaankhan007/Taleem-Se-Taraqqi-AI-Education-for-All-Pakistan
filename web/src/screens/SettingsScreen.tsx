import React, { useCallback, useEffect, useState, useSyncExternalStore } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { MAX_FAMILY_PROFILES } from '../services/accountStorage';
import { tts } from '../services/tts';
import { Download, Trash2, LogOut, UserPlus, Check, Volume2 } from 'lucide-react';

export const SettingsScreen: React.FC = () => {
  const { t } = useTranslation(['dashboard', 'common']);
  const { user, accountData, activeProfile, selectProfile, signOut, exportMyData, deleteMyData } =
    useAuth();
  const { lang, fontStyle, setFontStyle, digitStyle, setDigitStyle } = useLanguage();
  const navigate = useNavigate();

  const [exportDone, setExportDone] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);

  useEffect(() => {
    tts.setActiveProfileKey(activeProfile?.id);
  }, [activeProfile?.id]);

  const getTtsVersion = useCallback(() => tts.getSnapshotVersion(), []);
  useSyncExternalStore(tts.subscribe.bind(tts), getTtsVersion, () => 0);

  const voicePrefs = tts.getPreferences();
  const groupedVoices = tts.getGroupedVoices();
  const totalDeviceVoices =
    groupedVoices.ur.length + groupedVoices.sd.length + groupedVoices.en.length;

  const handleExport = () => {
    const json = exportMyData();
    const blob = new Blob([json], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `taleem-se-taraqqi-data-${user?.uid || 'account'}.json`;
    a.click();
    URL.revokeObjectURL(url);
    setExportDone(true);
  };

  const handleDelete = async () => {
    await deleteMyData();
    navigate('/', { replace: true });
  };

  const handleSignOut = async () => {
    await signOut();
    navigate('/', { replace: true });
  };

  const profiles = accountData?.profiles ?? [];

  return (
    <div className="max-w-3xl mx-auto px-4 py-8 space-y-6">
      <h1 data-testid="settings-heading" className="text-2xl font-bold text-stone-950">
        {t('dashboard:settingsTitle')}
      </h1>

      {/* Signed-in Account */}
      <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-2">
        <h2 className="text-xs font-bold uppercase tracking-wider text-stone-500">
          {t('dashboard:accountSection')}
        </h2>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p className="text-base font-bold text-stone-900">{user?.displayName}</p>
            {user?.email && <p className="text-xs text-stone-500">{user.email}</p>}
            <p className="text-xs text-teal-800 font-semibold mt-1">
              {user?.provider === 'google'
                ? t('dashboard:authProviderGoogle')
                : t('dashboard:authProviderDemo')}
            </p>
          </div>
          <button
            type="button"
            data-testid="signout-btn"
            onClick={handleSignOut}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-stone-100 hover:bg-stone-200 text-stone-800 text-xs font-bold min-h-[44px]"
          >
            <LogOut className="w-4 h-4" />
            <span>{t('dashboard:signOut')}</span>
          </button>
        </div>
      </section>

      {/* Family Profiles */}
      <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
        <div className="flex items-center justify-between gap-2">
          <h2 className="text-xs font-bold uppercase tracking-wider text-stone-500">
            {t('dashboard:profilesSection', { count: profiles.length })}
          </h2>
          {profiles.length < MAX_FAMILY_PROFILES && (
            <button
              type="button"
              onClick={() => navigate('/onboarding/profile')}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-teal-50 hover:bg-teal-100 text-teal-900 text-xs font-bold border border-teal-200 min-h-[40px]"
            >
              <UserPlus className="w-3.5 h-3.5" />
              <span>{t('dashboard:addAnotherProfile')}</span>
            </button>
          )}
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {profiles.map((p) => {
            const active = p.id === activeProfile?.id;
            return (
              <button
                key={p.id}
                type="button"
                onClick={() => selectProfile(p.id)}
                className={`p-3.5 rounded-xl border-2 text-start flex items-center justify-between min-h-[56px] ${
                  active
                    ? 'border-teal-800 bg-teal-50 text-teal-950'
                    : 'border-stone-200 bg-white hover:border-stone-400'
                }`}
              >
                <span className="flex items-center gap-2.5">
                  <span className="text-2xl">{p.avatar}</span>
                  <span className="text-sm font-bold">{p.name}</span>
                </span>
                {active && <Check className="w-4 h-4 text-teal-800" />}
              </button>
            );
          })}
        </div>
      </section>

      {/* Typography & Number Preferences */}
      <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
        <h2 className="text-xs font-bold uppercase tracking-wider text-stone-500">
          {t('dashboard:preferencesSection')}
        </h2>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="space-y-2">
            <span className="text-xs font-bold text-stone-800 block">{t('common:fontStyle')}</span>
            <div className="flex gap-2">
              <button
                type="button"
                aria-pressed={fontStyle === 'naskh'}
                onClick={() => setFontStyle('naskh')}
                className={`flex-1 py-2.5 px-3 rounded-xl border text-xs font-bold min-h-[44px] ${
                  fontStyle === 'naskh'
                    ? 'bg-teal-900 text-white border-teal-900'
                    : 'bg-white text-stone-700 border-stone-300'
                }`}
              >
                {t('common:fontNaskh')}
              </button>
              <button
                type="button"
                aria-pressed={fontStyle === 'nastaliq'}
                onClick={() => setFontStyle('nastaliq')}
                className={`flex-1 py-2.5 px-3 rounded-xl border text-xs font-bold min-h-[44px] ${
                  fontStyle === 'nastaliq'
                    ? 'bg-teal-900 text-white border-teal-900'
                    : 'bg-white text-stone-700 border-stone-300'
                }`}
              >
                {t('common:fontNastaliq')}
              </button>
              <button
                type="button"
                data-testid="font-gulzar-btn"
                aria-pressed={fontStyle === 'gulzar'}
                onClick={() => setFontStyle('gulzar')}
                className={`flex-1 py-2.5 px-3 rounded-xl border text-xs font-bold min-h-[44px] ${
                  fontStyle === 'gulzar'
                    ? 'bg-teal-900 text-white border-teal-900'
                    : 'bg-white text-stone-700 border-stone-300'
                }`}
              >
                {t('common:fontGulzar')}
              </button>
            </div>
          </div>

          <div className="space-y-2">
            <span className="text-xs font-bold text-stone-800 block">{t('common:digitsStyle')}</span>
            <div className="flex gap-2">
              <button
                type="button"
                aria-pressed={digitStyle === 'western'}
                onClick={() => setDigitStyle('western')}
                className={`flex-1 py-2.5 px-3 rounded-xl border text-xs font-bold min-h-[44px] ${
                  digitStyle === 'western'
                    ? 'bg-teal-900 text-white border-teal-900'
                    : 'bg-white text-stone-700 border-stone-300'
                }`}
              >
                {t('common:digitsWestern')}
              </button>
              <button
                type="button"
                aria-pressed={digitStyle === 'urdu'}
                onClick={() => setDigitStyle('urdu')}
                className={`flex-1 py-2.5 px-3 rounded-xl border text-xs font-bold min-h-[44px] ${
                  digitStyle === 'urdu'
                    ? 'bg-teal-900 text-white border-teal-900'
                    : 'bg-white text-stone-700 border-stone-300'
                }`}
              >
                {t('common:digitsUrdu')}
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* Listening & Voice Preferences (Urdu, Sindhi, English only) */}
      <section
        data-testid="settings-listening-section"
        className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4"
      >
        <h2 className="text-xs font-bold uppercase tracking-wider text-stone-500">
          {t('common:listeningSection')}
        </h2>

        {/* Honest per-language voice availability + VITE_TTS_ENDPOINT status */}
        <div
          data-testid="settings-voice-availability"
          className="rounded-xl border border-border bg-surface-subtle p-4 space-y-2.5"
        >
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="type-caption font-semibold text-ink">
              {t('common:voiceStatusHeading')}
            </span>
            <span
              data-testid="settings-remote-tts-status"
              className={`px-2.5 py-0.5 rounded-control border type-caption font-semibold ${
                tts.getRemoteEndpoint()
                  ? 'bg-brand-100 border-brand-200 text-brand-800'
                  : 'bg-surface-raised border-border text-ink-muted'
              }`}
            >
              {tts.getRemoteEndpoint()
                ? t('common:voiceStatusRemoteActive')
                : t('common:voiceStatusRemoteInactive')}
            </span>
          </div>

          <ul className="divide-y divide-border type-caption">
            {(
              [
                { code: 'en', labelKey: 'langNativeEn', voices: groupedVoices.en },
                { code: 'ur', labelKey: 'langNativeUr', voices: groupedVoices.ur },
                { code: 'sd', labelKey: 'langNativeSd', voices: groupedVoices.sd },
              ] as const
            ).map((row) => {
              const remoteActive = Boolean(tts.getRemoteEndpoint());
              const firstVoice = row.voices[0];
              return (
                <li
                  key={row.code}
                  data-testid={`voice-availability-${row.code}`}
                  className="py-2 flex flex-wrap items-center justify-between gap-2"
                >
                  <span className="font-semibold text-ink">{t(`common:${row.labelKey}`)}</span>
                  <span className="text-ink-muted">
                    {remoteActive
                      ? t('common:voiceStatusRemoteActive')
                      : firstVoice
                      ? t('common:voiceStatusBrowserFound', { name: firstVoice.name })
                      : t('common:voiceStatusMissing')}
                  </span>
                </li>
              );
            })}
          </ul>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="space-y-1.5">
            <label htmlFor="voice-picker-select" className="text-xs font-bold text-stone-800 block">
              {t('common:listeningVoiceLabel')}
            </label>
            {totalDeviceVoices > 0 ? (
              <select
                id="voice-picker-select"
                data-testid="settings-voice-select"
                value={voicePrefs.voiceURI ?? ''}
                onChange={(e) =>
                  tts.setPreferences({ voiceURI: e.target.value || undefined })
                }
                className="w-full min-h-[44px] px-3 rounded-xl border border-stone-300 bg-white text-xs font-semibold text-stone-800"
              >
                <option value="">{t('common:listeningVoiceAuto')}</option>
                {groupedVoices.ur.length > 0 && (
                  <optgroup label={t('common:langNativeUr')}>
                    {groupedVoices.ur.map((v) => (
                      <option key={v.voiceURI} value={v.voiceURI}>
                        {v.name} ({v.lang})
                      </option>
                    ))}
                  </optgroup>
                )}
                {groupedVoices.sd.length > 0 && (
                  <optgroup label={t('common:langNativeSd')}>
                    {groupedVoices.sd.map((v) => (
                      <option key={v.voiceURI} value={v.voiceURI}>
                        {v.name} ({v.lang})
                      </option>
                    ))}
                  </optgroup>
                )}
                {groupedVoices.en.length > 0 && (
                  <optgroup label={t('common:langNativeEn')}>
                    {groupedVoices.en.map((v) => (
                      <option key={v.voiceURI} value={v.voiceURI}>
                        {v.name} ({v.lang})
                      </option>
                    ))}
                  </optgroup>
                )}
              </select>
            ) : (
              <p className="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-xl p-2.5">
                {t('common:listeningNoVoices')}
              </p>
            )}
          </div>

          <div className="space-y-1.5">
            <label htmlFor="voice-speed-slider" className="text-xs font-bold text-stone-800 block">
              {t('common:listeningSpeedLabel', { rate: voicePrefs.rate.toFixed(1) })}
            </label>
            <input
              id="voice-speed-slider"
              data-testid="settings-voice-speed"
              type="range"
              min="0.6"
              max="1.2"
              step="0.1"
              value={voicePrefs.rate}
              onChange={(e) => tts.setPreferences({ rate: Number(e.target.value) })}
              className="w-full min-h-[44px] accent-teal-800"
            />
          </div>
        </div>

        <div>
          <button
            type="button"
            data-testid="settings-test-voice-btn"
            onClick={() => tts.speak(t('common:listeningTestPhrase'), lang)}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-teal-50 hover:bg-teal-100 border border-teal-200 text-teal-950 text-xs font-bold min-h-[44px]"
          >
            <Volume2 className="w-4 h-4" />
            <span>{t('common:listeningTestBtn')}</span>
          </button>
        </div>
      </section>

      {/* Data Export & Delete Controls */}
      <section className="bg-white border border-stone-200 rounded-2xl p-6 space-y-4">
        <h2 className="text-xs font-bold uppercase tracking-wider text-stone-500">
          {t('dashboard:dataSection')}
        </h2>

        <div className="flex flex-wrap gap-3">
          <button
            type="button"
            data-testid="export-data-btn"
            onClick={handleExport}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-teal-900 hover:bg-teal-950 text-white text-xs font-bold min-h-[44px]"
          >
            <Download className="w-4 h-4" />
            <span>{t('dashboard:exportData')}</span>
          </button>

          {!confirmDelete ? (
            <button
              type="button"
              data-testid="delete-data-btn"
              onClick={() => setConfirmDelete(true)}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-rose-50 hover:bg-rose-100 text-rose-800 border border-rose-200 text-xs font-bold min-h-[44px]"
            >
              <Trash2 className="w-4 h-4" />
              <span>{t('dashboard:deleteData')}</span>
            </button>
          ) : (
            <div className="w-full p-4 rounded-xl bg-rose-50 border border-rose-200 space-y-3">
              <p className="text-xs font-semibold text-rose-900">{t('dashboard:deleteConfirm')}</p>
              <div className="flex gap-2">
                <button
                  type="button"
                  data-testid="confirm-delete-btn"
                  onClick={handleDelete}
                  className="px-4 py-2 rounded-lg bg-rose-700 hover:bg-rose-800 text-white text-xs font-bold min-h-[44px]"
                >
                  {t('dashboard:deleteConfirmYes')}
                </button>
                <button
                  type="button"
                  onClick={() => setConfirmDelete(false)}
                  className="px-4 py-2 rounded-lg bg-white border border-stone-300 text-stone-700 text-xs font-bold min-h-[44px]"
                >
                  {t('common:cancel')}
                </button>
              </div>
            </div>
          )}
        </div>

        {exportDone && (
          <p className="text-xs font-semibold text-teal-800">{t('dashboard:exportSuccess')}</p>
        )}
      </section>
    </div>
  );
};
