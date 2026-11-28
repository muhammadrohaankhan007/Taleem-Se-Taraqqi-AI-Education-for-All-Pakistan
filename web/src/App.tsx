import React, { useState } from 'react';
import { BrowserRouter, Routes, Route, Navigate, Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { LanguageProvider } from './context/LanguageProvider';
import { AuthProvider } from './context/AuthProvider';
import { useAuth } from './context/AuthContext';
import { AppHeader } from './components/AppHeader';
import { SpeechNoticeBadge } from './components/SpeechNoticeBadge';
import { LimitsModal } from './components/LimitsModal';
import { LandingScreen } from './screens/LandingScreen';
import { AuthScreen } from './screens/AuthScreen';
import { OnboardingScreen } from './screens/OnboardingScreen';
import { HomeHubScreen } from './screens/HomeHubScreen';
import { SettingsScreen } from './screens/SettingsScreen';
import { DistrictHubScreen } from './screens/DistrictHubScreen';
import { SubjectCurriculumScreen } from './screens/SubjectCurriculumScreen';
import { LessonPlayerScreen } from './screens/LessonPlayerScreen';
import { PlacementQuizScreen } from './screens/PlacementQuizScreen';
import { SpacedReviewScreen } from './screens/SpacedReviewScreen';
import { BusinessHubScreen } from './screens/BusinessHubScreen';
import { HealthHubScreen } from './screens/HealthHubScreen';

const RequireAuth: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, authReady } = useAuth();
  const { t } = useTranslation('common');
  if (!authReady) {
    return <div className="p-8 text-center text-sm text-stone-500">{t('loading')}</div>;
  }
  if (!user) {
    return <Navigate to="/auth" replace />;
  }
  return <>{children}</>;
};

const NotFoundScreen: React.FC = () => {
  const { t } = useTranslation('errors');
  return (
    <div className="max-w-lg mx-auto px-4 py-16 text-center space-y-4">
      <h1 className="text-2xl font-bold text-stone-950">{t('notFoundTitle')}</h1>
      <p className="text-sm text-stone-600">{t('notFoundBody')}</p>
      <Link
        to="/"
        className="inline-flex items-center justify-center px-5 py-3 rounded-xl bg-teal-900 text-white text-xs font-bold min-h-[44px]"
      >
        {t('goHome')}
      </Link>
    </div>
  );
};

const AppShell: React.FC = () => {
  const [isLimitsOpen, setIsLimitsOpen] = useState(false);

  return (
    <div className="min-h-screen flex flex-col bg-[#FAF8F4] text-stone-900">
      <AppHeader onOpenLimits={() => setIsLimitsOpen(true)} />
      <SpeechNoticeBadge />

      <main className="flex-1">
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

          <Route path="*" element={<NotFoundScreen />} />
        </Routes>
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
