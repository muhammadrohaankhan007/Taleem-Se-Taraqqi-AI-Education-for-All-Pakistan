/**
 * Documented fallback Urdu → Devanagari and Sindhi → Devanagari transliteration tables.
 * Used ONLY when a lesson/word does not provide a hand-authored `speech.hi` respelling
 * and the learner selects "Hindi-accent voice (approximate)".
 *
 * NOTE: Urdu/Sindhi script omits short vowels (zabar/zer/pesh), so letter-by-letter
 * transliteration is always approximate. Sindhi implosives (ٻ ڄ ڳ ڏ) have no exact
 * equivalent in standard hi-IN TTS voices and map to their closest voiced stops.
 */

export const SINDHI_NON_HINDI_SOUNDS = [
  'ٻ (implosive b → mapped to ब)',
  'ڄ (implosive j → mapped to ज)',
  'ڳ (implosive g → mapped to ग)',
  'ڏ (implosive d → mapped to ड)',
  'ڃ (palatal nasal → mapped to ञ)',
  'ڱ (velar nasal → mapped to ङ)',
] as const;

const DIGRAPH_MAP: Record<string, string> = {
  'بھ': 'भ',
  'پھ': 'फ',
  'تھ': 'थ',
  'ٹھ': 'ठ',
  'جھ': 'झ',
  'چھ': 'छ',
  'دھ': 'ध',
  'ڈھ': 'ढ',
  'کھ': 'ख',
  'گھ': 'घ',
  'ڙھ': 'ढ़',
  'ڑھ': 'ढ़',
};

export const URDU_TO_DEVANAGARI: Record<string, string> = {
  'آ': 'आ',
  'ا': 'अ',
  'أ': 'अ',
  'إ': 'इ',
  'ب': 'ब',
  'پ': 'प',
  'ت': 'त',
  'ٹ': 'ट',
  'ث': 'स',
  'ج': 'ज',
  'چ': 'च',
  'ح': 'ह',
  'خ': 'ख़',
  'د': 'द',
  'ڈ': 'ड',
  'ذ': 'ज़',
  'ر': 'र',
  'ڑ': 'ड़',
  'ز': 'ज़',
  'ژ': 'ज़',
  'س': 'स',
  'ش': 'श',
  'ص': 'स',
  'ض': 'ज़',
  'ط': 'त',
  'ظ': 'ज़',
  'ع': 'अ',
  'غ': 'ग़',
  'ف': 'फ़',
  'ق': 'क़',
  'ک': 'क',
  'ك': 'क',
  'گ': 'ग',
  'ل': 'ल',
  'م': 'म',
  'ن': 'न',
  'ں': 'ं',
  'و': 'व',
  'ؤ': 'ओ',
  'ہ': 'ह',
  'ھ': 'ह',
  'ه': 'ह',
  'ۃ': 'त',
  'ء': '',
  'ی': 'ी',
  'ي': 'ी',
  'ئ': 'ई',
  'ے': 'े',
  '،': ',',
  '۔': '।',
  '؟': '?',
  '۰': '0',
  '۱': '1',
  '۲': '2',
  '۳': '3',
  '۴': '4',
  '۵': '5',
  '۶': '6',
  '۷': '7',
  '۸': '8',
  '۹': '9',
};

export const SINDHI_TO_DEVANAGARI: Record<string, string> = {
  ...URDU_TO_DEVANAGARI,
  'ٻ': 'ब',
  'ڀ': 'भ',
  'ٿ': 'थ',
  'ٽ': 'ट',
  'ٺ': 'ठ',
  'ڄ': 'ज',
  'ڃ': 'ञ',
  'ڇ': 'छ',
  'ڌ': 'ध',
  'ڏ': 'ड',
  'ڊ': 'ड',
  'ڍ': 'ढ',
  'ڙ': 'ड़',
  'ڦ': 'फ',
  'ڪ': 'क',
  'ک': 'ख',
  'ڳ': 'ग',
  'ڱ': 'ङ',
  'ڻ': 'ण',
  'ھ': 'ह',
};

export function translitToDevanagari(text: string, lang: 'ur' | 'sd'): string {
  const table = lang === 'sd' ? SINDHI_TO_DEVANAGARI : URDU_TO_DEVANAGARI;
  let out = '';
  let i = 0;

  while (i < text.length) {
    const pair = text.slice(i, i + 2);
    if (pair.length === 2 && DIGRAPH_MAP[pair]) {
      out += DIGRAPH_MAP[pair];
      i += 2;
      continue;
    }

    const ch = text[i];
    // Word-initial ی / ي sounds like 'य', medial/final sounds like 'ी'
    if ((ch === 'ی' || ch === 'ي') && (i === 0 || /\s/.test(text[i - 1]))) {
      out += 'य';
      i += 1;
      continue;
    }

    if (table[ch] !== undefined) {
      out += table[ch];
    } else {
      out += ch;
    }
    i += 1;
  }

  return out.replace(/\s+/g, ' ').trim();
}
