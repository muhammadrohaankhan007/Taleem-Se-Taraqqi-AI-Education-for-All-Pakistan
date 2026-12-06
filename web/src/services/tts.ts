import type { Language } from '../types';
import { translitToDevanagari } from './translit';

export type VoiceStatus = 'native' | 'fallback' | 'none';
export type ReadingMode = 'native' | 'hindi' | 'indian_en';
export type VoiceGroupKey = 'ur' | 'sd' | 'hi' | 'en';

export interface VoicePreferences {
  mode: ReadingMode;
  rate: number; // 0.6 .. 1.2
  voiceURI?: string;
}

export interface SpeechHint {
  hi?: string;
  en?: string;
}

export interface SpeakOptions {
  speechHint?: SpeechHint;
  onEnd?: () => void;
}

export interface SpeakResult {
  status: VoiceStatus;
  usedMode: ReadingMode;
  spokenText: string;
  voiceLang: string;
  voiceName?: string;
  usedApproximateFallback: boolean;
  provider?: 'remote' | 'browser' | 'text_only';
  error?: string;
}

export interface VoiceLike {
  name: string;
  lang: string;
  voiceURI: string;
}

export interface GroupedVoices {
  ur: VoiceLike[];
  sd: VoiceLike[];
  hi: VoiceLike[];
  en: VoiceLike[];
}

type Listener = () => void;

const PREF_STORAGE_PREFIX = 'tst_voice_prefs_v1_';
const GLOBAL_MUTE_KEY = 'tst_voice_guide_muted_v1';
const DEFAULT_PREFS: VoicePreferences = { mode: 'native', rate: 0.94 };
const ALLOWED_EN_PREFIXES = ['en-in', 'en-pk', 'en-gb', 'en-us'];

const NATURAL_VOICE_HINTS = [
  'natural',
  'neural',
  'google',
  'samantha',
  'rishi',
  'veena',
  'heera',
  'neerja',
  'ravi',
  'aria',
  'jenny',
  'sonia',
];
const HARSH_VOICE_HINTS = ['espeak', 'david', 'zira', 'mark', 'robotic'];

function voiceQualityPenalty(name: string): number {
  const lower = name.toLowerCase();
  if (NATURAL_VOICE_HINTS.some((h) => lower.includes(h))) return 0;
  if (HARSH_VOICE_HINTS.some((h) => lower.includes(h))) return 2;
  return 1;
}

/**
 * Splits long text into natural sentence/clause chunks so browser speechSynthesis
 * speaks more smoothly without choppy clipping.
 */
export function splitIntoNaturalClauses(text: string, maxChars = 140): string[] {
  const cleaned = text.replace(/\s+/g, ' ').trim();
  if (!cleaned) return [];
  if (cleaned.length <= maxChars) return [cleaned];

  const rawParts = cleaned
    .split(/(?<=[.!?۔؟؛\n])\s+/)
    .map((p) => p.trim())
    .filter(Boolean);

  const chunks: string[] = [];
  for (const part of rawParts) {
    if (part.length <= maxChars) {
      chunks.push(part);
      continue;
    }
    const subParts = part.split(/(?<=[,،;])\s+/).map((p) => p.trim()).filter(Boolean);
    let current = '';
    for (const sub of subParts) {
      if (!current) {
        current = sub;
      } else if (current.length + sub.length + 1 <= maxChars) {
        current = `${current} ${sub}`;
      } else {
        chunks.push(current);
        current = sub;
      }
    }
    if (current) chunks.push(current);
  }
  return chunks.length > 0 ? chunks : [cleaned];
}

function normLang(langTag: string): string {
  return langTag.toLowerCase().replace('_', '-');
}

