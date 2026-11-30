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
const DEFAULT_PREFS: VoicePreferences = { mode: 'native', rate: 0.9 };
const ALLOWED_EN_PREFIXES = ['en-in', 'en-pk', 'en-gb', 'en-us'];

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

  // Sort English voices so en-IN / en-PK appear first
  en.sort((a, b) => {
    const rank = (tag: string) => {
      const n = normLang(tag);
      if (n.startsWith('en-in')) return 0;
      if (n.startsWith('en-pk')) return 1;
      if (n.startsWith('en-gb')) return 2;
      return 3;
    };
    return rank(a.lang) - rank(b.lang);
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

  constructor() {
    this.loadPrefsFromStorage();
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
      const utterance = new SpeechSynthesisUtterance(spokenText);
      utterance.rate = this.prefs.rate;
      utterance.pitch = 1.0;
      utterance.lang = voiceLang;
      if (picked.voice) {
        utterance.voice = picked.voice;
      }
      if (options?.onEnd) {
        utterance.onend = () => options.onEnd?.();
        utterance.onerror = () => options.onEnd?.();
      } else {
        utterance.onerror = () => undefined;
      }
      this.synth.speak(utterance);
      return {
        status: picked.status,
        usedMode: picked.effectiveMode,
        spokenText,
        voiceLang,
        voiceName: picked.voice?.name,
        usedApproximateFallback,
      };
    } catch {
      options?.onEnd?.();
      return {
        status: 'none',
        usedMode: picked.effectiveMode,
        spokenText,
        voiceLang,
        usedApproximateFallback,
      };
    }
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

  public stop() {
    try {
      this.synth?.cancel();
    } catch {
      // ignore
    }
  }
}

export const tts = new TtsService();
