import { describe, it, expect } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import {
  groupSupportedVoices,
  selectVoiceForMode,
  normalizeTextForSpeech,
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
  { name: 'Microsoft David', lang: 'en-US', voiceURI: 'en-us-david' },
  { name: 'Google US English', lang: 'en-US', voiceURI: 'en-us-google' },
  { name: 'Google UK English', lang: 'en-GB', voiceURI: 'en-gb-1' },
  { name: 'Indian English Natural', lang: 'en-IN', voiceURI: 'en-in-1' },
  { name: 'Urdu India', lang: 'ur-IN', voiceURI: 'ur-in-1' },
  { name: 'Urdu Pakistan', lang: 'ur-PK', voiceURI: 'ur-pk-1' },
  { name: 'Sindhi Pakistan', lang: 'sd-PK', voiceURI: 'sd-pk-1' },
];

describe('Phase E0 — Voice Discovery & Strict Language Selection (ur / sd / en)', () => {
  it('groups ur/sd/en voices, prioritizes ur-PK and smooth English voices, and hides unrelated locales', () => {
    const grouped = groupSupportedVoices(MOCK_VOICES_ALL);
    expect(grouped.ur.map((v) => v.voiceURI)).toEqual(['ur-pk-1', 'ur-in-1']);
    expect(grouped.sd.map((v) => v.voiceURI)).toEqual(['sd-pk-1']);
    // Natural/Google English voices ranked ahead of harsh Microsoft David
    expect(grouped.en[0].voiceURI).toBe('en-us-google');
    expect(grouped.en[grouped.en.length - 1].voiceURI).toBe('en-us-david');
  });

  it('returns status "none" when browser exposes zero voices', () => {
    expect(selectVoiceForMode('ur', 'native', []).status).toBe('none');
    expect(selectVoiceForMode('sd', 'native', []).status).toBe('none');
    expect(selectVoiceForMode('en', 'native', []).status).toBe('none');
  });

  it('does not masquerade hi-IN or ar-SA voices as native Urdu or Sindhi', () => {
    const nonNative: VoiceLike[] = [
      { name: 'Google हिन्दी', lang: 'hi-IN', voiceURI: 'hi-1' },
      { name: 'Arabic Saudi', lang: 'ar-SA', voiceURI: 'ar-1' },
    ];
    expect(selectVoiceForMode('ur', 'native', nonNative).status).toBe('none');
    expect(selectVoiceForMode('sd', 'native', nonNative).status).toBe('none');
    expect(selectVoiceForMode('en', 'native', nonNative).status).toBe('none');
  });

  it('selects native ur-PK, sd-PK, and smooth English voices cleanly', () => {
    const urRes = selectVoiceForMode('ur', 'native', MOCK_VOICES_ALL);
    expect(urRes.status).toBe('native');
    expect(urRes.voice?.lang).toBe('ur-PK');

    const sdRes = selectVoiceForMode('sd', 'native', MOCK_VOICES_ALL);
    expect(sdRes.status).toBe('native');
    expect(sdRes.voice?.lang).toBe('sd-PK');

    const enRes = selectVoiceForMode('en', 'native', MOCK_VOICES_ALL);
    expect(enRes.status).toBe('native');
    expect(enRes.voice?.voiceURI).toBe('en-us-google');
  });

  it('normalizes arrows, markdown, and Urdu/Sindhi punctuation for smooth speech cadence', () => {
    const out = normalizeTextForSpeech('**Step 1** → پڑھیں۔اگلا قدم');
    expect(out).not.toContain('**');
    expect(out).not.toContain('→');
    expect(out).toContain('پڑھیں۔ اگلا');
  });
});

describe('Phase E0 — Urdu & Sindhi Transliteration Reference Tables', () => {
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

describe('Phase E0 — Language Lessons & Site Cleanliness', () => {
  it('all 8 language-track lessons validate with Zod as ai_draft', async () => {
    const langSummaries = getAllLessonSummaries().filter((l) => l.subject === 'languages');
    expect(langSummaries.length).toBe(8);

    for (const summary of langSummaries) {
      const lesson = await loadLessonById(summary.id);
      expect(lesson, `Lesson ${summary.id} should load`).toBeDefined();
      const parsed = LessonSchema.safeParse(lesson);
      expect(parsed.success, `Lesson ${summary.id} should pass LessonSchema`).toBe(true);
      expect(lesson?.review_status).toBe('ai_draft');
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