export function groupSupportedVoices<T extends VoiceLike>(voices: T[]): {
  ur: T[];
  sd: T[];
  hi: T[];
  en: T[];
} {
  const ur: T[] = [];
  const sd: T[] = [];
  const hi: T[] = [];
  const en: T[] = [];

  for (const v of voices) {
    const tag = normLang(v.lang);
    if (tag.startsWith('ur')) {
      ur.push(v);
    } else if (tag.startsWith('sd')) {
      sd.push(v);
    } else if (tag === 'hi-in' || tag === 'hi') {
      hi.push(v);
    } else if (ALLOWED_EN_PREFIXES.some((p) => tag.startsWith(p))) {
      en.push(v);
    }
  }

  // Sort English voices: prefer en-IN / en-PK first, and within each locale prefer smoother natural voices over harsh defaults
  en.sort((a, b) => {
    const rank = (tag: string) => {
      const n = normLang(tag);
      if (n.startsWith('en-in')) return 0;
      if (n.startsWith('en-pk')) return 1;
      if (n.startsWith('en-gb')) return 2;
      return 3;
    };
    const localeDiff = rank(a.lang) - rank(b.lang);
    if (localeDiff !== 0) return localeDiff;
    return voiceQualityPenalty(a.name) - voiceQualityPenalty(b.name);
  });

  return { ur, sd, hi, en };
}

export function selectVoiceForMode<T extends VoiceLike>(
  lang: Language,
  mode: ReadingMode,
  voices: T[],
  preferredVoiceURI?: string,
): { voice?: T; status: VoiceStatus; effectiveMode: ReadingMode } {
  const grouped = groupSupportedVoices(voices);
  const allSupported = [...grouped.ur, ...grouped.sd, ...grouped.hi, ...grouped.en];

  if (preferredVoiceURI) {
    const explicit = allSupported.find((v) => v.voiceURI === preferredVoiceURI);
    if (explicit) {
      const n = normLang(explicit.lang);
      const isNative = n.startsWith(lang);
      const effectiveMode: ReadingMode = n.startsWith('hi')
        ? 'hindi'
        : n.startsWith('en-in') || n.startsWith('en-pk')
        ? 'indian_en'
        : 'native';
      return { voice: explicit, status: isNative ? 'native' : 'fallback', effectiveMode };
    }
  }

  if (mode === 'hindi' && (lang === 'ur' || lang === 'sd')) {
    if (grouped.hi[0]) {
      return { voice: grouped.hi[0], status: 'fallback', effectiveMode: 'hindi' };
    }
    // Fall back to native if Hindi voice is absent
    const nat = lang === 'ur' ? grouped.ur[0] : grouped.sd[0];
    if (nat) return { voice: nat, status: 'native', effectiveMode: 'native' };
    return { status: 'none', effectiveMode: 'hindi' };
  }

  if (mode === 'indian_en' && lang === 'en') {
    const preferred =
      grouped.en.find((v) => normLang(v.lang).startsWith('en-in')) ??
      grouped.en.find((v) => normLang(v.lang).startsWith('en-pk')) ??
      grouped.en.find((v) => normLang(v.lang).startsWith('en-gb')) ??
      grouped.en[0];
    if (preferred) {
      return { voice: preferred, status: 'native', effectiveMode: 'indian_en' };
    }
    return { status: 'none', effectiveMode: 'indian_en' };
  }

  // Default 'native' mode
  if (lang === 'en') {
    const enVoice =
      grouped.en.find((v) => normLang(v.lang).startsWith('en-in')) ??
      grouped.en[0] ??
      voices.find((v) => normLang(v.lang).startsWith('en'));
    if (enVoice) return { voice: enVoice, status: 'native', effectiveMode: 'native' };
    return { status: 'none', effectiveMode: 'native' };
  }

  if (lang === 'ur') {
    if (grouped.ur[0]) return { voice: grouped.ur[0], status: 'native', effectiveMode: 'native' };
    if (grouped.hi[0]) return { voice: grouped.hi[0], status: 'fallback', effectiveMode: 'hindi' };
    return { status: 'none', effectiveMode: 'native' };
  }

  // Sindhi
  if (grouped.sd[0]) return { voice: grouped.sd[0], status: 'native', effectiveMode: 'native' };
  if (grouped.ur[0]) return { voice: grouped.ur[0], status: 'fallback', effectiveMode: 'native' };
  if (grouped.hi[0]) return { voice: grouped.hi[0], status: 'fallback', effectiveMode: 'hindi' };
  return { status: 'none', effectiveMode: 'native' };
}

