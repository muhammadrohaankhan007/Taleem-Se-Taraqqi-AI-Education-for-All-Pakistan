import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { MAX_FAMILY_PROFILES } from '../services/accountStorage';
import { Download, Trash2, LogOut, UserPlus, Check } from 'lucide-react';

export const SettingsScreen: React.FC = () => {
  const { t } = useTranslation(['dashboard', 'common']);
  const { user, accountData, activeProfile, selectProfile, signOut, exportMyData, deleteMyData } =
    useAuth();
  const { fontStyle, setFontStyle, digitStyle, setDigitStyle } = useLanguage();
  const navigate = useNavigate();

  const [exportDone, setExportDone] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);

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
