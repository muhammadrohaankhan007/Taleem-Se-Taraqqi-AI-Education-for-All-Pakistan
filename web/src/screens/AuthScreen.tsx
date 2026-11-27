import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { ShieldCheck, ArrowLeft, LogIn } from 'lucide-react';

export const AuthScreen: React.FC = () => {
  const { t } = useTranslation(['auth', 'common', 'errors']);
  const { firebaseReady, signInGoogle, signInDemo } = useAuth();
  const navigate = useNavigate();

  const [demoName, setDemoName] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const handleGoogleSignIn = async () => {
    setError(null);
    setBusy(true);
    try {
      await signInGoogle();
      navigate('/onboarding/language', { replace: true });
    } catch (err: unknown) {
      if ((err as Error)?.message !== 'REDIRECT_STARTED') {
        setError(t('auth:signInError'));
      }
    } finally {
      setBusy(false);
    }
  };

  const handleDemoSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!demoName.trim()) {
      setError(t('errors:required'));
      return;
    }
    setError(null);
    signInDemo(demoName.trim());
    navigate('/onboarding/language', { replace: true });
  };

  return (
    <div className="max-w-lg mx-auto px-4 py-10 space-y-6">
      <Link
        to="/"
        className="inline-flex items-center gap-1.5 text-xs font-bold text-stone-600 hover:text-teal-900 min-h-[44px]"
      >
        <ArrowLeft className="w-4 h-4 rtl:rotate-180" />
        <span>{t('auth:backToLanding')}</span>
      </Link>

      <div className="bg-white border border-stone-200 rounded-2xl p-6 sm:p-8 shadow-xs space-y-6">
        <div className="space-y-2">
          <h1 data-testid="auth-heading" className="text-2xl font-bold text-stone-950">
            {t('auth:pageTitle')}
          </h1>
          <p className="text-sm text-stone-600 leading-relaxed">
            {t('auth:pageSubtitle')}
          </p>
        </div>

        {firebaseReady ? (
          <div className="space-y-4">
            <button
              type="button"
              disabled={busy}
              onClick={handleGoogleSignIn}
              data-testid="google-signin-btn"
              className="w-full min-h-[52px] px-5 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 disabled:opacity-60 text-white font-bold text-sm flex items-center justify-center gap-2.5"
            >
              <LogIn className="w-4 h-4" />
              <span>{t('auth:continueGoogle')}</span>
            </button>
            <p className="text-xs text-stone-500">{t('auth:privacySummary')}</p>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-xs text-amber-950 space-y-1.5">
              <span className="inline-block px-2 py-0.5 rounded bg-amber-200 text-amber-950 font-bold text-[10px]">
                {t('common:demoBadge')}
              </span>
              <p>{t('auth:demoModeBanner')}</p>
            </div>

            <form onSubmit={handleDemoSubmit} className="space-y-4">
              <div>
                <label
                  htmlFor="demo-adult-name"
                  className="block text-xs font-bold text-stone-800 mb-1.5"
                >
                  {t('auth:demoNameLabel')}
                </label>
                <input
                  id="demo-adult-name"
                  data-testid="demo-name-input"
                  type="text"
                  value={demoName}
                  onChange={(e) => setDemoName(e.target.value)}
                  placeholder={t('auth:demoNamePlaceholder')}
                  className="w-full min-h-[48px] px-3.5 py-2.5 rounded-xl border border-stone-300 text-sm focus:outline-none focus:ring-2 focus:ring-teal-700"
                />
              </div>

              {error && (
                <p role="alert" className="text-xs font-semibold text-rose-700">
                  {error}
                </p>
              )}

              <button
                type="submit"
                data-testid="demo-signin-btn"
                className="w-full min-h-[52px] px-5 py-3 rounded-xl bg-teal-900 hover:bg-teal-950 text-white font-bold text-sm flex items-center justify-center gap-2"
              >
                <LogIn className="w-4 h-4" />
                <span>{t('auth:demoButton')}</span>
              </button>
            </form>

            <p className="text-xs text-stone-500 flex items-start gap-2">
              <ShieldCheck className="w-4 h-4 text-teal-800 shrink-0 mt-0.5" />
              <span>{t('auth:demoNote')}</span>
            </p>
          </div>
        )}
      </div>
    </div>
  );
};
