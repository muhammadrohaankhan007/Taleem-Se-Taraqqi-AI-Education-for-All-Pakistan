import { describe, it, expect } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import {
  groupSupportedVoices,
  selectVoiceForMode,
  type VoiceLike,
} from '../services/tts';
import {
  translitToDevanagari,
  SINDHI_NON_HINDI_SOUNDS,
} from '../services/translit';
import { LessonSchema } from '../schemas/lessonSchema';
import { getAllLessonSummaries, loadLessonById } from '../services/lessonLoader';

const MOCK_VOICES_ALL: VoiceLike[] = [
  { name: 'French Voice', lang: 'fr-FR', voiceURI: 'fr-1' },
  { name: 'Chinese Voice', lang: 'zh-CN', voiceURI: 'zh-1' },
  { name: 'US English', lang: 'en-US', voiceURI: 'en-us-1' },
  { name: 'UK English', lang: 'en-GB', voiceURI: 'en-gb-1' },
  { name: 'Indian English', lang: 'en-IN', voiceURI: 'en-in-1' },
  { name: 'Pakistani English', lang: 'en-PK', voiceURI: 'en-pk-1' },
  { name: 'Hindi India', lang: 'hi-IN', voiceURI: 'hi-in-1' },
  { name: 'Urdu Pakistan', lang: 'ur-PK', voiceURI: 'ur-pk-1' },
  { name: 'Sindhi Pakistan', lang: 'sd-PK', voiceURI: 'sd-pk-1' },
];

describe('Phase E0 — Voice Discovery & Mode Selection', () => {
  it('groups supported voices and hides unrelated locales', () => {
    const grouped = groupSupportedVoices(MOCK_VOICES_ALL);
    expect(grouped.ur.map((v) => v.voiceURI)).toEqual(['ur-pk-1']);
    expect(grouped.sd.map((v) => v.voiceURI)).toEqual(['sd-pk-1']);
    expect(grouped.hi.map((v) => v.voiceURI)).toEqual(['hi-in-1']);
    // en-IN and en-PK sorted ahead of en-GB and en-US
    expect(grouped.en.map((v) => v.voiceURI)).toEqual([
      'en-in-1',
      'en-pk-1',
      'en-gb-1',
      'en-us-1',
    ]);
  });

  it('returns status "none" when browser exposes zero voices', () => {
    expect(selectVoiceForMode('ur', 'native', []).status).toBe('none');
    expect(selectVoiceForMode('sd', 'native', []).status).toBe('none');
    expect(selectVoiceForMode('en', 'native', []).status).toBe('none');
    expect(selectVoiceForMode('ur', 'hindi', []).status).toBe('none');
  });

  it('handles device with only hi-IN voice honestly', () => {
    const onlyHi: VoiceLike[] = [{ name: 'Google हिन्दी', lang: 'hi-IN', voiceURI: 'hi-1' }];
    const urRes = selectVoiceForMode('ur', 'native', onlyHi);
    expect(urRes.status).toBe('fallback');
    expect(urRes.effectiveMode).toBe('hindi');
    expect(urRes.voice?.lang).toBe('hi-IN');

    const sdRes = selectVoiceForMode('sd', 'hindi', onlyHi);
    expect(sdRes.status).toBe('fallback');
    expect(sdRes.effectiveMode).toBe('hindi');
    expect(sdRes.voice?.lang).toBe('hi-IN');

    const enRes = selectVoiceForMode('en', 'native', onlyHi);
    expect(enRes.status).toBe('none');
  });

  it('prefers native ur-PK in native mode and switches to hi-IN in hindi mode', () => {
    const urAndHi: VoiceLike[] = [
      { name: 'Urdu PK', lang: 'ur-PK', voiceURI: 'ur-1' },
      { name: 'Hindi IN', lang: 'hi-IN', voiceURI: 'hi-1' },
    ];
    const nativeRes = selectVoiceForMode('ur', 'native', urAndHi);
    expect(nativeRes.status).toBe('native');
    expect(nativeRes.voice?.lang).toBe('ur-PK');

    const hindiRes = selectVoiceForMode('ur', 'hindi', urAndHi);
    expect(hindiRes.status).toBe('fallback');
    expect(hindiRes.effectiveMode).toBe('hindi');
    expect(hindiRes.voice?.lang).toBe('hi-IN');
  });

  it('prefers en-IN in indian_en mode when multiple English voices exist', () => {
    const enVoices: VoiceLike[] = [
      { name: 'US', lang: 'en-US', voiceURI: 'us' },
      { name: 'India', lang: 'en-IN', voiceURI: 'in' },
      { name: 'UK', lang: 'en-GB', voiceURI: 'gb' },
    ];
    const res = selectVoiceForMode('en', 'indian_en', enVoices);
    expect(res.status).toBe('native');
    expect(res.effectiveMode).toBe('indian_en');
    expect(res.voice?.lang).toBe('en-IN');
  });
});

describe('Phase E0 — Urdu & Sindhi to Devanagari Transliteration', () => {
  it('transliterates Urdu text including aspirated digraphs to Devanagari', () => {
    const out = translitToDevanagari('سلام بھائی کھانا', 'ur');
    expect(out).toMatch(/[\u0900-\u097F]/);
    expect(out).toContain('भ');
    expect(out).toContain('ख');
  });

  it('transliterates Sindhi text including Sindhi implosive letters to Devanagari', () => {
    const out = translitToDevanagari('ٻار ڄام ڳوٺ ڏينهن', 'sd');
    expect(out).toMatch(/[\u0900-\u097F]/);
    expect(SINDHI_NON_HINDI_SOUNDS.length).toBeGreaterThanOrEqual(5);
  });
});

describe('Phase E0 — Language Lessons speech.hi & Site Cleanliness', () => {
  it('all 8 language-track lessons validate with Zod and include Devanagari speech.hi as ai_draft', async () => {
    const langSummaries = getAllLessonSummaries().filter((l) => l.subject === 'languages');
    expect(langSummaries.length).toBe(8);

    for (const summary of langSummaries) {
      const lesson = await loadLessonById(summary.id);
      expect(lesson, `Lesson ${summary.id} should load`).toBeDefined();
      const parsed = LessonSchema.safeParse(lesson);
      expect(parsed.success, `Lesson ${summary.id} should pass LessonSchema`).toBe(true);
      expect(lesson?.review_status).toBe('ai_draft');
      expect(lesson?.speech?.hi, `Lesson ${summary.id} should have speech.hi`).toMatch(
        /[\u0900-\u097F]/,
      );
    }
  });

  it('site.json has zero raw {{PLACEHOLDER}} tokens', () => {
    const sitePath = path.resolve(__dirname, '../content/site.json');
    const raw = fs.readFileSync(sitePath, 'utf-8');
    expect(raw).not.toMatch(/\{\{[A-Z0-9_]+\}\}/);
  });

  it('ListenButton.tsx has no bare English JSX text nodes', () => {
    const btnPath = path.resolve(__dirname, '../components/ListenButton.tsx');
    const raw = fs.readFileSync(btnPath, 'utf-8');
    const bareText = raw.match(/>\s*[A-Za-z]{3,}[^<{}=()]*</g) ?? [];
    expect(bareText).toEqual([]);
  });
});
