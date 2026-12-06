import { createContext, useContext } from 'react';
import type { AuthUser } from '../services/auth';
import type {
  AccountData,
  FamilyLearnerProfile,
  FontStyle,
  DigitStyle,
} from '../services/accountStorage';
import type { Language } from '../types';

export interface AuthContextValue {
  user: AuthUser | null;
  authReady: boolean;
  firebaseReady: boolean;
  accountData: AccountData | null;
  activeProfile: FamilyLearnerProfile | null;
  signInGoogle: () => Promise<AuthUser>;
  signInDemo: (displayName: string) => AuthUser;
  signOut: () => Promise<void>;
  createProfile: (input: {
    name: string;
    role: FamilyLearnerProfile['role'];
    avatar: string;
    language: Language;
    guardianConsentGiven: boolean;
  }) => FamilyLearnerProfile | null;
  selectProfile: (profileId: string) => void;
  updateActiveProfile: (patch: Partial<FamilyLearnerProfile>) => void;
  setFontStyle: (style: FontStyle) => void;
  setDigitStyle: (style: DigitStyle) => void;
  exportMyData: () => string;
  deleteMyData: () => Promise<void>;
}

export const AuthContext = createContext<AuthContextValue | null>(null);

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside <AuthProvider>');
  return ctx;
}
