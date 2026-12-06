import React, { useEffect, useState, useCallback, useMemo } from 'react';
import {
  type AuthUser,
  isFirebaseConfigured,
  signInWithDemo,
  signInWithGoogleProvider,
  signOutAll,
  subscribeAuthState,
} from '../services/auth';
import {
  type AccountData,
  type FamilyLearnerProfile,
  type FontStyle,
  type DigitStyle,
  MAX_FAMILY_PROFILES,
  localStorageAdapter,
  createEmptyAccountData,
} from '../services/accountStorage';
import type { Language } from '../types';
import { AuthContext, type AuthContextValue } from './AuthContext';

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [authReady, setAuthReady] = useState(false);
  const [accountData, setAccountData] = useState<AccountData | null>(null);
  const firebaseReady = isFirebaseConfigured();

  useEffect(() => {
    const unsub = subscribeAuthState((u) => {
      setUser(u);
      setAccountData(u ? localStorageAdapter.load(u.uid) : null);
      setAuthReady(true);
    });
    return unsub;
  }, []);

  const persist = useCallback((next: AccountData) => {
    localStorageAdapter.save(next);
    setAccountData(next);
  }, []);

  const signInGoogle = useCallback(async () => {
    const u = await signInWithGoogleProvider();
    setUser(u);
    setAccountData(localStorageAdapter.load(u.uid));
    return u;
  }, []);

  const signInDemo = useCallback((displayName: string) => {
    const u = signInWithDemo(displayName);
    setUser(u);
    setAccountData(localStorageAdapter.load(u.uid));
    return u;
  }, []);

  const signOut = useCallback(async () => {
    await signOutAll();
    setUser(null);
    setAccountData(null);
  }, []);

  const createProfile = useCallback(
    (input: {
      name: string;
      role: FamilyLearnerProfile['role'];
      avatar: string;
      language: Language;
      guardianConsentGiven: boolean;
    }): FamilyLearnerProfile | null => {
      if (!user) return null;
      const current = accountData ?? createEmptyAccountData(user.uid);
      if (current.profiles.length >= MAX_FAMILY_PROFILES) return null;
      const profile: FamilyLearnerProfile = {
        id: `prof_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
        name: input.name.trim(),
        role: input.role,
        avatar: input.avatar,
        language: input.language,
        guardianConsentGiven: input.guardianConsentGiven,
        provinceId: null,
        districtId: null,
        tehsil: '',
        livelihoods: [],
        onboardingComplete: false,
        stars: 0,
        createdAt: new Date().toISOString(),
      };
      const next: AccountData = {
        ...current,
        profiles: [...current.profiles, profile],
        activeProfileId: profile.id,
      };
      persist(next);
      return profile;
    },
    [user, accountData, persist],
  );

  const selectProfile = useCallback(
    (profileId: string) => {
      if (!accountData) return;
      if (!accountData.profiles.some((p) => p.id === profileId)) return;
      persist({ ...accountData, activeProfileId: profileId });
    },
    [accountData, persist],
  );

  const updateActiveProfile = useCallback(
    (patch: Partial<FamilyLearnerProfile>) => {
      if (!accountData || !accountData.activeProfileId) return;
      const nextProfiles = accountData.profiles.map((p) =>
        p.id === accountData.activeProfileId ? { ...p, ...patch } : p,
      );
      persist({ ...accountData, profiles: nextProfiles });
    },
    [accountData, persist],
  );

  const setFontStyle = useCallback(
    (fontStyle: FontStyle) => {
      if (!accountData) return;
      persist({ ...accountData, fontStyle });
    },
    [accountData, persist],
  );

  const setDigitStyle = useCallback(
    (digitStyle: DigitStyle) => {
      if (!accountData) return;
      persist({ ...accountData, digitStyle });
    },
    [accountData, persist],
  );

  const exportMyData = useCallback(() => {
    if (!user) return '{}';
    return localStorageAdapter.exportJson(user.uid);
  }, [user]);

  const deleteMyData = useCallback(async () => {
    if (user) {
      localStorageAdapter.remove(user.uid);
    }
    await signOutAll();
    setUser(null);
    setAccountData(null);
  }, [user]);

  const activeProfile = useMemo(() => {
    if (!accountData || accountData.profiles.length === 0) return null;
    return (
      accountData.profiles.find((p) => p.id === accountData.activeProfileId) ??
      accountData.profiles[0]
    );
  }, [accountData]);

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      authReady,
      firebaseReady,
      accountData,
      activeProfile,
      signInGoogle,
      signInDemo,
      signOut,
      createProfile,
      selectProfile,
      updateActiveProfile,
      setFontStyle,
      setDigitStyle,
      exportMyData,
      deleteMyData,
    }),
    [
      user,
      authReady,
      firebaseReady,
      accountData,
      activeProfile,
      signInGoogle,
      signInDemo,
      signOut,
      createProfile,
      selectProfile,
      updateActiveProfile,
      setFontStyle,
      setDigitStyle,
      exportMyData,
      deleteMyData,
    ],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};
