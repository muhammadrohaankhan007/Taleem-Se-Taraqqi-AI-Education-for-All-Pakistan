import { describe, it, expect, vi, afterEach } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import {
  ALL_GUIDANCE_KEYS,
  VOICE_GUIDANCE_SCRIPTS,
  composeGuidanceText,
  getVoiceGuidance,
} from '../data/voiceGuidance';
import {
  groupSupportedVoices,
  selectVoiceForMode,
  splitIntoNaturalClauses,
  tts,
  type VoiceLike,
} from '../services/tts';
import type { Language } from '../types';

const LANGS: Language[] = ['en', 'ur', 'sd'];

afterEach(() => {
  tts.setRemoteEndpoint(null);
  tts.setMuted(false);
  vi.restoreAllMocks();
});

describe('Trilingual Explanatory Voice Guidance Scripts', () => {
  it('defines non-empty what/how/when prompts across en, ur, sd for all 7 required keys as ai_draft', () => {
    expect(ALL_GUIDANCE_KEYS).toEqual(
      expect.arrayContaining([
        'auth.screen_enter',
        'auth.login_guide',
        'onboarding.area_guide',
        'lesson.step_explain',
        'exercise.start_guide',
        'exercise.hint_guide',
        'exercise.feedback_guide',
      ]),
    );

    for (const key of ALL_GUIDANCE_KEYS) {
      const entry = VOICE_GUIDANCE_SCRIPTS[key];
      expect(entry.review_status).toBe('ai_draft');

      for (const lang of LANGS) {
        const g = getVoiceGuidance(key, lang);
        expect(g.what.trim().length, `${key}.${lang}.what`).toBeGreaterThan(10);
        expect(g.how.trim().length, `${key}.${lang}.how`).toBeGreaterThan(10);
        expect(g.when.trim().length, `${key}.${lang}.when`).toBeGreaterThan(10);

        const composed = composeGuidanceText(key, lang, 'Extra tip');
        expect(composed).toContain(g.what);
        expect(composed).toContain(g.how);
        expect(composed).toContain(g.when);
        expect(composed).toContain('Extra tip');
      }
    }
  });

  it('never masquerades an Arabic voice as a native Sindhi or Urdu voice', () => {
    const arabicOnly: VoiceLike[] = [
      { name: 'Arabic Saudi', lang: 'ar-SA', voiceURI: 'ar-sa-1' },
    ];
    const grouped = groupSupportedVoices(arabicOnly);
    expect(grouped.sd).toEqual([]);
    expect(grouped.ur).toEqual([]);

    const sdPick = selectVoiceForMode('sd', 'native', arabicOnly);
    expect(sdPick.status).toBe('none');
    expect(sdPick.voice).toBeUndefined();
  });
});

