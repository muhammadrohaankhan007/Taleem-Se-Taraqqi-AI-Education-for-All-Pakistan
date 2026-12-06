import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { Button, Card, Input, Notice } from '../components/ui';
import { VoiceGuideBar } from '../components/VoiceGuideBar';
import { useVoiceGuide } from '../hooks/useVoiceGuide';
import { ShieldCheck, ArrowLeft, LogIn } from 'lucide-react';

export const AuthScreen: React.FC = () => {
  const { t } = useTranslation(['auth', 'common', 'errors']);
  const { firebaseReady, signInGoogle, signInDemo } = useAuth();
  const { speakGuidance, autoGuide, muted } = useVoiceGuide();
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
    <div className="container-reading py-10 space-y-6">
      <Link
        to="/"
        className="inline-flex items-center gap-1.5 type-small font-semibold text-ink-muted hover:text-brand-700 min-h-[44px]"
      >
        <ArrowLeft strokeWidth={1.75} className="w-4 h-4 rtl:rotate-180" />
        <span>{t('auth:backToLanding')}</span>
      </Link>

      <Card className="space-y-6">
        <div className="space-y-2">
          <h1 data-testid="auth-heading" className="type-h2 text-ink">
            {t('auth:pageTitle')}
          </h1>
          <p className="type-small text-ink-muted">{t('auth:pageSubtitle')}</p>
        </div>

        <VoiceGuideBar guidanceKey="auth.screen_enter" testId="auth-voice-guide" />

        {firebaseReady ? (
          <div className="space-y-4">
            <Button
              variant="primary"
              fullWidth
              disabled={busy}
              onClick={handleGoogleSignIn}
              data-testid="google-signin-btn"
            >
              <LogIn strokeWidth={1.75} className="w-4 h-4" />
              <span>{t('auth:continueGoogle')}</span>
            </Button>
            <p className="type-caption text-ink-muted">{t('auth:privacySummary')}</p>
          </div>
        ) : (
          <div className="space-y-5">
            <Notice tone="warning" title={t('common:demoBadge')}>
              <p>{t('auth:demoModeBanner')}</p>
            </Notice>

            <form onSubmit={handleDemoSubmit} className="space-y-4">
              <Input
                id="demo-adult-name"
                data-testid="demo-name-input"
                type="text"
                label={t('auth:demoNameLabel')}
                value={demoName}
                onFocus={() => {
                  if (autoGuide && !muted) {
                    void speakGuidance('auth.login_guide');
                  }
                }}
                onChange={(e) => setDemoName(e.target.value)}
                placeholder={t('auth:demoNamePlaceholder')}
                errorText={error ?? undefined}
              />

              <Button
                type="submit"
                variant="primary"
                fullWidth
                data-testid="demo-signin-btn"
              >
                <LogIn strokeWidth={1.75} className="w-4 h-4" />
                <span>{t('auth:demoButton')}</span>
              </Button>
            </form>

            <p className="type-caption text-ink-muted flex items-start gap-2">
              <ShieldCheck strokeWidth={1.75} className="w-4 h-4 text-brand-700 shrink-0 mt-0.5" />
              <span>{t('auth:demoNote')}</span>
            </p>
          </div>
        )}
      </Card>
    </div>
  );
};
