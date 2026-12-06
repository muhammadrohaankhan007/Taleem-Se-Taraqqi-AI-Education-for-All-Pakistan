import { useCallback, useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { useLanguage } from '../context/LanguageContext';
import { composeGuidanceText, type GuidanceKey } from '../data/voiceGuidance';
import { tts, type VoiceStatus } from '../services/tts';

const AUTO_KEY = 'tst_voice_guide_auto_v1';

function readBool(key: string, fallback: boolean): boolean {
  try {
    if (typeof localStorage === 'undefined') return fallback;
    const raw = localStorage.getItem(key);
    if (raw === 'true') return true;
    if (raw === 'false') return false;
    return fallback;
  } catch {
    return fallback;
  }
}

function writeBool(key: string, value: boolean) {
  try {
    if (typeof localStorage !== 'undefined') {
      localStorage.setItem(key, String(value));
    }
  } catch {
    // ignore storage errors
  }
}

export interface UseVoiceGuideResult {
  speakGuidance: (key: GuidanceKey, extraContext?: string) => Promise<void>;
  stop: () => void;
  isSpeaking: boolean;
  activeKey: GuidanceKey | null;
  status: VoiceStatus;
  provider: 'remote' | 'browser' | 'text_only';
  usedApproximateFallback: boolean;
  lastError: string | null;
  transcript: string;
  muted: boolean;
  setMuted: (next: boolean) => void;
  autoGuide: boolean;
  setAutoGuide: (next: boolean) => void;
}

/**
 * Error-safe trilingual explanatory voice guide hook.
 * Automatically cancels queued speech on route changes, language switches, or unmount.
 */
export function useVoiceGuide(): UseVoiceGuideResult {
  const { lang, muted, setMuted: setGlobalMuted } = useLanguage();
  const location = useLocation();

  const [isSpeaking, setIsSpeaking] = useState(false);
  const [activeKey, setActiveKey] = useState<GuidanceKey | null>(null);
  const [status, setStatus] = useState<VoiceStatus>(() => tts.getVoiceStatus(lang));
  const [provider, setProvider] = useState<'remote' | 'browser' | 'text_only'>('text_only');
  const [usedApproximateFallback, setUsedApproximateFallback] = useState(false);
  const [lastError, setLastError] = useState<string | null>(null);
  const [transcript, setTranscript] = useState('');
  const [autoGuide, setAutoGuideState] = useState<boolean>(() => readBool(AUTO_KEY, false));

  const setMuted = useCallback(
    (next: boolean) => {
      setGlobalMuted(next);
      if (next) {
        setIsSpeaking(false);
      }
    },
    [setGlobalMuted],
  );

  const setAutoGuide = useCallback((next: boolean) => {
    setAutoGuideState(next);
    writeBool(AUTO_KEY, next);
  }, []);

  const stop = useCallback(() => {
    tts.cancel();
    setIsSpeaking(false);
  }, []);

  // Cancel stale audio immediately on route change or language switch
  useEffect(() => {
    tts.cancel();
    return () => {
      tts.cancel();
    };
  }, [location.pathname, lang]);

  const speakGuidance = useCallback(
    async (key: GuidanceKey, extraContext?: string) => {
      const captionText = composeGuidanceText(key, lang, extraContext);
      setActiveKey(key);
      setTranscript(captionText);
      setLastError(null);

      if (muted) {
        tts.cancel();
        setIsSpeaking(false);
        setStatus(tts.getVoiceStatus(lang));
        setProvider('text_only');
        return;
      }

      // Spoken voice guidance speaks reliably in English, or via VITE_TTS_ENDPOINT / verified native ur/sd voice.
      // Never force broken robotic browser speech when a device lacks a working ur/sd voice.
      const hasRemoteTts = Boolean(tts.getRemoteEndpoint());
      if (lang !== 'en' && !hasRemoteTts && !tts.hasVoiceFor(lang)) {
        tts.cancel();
        setIsSpeaking(false);
        setStatus('none');
        setProvider('text_only');
        setUsedApproximateFallback(false);
        return;
      }

      setIsSpeaking(true);
      try {
        const res = await tts.speakAsync(captionText, lang, {
          onEnd: () => setIsSpeaking(false),
        });
        setStatus(res.status);
        setProvider(res.provider ?? (res.status === 'none' ? 'text_only' : 'browser'));
        setUsedApproximateFallback(res.usedApproximateFallback);
        if (res.error) {
          setLastError(res.error);
        }
        if (res.status === 'none') {
          setIsSpeaking(false);
        }
      } catch (err: unknown) {
        tts.cancel();
        setIsSpeaking(false);
        setStatus('none');
        setProvider('text_only');
        setLastError(err instanceof Error ? err.message : 'Voice guide unavailable');
      }
    },
    [lang, muted],
  );

  return {
    speakGuidance,
    stop,
    isSpeaking,
    activeKey,
    status,
    provider,
    usedApproximateFallback,
    lastError,
    transcript,
    muted,
    setMuted,
    autoGuide,
    setAutoGuide,
  };
}
