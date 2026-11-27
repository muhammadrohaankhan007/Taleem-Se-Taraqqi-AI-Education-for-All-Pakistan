import { initializeApp, getApps, type FirebaseApp } from 'firebase/app';
import {
  getAuth,
  GoogleAuthProvider,
  signInWithPopup,
  signInWithRedirect,
  signOut as fbSignOut,
  onAuthStateChanged,
  type Auth,
} from 'firebase/auth';

export interface AuthUser {
  uid: string;
  displayName: string;
  email: string | null;
  photoURL: string | null;
  provider: 'google' | 'demo';
}

const DEMO_SESSION_KEY = 'tst_demo_auth_session_v2';

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY as string | undefined,
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN as string | undefined,
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID as string | undefined,
  appId: import.meta.env.VITE_FIREBASE_APP_ID as string | undefined,
};

export function isFirebaseConfigured(): boolean {
  return Boolean(
    firebaseConfig.apiKey &&
      firebaseConfig.authDomain &&
      firebaseConfig.projectId &&
      firebaseConfig.appId,
  );
}

let cachedAuth: Auth | null = null;

function getFirebaseAuth(): Auth | null {
  if (!isFirebaseConfigured()) return null;
  if (cachedAuth) return cachedAuth;
  const app: FirebaseApp =
    getApps().length > 0 ? getApps()[0] : initializeApp(firebaseConfig);
  cachedAuth = getAuth(app);
  return cachedAuth;
}

export function getDemoSession(): AuthUser | null {
  try {
    const raw = localStorage.getItem(DEMO_SESSION_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as AuthUser;
    if (parsed && parsed.uid && parsed.provider === 'demo') return parsed;
  } catch {
    // ignore storage errors
  }
  return null;
}

export function signInWithDemo(displayName: string): AuthUser {
  const cleanName = displayName.trim() || 'Demo Family Account';
  const slug = cleanName
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '_')
    .replace(/^_|_$/g, '')
    .slice(0, 24) || 'family';
  const user: AuthUser = {
    uid: `demo_${slug}`,
    displayName: cleanName,
    email: null,
    photoURL: null,
    provider: 'demo',
  };
  try {
    localStorage.setItem(DEMO_SESSION_KEY, JSON.stringify(user));
  } catch {
    // non-fatal
  }
  return user;
}

export async function signInWithGoogleProvider(): Promise<AuthUser> {
  const auth = getFirebaseAuth();
  if (!auth) {
    throw new Error('FIREBASE_NOT_CONFIGURED');
  }
  const provider = new GoogleAuthProvider();
  provider.setCustomParameters({ prompt: 'select_account' });
  try {
    const result = await signInWithPopup(auth, provider);
    const u = result.user;
    return {
      uid: u.uid,
      displayName: u.displayName || 'Family Account',
      email: u.email,
      photoURL: u.photoURL,
      provider: 'google',
    };
  } catch (err: unknown) {
    const code = (err as { code?: string })?.code;
    if (code === 'auth/popup-blocked' || code === 'auth/operation-not-supported-in-this-environment') {
      await signInWithRedirect(auth, provider);
      throw new Error('REDIRECT_STARTED');
    }
    throw err;
  }
}

export async function signOutAll(): Promise<void> {
  try {
    localStorage.removeItem(DEMO_SESSION_KEY);
  } catch {
    // ignore
  }
  const auth = getFirebaseAuth();
  if (auth && auth.currentUser) {
    await fbSignOut(auth);
  }
}

export function subscribeAuthState(callback: (user: AuthUser | null) => void): () => void {
  const auth = getFirebaseAuth();
  if (!auth) {
    callback(getDemoSession());
    return () => {};
  }
  return onAuthStateChanged(auth, (fbUser) => {
    if (fbUser) {
      callback({
        uid: fbUser.uid,
        displayName: fbUser.displayName || 'Family Account',
        email: fbUser.email,
        photoURL: fbUser.photoURL,
        provider: 'google',
      });
    } else {
      callback(getDemoSession());
    }
  });
}
