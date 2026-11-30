import React, { Suspense, lazy, useState } from 'react';
import { BrowserRouter, Routes, Route, Navigate, Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { LanguageProvider } from './context/LanguageProvider';
import { AuthProvider } from './context/AuthProvider';
import { useAuth } from './context/AuthContext';
import { AppHeader } from './components/AppHeader';
import { SpeechNoticeBadge } from './components/SpeechNoticeBadge';
import { LimitsModal } from './components/LimitsModal';

const LandingScreen = lazy(() =>
  import('./screens/LandingScreen').then((m) => ({ default: m.LandingScreen })),
);
const AuthScreen = lazy(() =>
  import('./screens/AuthScreen').then((m) => ({ default: m.AuthScreen })),
);
const OnboardingScreen = lazy(() =>
  import('./screens/OnboardingScreen').then((m) => ({ default: m.OnboardingScreen })),
);
const HomeHubScreen = lazy(() =>
  import('./screens/HomeHubScreen').then((m) => ({ default: m.HomeHubScreen })),
);
const SettingsScreen = lazy(() =>
  import('./screens/SettingsScreen').then((m) => ({ default: m.SettingsScreen })),
);
const DistrictHubScreen = lazy(() =>
  import('./screens/DistrictHubScreen').then((m) => ({ default: m.DistrictHubScreen })),
);
const SubjectCurriculumScreen = lazy(() =>
  import('./screens/SubjectCurriculumScreen').then((m) => ({ default: m.SubjectCurriculumScreen })),
);
const LessonPlayerScreen = lazy(() =>
  import('./screens/LessonPlayerScreen').then((m) => ({ default: m.LessonPlayerScreen })),
);
const PlacementQuizScreen = lazy(() =>
  import('./screens/PlacementQuizScreen').then((m) => ({ default: m.PlacementQuizScreen })),
);
const SpacedReviewScreen = lazy(() =>
  import('./screens/SpacedReviewScreen').then((m) => ({ default: m.SpacedReviewScreen })),
);
const BusinessHubScreen = lazy(() =>
  import('./screens/BusinessHubScreen').then((m) => ({ default: m.BusinessHubScreen })),
);
const HealthHubScreen = lazy(() =>
  import('./screens/HealthHubScreen').then((m) => ({ default: m.HealthHubScreen })),
);
const DesignSystemScreen = import.meta.env.DEV
  ? lazy(() =>
      import('./screens/DesignSystemScreen').then((m) => ({ default: m.DesignSystemScreen })),
    )
  : null;

const RouteLoadingFallback: React.FC = () => {
  const { t } = useTranslation('common');
  return <div className="p-8 text-center type-small text-ink-muted">{t('loading')}</div>;
};

const RequireAuth: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, authReady } = useAuth();
  const { t } = useTranslation('common');
  if (!authReady) {
    return <div className="p-8 text-center type-small text-ink-muted">{t('loading')}</div>;
  }
  if (!user) {
    return <Navigate to="/auth" replace />;
  }
  return <>{children}</>;
};

const NotFoundScreen: React.FC = () => {
  const { t } = useTranslation('errors');
  return (
    <div className="container-reading py-16 text-center space-y-4">
      <h1 className="type-h2 text-ink">{t('notFoundTitle')}</h1>
      <p className="type-body text-ink-muted">{t('notFoundBody')}</p>
      <Link
        to="/"
        className="inline-flex items-center justify-center px-5 py-3 rounded-control bg-brand-700 hover:bg-brand-800 text-ink-inverse type-small font-semibold min-h-[48px]"
      >
        {t('goHome')}
      </Link>
    </div>
  );
};

const AppShell: React.FC = () => {
  const [isLimitsOpen, setIsLimitsOpen] = useState(false);

  return (
    <div className="min-h-screen flex flex-col bg-surface text-ink">
      <AppHeader onOpenLimits={() => setIsLimitsOpen(true)} />
      <SpeechNoticeBadge />

      <main className="flex-1">
        <Suspense fallback={<RouteLoadingFallback />}>
          <Routes>
            <Route path="/" element={<LandingScreen onOpenLimits={() => setIsLimitsOpen(true)} />} />
            <Route path="/auth" element={<AuthScreen />} />

            <Route
              path="/onboarding"
              element={
                <RequireAuth>
                  <Navigate to="/onboarding/language" replace />
                </RequireAuth>
              }
            />
            <Route
              path="/onboarding/:step"
              element={
                <RequireAuth>
                  <OnboardingScreen />
                </RequireAuth>
              }
            />
            <Route
              path="/home"
              element={
                <RequireAuth>
                  <HomeHubScreen />
                </RequireAuth>
              }
            />
            <Route
              path="/lessons"
              element={
                <RequireAuth>
                  <SubjectCurriculumScreen />
                </RequireAuth>
              }
            />
            <Route
              path="/curriculum/:subject"
              element={
                <RequireAuth>
                  <SubjectCurriculumScreen />
                </RequireAuth>
              }
            />
            <Route
              path="/lesson/:lessonId"
              element={
                <RequireAuth>
                  <LessonPlayerScreen />
                </RequireAuth>
              }
            />
            <Route
              path="/placement"
              element={
                <RequireAuth>
                  <PlacementQuizScreen />
                </RequireAuth>
              }
            />
            <Route
              path="/review"
              element={
                <RequireAuth>
                  <SpacedReviewScreen />
                </RequireAuth>
              }
            />
            <Route
              path="/district"
              element={
                <RequireAuth>
                  <DistrictHubScreen />
                </RequireAuth>
              }
            />
            <Route
              path="/business"
              element={
                <RequireAuth>
                  <BusinessHubScreen />
                </RequireAuth>
              }
            />
            <Route
              path="/health"
              element={
                <RequireAuth>
                  <HealthHubScreen />
                </RequireAuth>
              }
            />
            <Route
              path="/settings"
              element={
                <RequireAuth>
                  <SettingsScreen />
                </RequireAuth>
              }
            />

            {DesignSystemScreen && <Route path="/design" element={<DesignSystemScreen />} />}

            <Route path="*" element={<NotFoundScreen />} />
          </Routes>
        </Suspense>
      </main>

      <LimitsModal isOpen={isLimitsOpen} onClose={() => setIsLimitsOpen(false)} />
    </div>
  );
};

export function App() {
  return (
    <LanguageProvider>
      <AuthProvider>
        <BrowserRouter>
          <AppShell />
        </BrowserRouter>
      </AuthProvider>
    </LanguageProvider>
  );
}

export default App;