describe('Error-Safe TTS Controller & VITE_TTS_ENDPOINT Hook', () => {
  it('never throws when speechSynthesis is missing or throws during speak/cancel', async () => {
    const throwingSynth = {
      getVoices: () => [
        { name: 'English India', lang: 'en-IN', voiceURI: 'en-in-1', default: true, localService: true },
      ],
      cancel: () => {
        throw new Error('cancel blocked');
      },
      speak: () => {
        throw new Error('speak blocked');
      },
      addEventListener: () => {},
      removeEventListener: () => {},
    };
    Object.defineProperty(window, 'speechSynthesis', {
      configurable: true,
      value: throwingSynth,
    });

    expect(() => tts.cancel()).not.toThrow();
    const res = await tts.speakAsync('Test prompt', 'en');
    expect(res.status).toBe('none');
    expect(res.provider).toBe('text_only');
    expect(res.error).toBeTruthy();
  });

  it('falls back cleanly to text_only / browser when VITE_TTS_ENDPOINT fails (HTTP 500 or network error)', async () => {
    Object.defineProperty(window, 'speechSynthesis', {
      configurable: true,
      value: {
        getVoices: () => [],
        cancel: vi.fn(),
        speak: vi.fn(),
        addEventListener: () => {},
        removeEventListener: () => {},
      },
    });

    tts.setRemoteEndpoint('http://127.0.0.1:5002/tts');
    vi.spyOn(globalThis, 'fetch').mockRejectedValueOnce(new Error('ECONNREFUSED'));

    const res = await tts.speakAsync('Hello family', 'sd');
    expect(res.status).toBe('none');
    expect(res.provider).toBe('text_only');
    expect(res.error).toContain('ECONNREFUSED');
  });

  it('uses remote open-source TTS endpoint when VITE_TTS_ENDPOINT returns audio successfully', async () => {
    tts.setRemoteEndpoint('http://127.0.0.1:5002/tts');

    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
      new Response(new Blob(['RIFF'], { type: 'audio/wav' }), { status: 200 }),
    );
    const origCreateObjectURL = URL.createObjectURL;
    const origRevokeObjectURL = URL.revokeObjectURL;
    URL.createObjectURL = vi.fn(() => 'blob:mock-tts');
    URL.revokeObjectURL = vi.fn();

    class MockAudio {
      playbackRate = 1;
      currentTime = 0;
      onended: (() => void) | null = null;
      onerror: (() => void) | null = null;
      play = vi.fn().mockResolvedValue(undefined);
      pause = vi.fn();
    }
    const origAudio = globalThis.Audio;
    (globalThis as unknown as { Audio: typeof MockAudio }).Audio = MockAudio;

    try {
      const res = await tts.speakAsync('اسلام عليڪم', 'sd');
      expect(res.provider).toBe('remote');
      expect(res.status).toBe('native');
      expect(res.voiceLang).toBe('sd-PK');
      expect(res.voiceName).toBe('Local Open-Source TTS');
      expect(() => tts.cancel()).not.toThrow();
    } finally {
      URL.createObjectURL = origCreateObjectURL;
      URL.revokeObjectURL = origRevokeObjectURL;
      globalThis.Audio = origAudio;
    }
  });

  it('splits long text into natural sentence/clause chunks and prefers smoother English voices', () => {
    const longText =
      'First sentence explains what is happening on this screen. Second sentence explains how to complete the step carefully, and third sentence tells you when to press Continue.';
    const chunks = splitIntoNaturalClauses(longText, 90);
    expect(chunks.length).toBeGreaterThanOrEqual(2);

    const enVoices: VoiceLike[] = [
      { name: 'Microsoft David Desktop', lang: 'en-US', voiceURI: 'david' },
      { name: 'Google US English Natural', lang: 'en-US', voiceURI: 'google-us' },
      { name: 'Microsoft Ravi', lang: 'en-IN', voiceURI: 'ravi' },
    ];
    const grouped = groupSupportedVoices(enVoices);
    expect(grouped.en[0].voiceURI).toBe('google-us');
    expect(grouped.en[1].voiceURI).toBe('ravi');
    expect(grouped.en[2].voiceURI).toBe('david');
  });

  it('global mute immediately cancels audio and blocks speak() / speakAsync()', async () => {
    const speakSpy = vi.fn();
    const cancelSpy = vi.fn();
    Object.defineProperty(window, 'speechSynthesis', {
      configurable: true,
      value: {
        getVoices: () => [
          { name: 'Google English India', lang: 'en-IN', voiceURI: 'en-in', default: true, localService: true },
        ],
        cancel: cancelSpy,
        speak: speakSpy,
        addEventListener: () => {},
        removeEventListener: () => {},
      },
    });

    tts.setMuted(true);
    expect(tts.isMuted()).toBe(true);
    expect(cancelSpy).toHaveBeenCalled();

    const syncRes = tts.speakWithResult('Should not speak', 'en');
    expect(syncRes.status).toBe('none');
    expect(speakSpy).not.toHaveBeenCalled();

    const asyncRes = await tts.speakAsync('Should also not speak', 'en');
    expect(asyncRes.status).toBe('none');
    expect(speakSpy).not.toHaveBeenCalled();
  });

  it('does not force broken browser speech for Urdu/Sindhi when no native voice or VITE_TTS_ENDPOINT exists', async () => {
    const speakSpy = vi.fn();
    const cancelSpy = vi.fn();
    Object.defineProperty(window, 'speechSynthesis', {
      configurable: true,
      value: {
        getVoices: () => [
          { name: 'Google US English Natural', lang: 'en-US', voiceURI: 'en-us', default: true, localService: true },
        ],
        cancel: cancelSpy,
        speak: speakSpy,
        addEventListener: () => {},
        removeEventListener: () => {},
      },
    });

    const urRes = await tts.speakAsync('اردو سبق', 'ur');
    expect(urRes.status).toBe('none');
    expect(urRes.provider).toBe('text_only');
    expect(cancelSpy).toHaveBeenCalled();
    expect(speakSpy).not.toHaveBeenCalled();

    const sdRes = await tts.speakAsync('سنڌي سبق', 'sd');
    expect(sdRes.status).toBe('none');
    expect(sdRes.provider).toBe('text_only');
    expect(speakSpy).not.toHaveBeenCalled();
  });

  it('wires Gulzar font stylesheet in index.html and as primary Urdu/Sindhi font in tokens.css', () => {
    const html = fs.readFileSync(path.resolve(__dirname, '../../index.html'), 'utf-8');
    expect(html).toContain('family=Gulzar');
    const tokens = fs.readFileSync(path.resolve(__dirname, '../styles/tokens.css'), 'utf-8');
    expect(tokens).toContain("--font-gulzar: 'Gulzar'");
    expect(tokens).toContain("--font-arabic: 'Gulzar'");
  });
});