class TtsService {
  private synth: SpeechSynthesis | null = null;
  private voices: SpeechSynthesisVoice[] = [];
  private listeners = new Set<Listener>();
  private profileKey = 'default';
  private prefs: VoicePreferences = { ...DEFAULT_PREFS };
  private snapshotVersion = 0;
  private remoteEndpoint: string | null = null;
  private activeAudio: HTMLAudioElement | null = null;
  private activeAbort: AbortController | null = null;
  private activeObjectUrl: string | null = null;
  private muted = false;

  constructor() {
    this.loadPrefsFromStorage();
    try {
      if (typeof localStorage !== 'undefined') {
        this.muted = localStorage.getItem(GLOBAL_MUTE_KEY) === 'true';
      }
    } catch {
      this.muted = false;
    }
    try {
      const envEndpoint = (import.meta as { env?: Record<string, string | undefined> }).env
        ?.VITE_TTS_ENDPOINT;
      this.remoteEndpoint = envEndpoint?.trim() || null;
    } catch {
      this.remoteEndpoint = null;
    }
    try {
      if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
        this.synth = window.speechSynthesis;
        this.loadVoices();
        this.synth.addEventListener?.('voiceschanged', () => {
          this.loadVoices();
          this.notify();
        });
      }
    } catch {
      this.synth = null;
    }
  }

  public setRemoteEndpoint(url: string | null) {
    this.remoteEndpoint = url?.trim() || null;
    this.notify();
  }

  public getRemoteEndpoint(): string | null {
    return this.remoteEndpoint;
  }

  public isMuted(): boolean {
    return this.muted;
  }

  public setMuted(next: boolean) {
    this.muted = next;
    try {
      if (typeof localStorage !== 'undefined') {
        localStorage.setItem(GLOBAL_MUTE_KEY, String(next));
      }
    } catch {
      // ignore
    }
    if (next) {
      this.cancel();
    }
    this.notify();
  }

  private notify() {
    this.snapshotVersion += 1;
    this.listeners.forEach((fn) => fn());
  }

  public getSnapshotVersion(): number {
    return this.snapshotVersion;
  }

  private storageKey(): string {
    return `${PREF_STORAGE_PREFIX}${this.profileKey}`;
  }

  private loadPrefsFromStorage() {
    try {
      if (typeof localStorage === 'undefined') return;
      const raw = localStorage.getItem(this.storageKey());
      if (!raw) {
        this.prefs = { ...DEFAULT_PREFS };
        return;
      }
      const parsed = JSON.parse(raw) as Partial<VoicePreferences>;
      const mode: ReadingMode =
        parsed.mode === 'hindi' || parsed.mode === 'indian_en' ? parsed.mode : 'native';
      const rate =
        typeof parsed.rate === 'number' && parsed.rate >= 0.6 && parsed.rate <= 1.2
          ? parsed.rate
          : DEFAULT_PREFS.rate;
      this.prefs = {
        mode,
        rate,
        voiceURI: typeof parsed.voiceURI === 'string' ? parsed.voiceURI : undefined,
      };
    } catch {
      this.prefs = { ...DEFAULT_PREFS };
    }
  }

  public setActiveProfileKey(profileId: string | null | undefined) {
    const next = profileId || 'default';
    if (next === this.profileKey) return;
    this.profileKey = next;
    this.loadPrefsFromStorage();
    this.notify();
  }

  public getPreferences(): VoicePreferences {
    return this.prefs;
  }

  public setPreferences(update: Partial<VoicePreferences>) {
    const nextRate =
      typeof update.rate === 'number'
        ? Math.min(1.2, Math.max(0.6, Math.round(update.rate * 10) / 10))
        : this.prefs.rate;
    this.prefs = {
      ...this.prefs,
      ...update,
      rate: nextRate,
    };
    try {
      if (typeof localStorage !== 'undefined') {
        localStorage.setItem(this.storageKey(), JSON.stringify(this.prefs));
      }
    } catch {
      // ignore storage errors
    }
    this.notify();
  }

  private loadVoices() {
    try {
      if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
        this.synth = window.speechSynthesis;
      }
      this.voices = this.synth?.getVoices() ?? [];
    } catch {
      this.voices = [];
    }
  }

  public getVoices(): SpeechSynthesisVoice[] {
    this.loadVoices();
    return this.voices;
  }

  public getGroupedVoices(): GroupedVoices {
    return groupSupportedVoices(this.getVoices());
  }

  public getVoiceStatus(lang: Language): VoiceStatus {
    if (this.remoteEndpoint) return 'native';
    const voices = this.getVoices();
    if (!this.synth || voices.length === 0) return 'none';
    const picked = selectVoiceForMode(lang, this.prefs.mode, voices, this.prefs.voiceURI);
    return picked.status;
  }

  public hasVoiceFor(lang: Language): boolean {
    return this.getVoiceStatus(lang) === 'native';
  }

  public subscribe(fn: Listener): () => void {
    this.listeners.add(fn);
    return () => {
      this.listeners.delete(fn);
    };
  }

  public speakWithResult(text: string, lang: Language, options?: SpeakOptions): SpeakResult {
    if (this.muted) {
      this.cancel();
      options?.onEnd?.();
      return {
        status: 'none',
        usedMode: this.prefs.mode,
        spokenText: text,
        voiceLang: lang,
        usedApproximateFallback: false,
        provider: 'text_only',
      };
    }

    const voices = this.getVoices();
    const picked = selectVoiceForMode(lang, this.prefs.mode, voices, this.prefs.voiceURI);

    if (!this.synth || picked.status === 'none' || !text.trim()) {
      options?.onEnd?.();
      return {
        status: 'none',
        usedMode: this.prefs.mode,
        spokenText: text,
        voiceLang: lang,
        usedApproximateFallback: false,
        provider: 'text_only',
      };
    }

    let spokenText = text;
    let usedApproximateFallback = false;

    if (picked.effectiveMode === 'hindi' && (lang === 'ur' || lang === 'sd')) {
      if (options?.speechHint?.hi?.trim()) {
        spokenText = options.speechHint.hi.trim();
        usedApproximateFallback = true;
      } else {
        spokenText = translitToDevanagari(text, lang);
        usedApproximateFallback = true;
      }
    } else if (lang === 'en' && options?.speechHint?.en?.trim()) {
      spokenText = options.speechHint.en.trim();
    }

    const voiceLang = picked.voice?.lang ?? (lang === 'en' ? 'en-IN' : lang === 'ur' ? 'ur-PK' : 'sd-PK');

    try {
      this.synth.cancel();
      const clauses = splitIntoNaturalClauses(spokenText);
      clauses.forEach((clause, idx) => {
        const utterance = new SpeechSynthesisUtterance(clause);
        utterance.rate = this.prefs.rate;
        utterance.pitch = 0.98;
        utterance.lang = voiceLang;
        if (picked.voice) {
          utterance.voice = picked.voice;
        }
        const isLast = idx === clauses.length - 1;
        if (options?.onEnd && isLast) {
          utterance.onend = () => options.onEnd?.();
          utterance.onerror = () => options.onEnd?.();
        } else {
          utterance.onerror = () => undefined;
        }
        this.synth!.speak(utterance);
      });
      return {
        status: picked.status,
        usedMode: picked.effectiveMode,
        spokenText,
        voiceLang,
        voiceName: picked.voice?.name,
        usedApproximateFallback,
        provider: 'browser',
      };
    } catch (err: unknown) {
      options?.onEnd?.();
      return {
        status: 'none',
        usedMode: picked.effectiveMode,
        spokenText,
        voiceLang,
        usedApproximateFallback,
        provider: 'text_only',
        error: err instanceof Error ? err.message : 'Speech synthesis unavailable',
      };
    }
  }

  /**
   * Error-safe async speech pipeline:
   * 1. If VITE_TTS_ENDPOINT (e.g. local Piper / Meta MMS VITS server) is configured,
   *    requests synthesized audio with a 3.5s timeout.
   * 2. On any network, HTTP, timeout, or audio playback failure, gracefully falls back
   *    to browser speechSynthesis (and then text-only) without ever throwing.
   */
  public async speakAsync(
    text: string,
    lang: Language,
    options?: SpeakOptions,
  ): Promise<SpeakResult> {
    this.cancel();
    if (this.muted || !text.trim()) {
      options?.onEnd?.();
      return {
        status: 'none',
        usedMode: this.prefs.mode,
        spokenText: text,
        voiceLang: lang,
        usedApproximateFallback: false,
        provider: 'text_only',
      };
    }

    let remoteError: string | undefined;

    if (this.remoteEndpoint && typeof fetch === 'function') {
      const controller = typeof AbortController !== 'undefined' ? new AbortController() : null;
      this.activeAbort = controller;
      const timer = controller ? setTimeout(() => controller.abort(), 3500) : null;

      try {
        const response = await fetch(this.remoteEndpoint, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            text,
            lang,
            rate: this.prefs.rate,
          }),
          signal: controller?.signal,
        });

        if (!response.ok) {
          throw new Error(`TTS endpoint HTTP ${response.status}`);
        }

        const blob = await response.blob();
        if (typeof Audio === 'undefined' || typeof URL === 'undefined' || !URL.createObjectURL) {
          throw new Error('Browser Audio playback unavailable');
        }

        const url = URL.createObjectURL(blob);
        this.activeObjectUrl = url;
        const audio = new Audio(url);
        audio.playbackRate = this.prefs.rate;
        this.activeAudio = audio;

        const cleanup = () => {
          if (this.activeObjectUrl === url) {
            try {
              URL.revokeObjectURL(url);
            } catch {
              // ignore
            }
            this.activeObjectUrl = null;
          }
          if (this.activeAudio === audio) {
            this.activeAudio = null;
          }
          options?.onEnd?.();
        };

        audio.onended = cleanup;
        audio.onerror = cleanup;
        await audio.play();

        return {
          status: 'native',
          usedMode: 'native',
          spokenText: text,
          voiceLang: lang === 'en' ? 'en-PK' : lang === 'ur' ? 'ur-PK' : 'sd-PK',
          voiceName: 'Local Open-Source TTS',
          usedApproximateFallback: false,
          provider: 'remote',
        };
      } catch (err: unknown) {
        remoteError = err instanceof Error ? err.message : 'Remote TTS unavailable';
      } finally {
        if (timer) clearTimeout(timer);
        if (this.activeAbort === controller) {
          this.activeAbort = null;
        }
      }
    }

    const browserResult = this.speakWithResult(text, lang, options);
    return {
      ...browserResult,
      provider: browserResult.status === 'none' ? 'text_only' : 'browser',
      error: browserResult.error ?? remoteError,
    };
  }

  public speak(
    text: string,
    lang: Language,
    onEndOrOptions?: (() => void) | SpeakOptions,
  ): VoiceStatus {
    const opts: SpeakOptions | undefined =
      typeof onEndOrOptions === 'function' ? { onEnd: onEndOrOptions } : onEndOrOptions;
    return this.speakWithResult(text, lang, opts).status;
  }

  public cancel() {
    try {
      this.activeAbort?.abort();
    } catch {
      // ignore
    }
    this.activeAbort = null;

    try {
      if (this.activeAudio) {
        this.activeAudio.pause();
        this.activeAudio.currentTime = 0;
      }
    } catch {
      // ignore
    }
    this.activeAudio = null;

    if (this.activeObjectUrl) {
      try {
        URL.revokeObjectURL(this.activeObjectUrl);
      } catch {
        // ignore
      }
      this.activeObjectUrl = null;
    }

    try {
      if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
        this.synth = window.speechSynthesis;
      }
      this.synth?.cancel();
    } catch {
      // ignore
    }
  }

  public stop() {
    this.cancel();
  }
}

export const tts = new TtsService();
