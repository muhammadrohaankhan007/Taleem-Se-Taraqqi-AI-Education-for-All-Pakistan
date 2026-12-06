import type { Language } from '../types';

export type GuidanceKey =
  | 'auth.screen_enter'
  | 'auth.login_guide'
  | 'onboarding.area_guide'
  | 'lesson.step_explain'
  | 'exercise.start_guide'
  | 'exercise.hint_guide'
  | 'exercise.feedback_guide';

export interface StructuredGuidance {
  what: string;
  how: string;
  when: string;
}

export interface VoiceGuidanceEntry {
  key: GuidanceKey;
  review_status: 'ai_draft';
  prompts: Record<Language, StructuredGuidance>;
}

/**
 * Structured explanatory guidance scripts (what / how / when) in English, Urdu, and Sindhi.
 * All entries are AI-drafted (review_status: "ai_draft") and require native speaker review
 * before pilot deployment.
 */
export const VOICE_GUIDANCE_SCRIPTS: Record<GuidanceKey, VoiceGuidanceEntry> = {
  'auth.screen_enter': {
    key: 'auth.screen_enter',
    review_status: 'ai_draft',
    prompts: {
      en: {
        what: 'You are on the Family Learning Account sign-in screen.',
        how: 'An adult can sign in with Google, or enter a name to continue in local Demo Mode on this device.',
        when: 'Tap Continue once you enter your name to set up your language and district.',
      },
      ur: {
        what: 'آپ فیملی لرننگ اکاؤنٹ کے سائن ان صفحے پر ہیں۔',
        how: 'کوئی بڑا فرد گوگل سے سائن ان کر سکتا ہے یا مقامی ڈیمو موڈ کے لیے اپنا نام لکھ سکتا ہے۔',
        when: 'نام لکھنے کے بعد آگے بڑھیں بٹن دبائیں تاکہ زبان اور ضلع منتخب کیا جا سکے۔',
      },
      sd: {
        what: 'توهان فيملي لرننگ اڪائونٽ جي سائن ان اسڪرين تي آهيو.',
        how: 'هڪ وڏو فرد گوگل ذريعي سائن ان ڪري سگهي ٿو يا مقامي ڊيمو موڊ لاءِ پنهنجو نالو لکي سگهي ٿو.',
        when: 'نالو لکڻ کان پوءِ اڳتي وڌو بٽڻ دٻايو ته جيئن ٻولي ۽ ضلعو چونڊي سگهجي.',
      },
    },
  },

  'auth.login_guide': {
    key: 'auth.login_guide',
    review_status: 'ai_draft',
    prompts: {
      en: {
        what: 'Signing in creates a private family space stored on this browser.',
        how: 'No child email or password is needed; one adult manages up to six learner profiles.',
        when: 'Right after sign-in, you will choose your preferred language and add a learner profile.',
      },
      ur: {
        what: 'سائن ان کرنے سے اس براؤزر میں آپ کے خاندان کا محفوظ تعلیمی ریکارڈ بن جاتا ہے۔',
        how: 'بچوں کے ای میل یا پاسورڈ کی ضرورت نہیں، ایک بڑا فرد چھ تک پروفائل بنا سکتا ہے۔',
        when: 'سائن ان کے فوراً بعد آپ اپنی زبان اور سیکھنے والے کا پروفائل منتخب کریں گے۔',
      },
      sd: {
        what: 'سائن ان ڪرڻ سان هن براؤزر ۾ اوهان جي خاندان جو محفوظ تعليمي رڪارڊ ٺهي وڃي ٿو.',
        how: 'ٻارن جي اي ميل يا پاسورڊ جي ضرورت ناهي، هڪ وڏو ڇهه پروفائيل ٺاهي سگهي ٿو.',
        when: 'سائن ان کان فوراً پوءِ توهان پنهنجي ٻولي ۽ سکندڙ جو پروفائيل چونڊيندا.',
      },
    },
  },

  'onboarding.area_guide': {
    key: 'onboarding.area_guide',
    review_status: 'ai_draft',
    prompts: {
      en: {
        what: 'Here you choose your province and district so lessons use real local statistics.',
        how: 'First pick your province from the dropdown, then search or tap your district in the list.',
        when: 'Once your district shows a checkmark, tap Continue to confirm local livelihoods.',
      },
      ur: {
        what: 'یہاں آپ اپنا صوبہ اور ضلع منتخب کرتے ہیں تاکہ اسباق میں آپ کے علاقے کے حقیقی اعداد شامل ہوں۔',
        how: 'پہلے فہرست سے صوبہ چنیں، پھر اپنے ضلع کا نام تلاش کریں یا اس پر ٹیپ کریں۔',
        when: 'جب ضلع کے سامنے نشان آ جائے تو مقامی روزگار منتخب کرنے کے لیے آگے بڑھیں دبائیں۔',
      },
      sd: {
        what: 'هتي توهان پنهنجو صوبو ۽ ضلعو چونڊيو ٿا ته جيئن سبقن ۾ اوهان جي علائقي جا حقيقي انگ اکر شامل ٿين.',
        how: 'پهرين فهرست مان صوبو چونڊيو، پوءِ پنهنجو ضلعو ڳوليو يا ان تي ٽيپ ڪريو.',
        when: 'جڏهن ضلعي اڳيان صحيح جو نشان اچي وڃي ته مقامي روزگار چونڊڻ لاءِ اڳتي وڌو دٻايو.',
      },
    },
  },

  'lesson.step_explain': {
    key: 'lesson.step_explain',
    review_status: 'ai_draft',
    prompts: {
      en: {
        what: 'This step explains the main idea and shows a worked example before you practice.',
        how: 'Read each short block or tap Listen at the top to hear it aloud at your own speed.',
        when: 'When the idea feels clear, tap Next to move to guided practice.',
      },
      ur: {
        what: 'یہ مرحلہ اصل تصور سمجھاتا ہے اور مشق سے پہلے ایک حل شدہ مثال دکھاتا ہے۔',
        how: 'ہر مختصر حصہ پڑھیں یا اوپر سنیں بٹن دبا کر اپنی رفتار سے آواز میں سنیں۔',
        when: 'جب بات سمجھ آ جائے تو رہنمائی کے ساتھ مشق پر جانے کے لیے اگلا بٹن دبائیں۔',
      },
      sd: {
        what: 'هي مرحلو اصل ڳالهه سمجهائي ٿو ۽ مشق کان اڳ هڪ حل ٿيل مثال ڏيکاري ٿو.',
        how: 'هر ننڍو حصو پڙهو يا مٿي ٻڌو بٽڻ دٻائي پنهنجي رفتار سان آواز ۾ ٻڌو.',
        when: 'جڏهن ڳالهه سمجهه ۾ اچي وڃي ته مشق تي وڃڻ لاءِ اڳيون بٽڻ دٻايو.',
      },
    },
  },

  'exercise.start_guide': {
    key: 'exercise.start_guide',
    review_status: 'ai_draft',
    prompts: {
      en: {
        what: 'You are starting a practice question to check what you just learned.',
        how: 'Read or listen to the question carefully, then pick an option or enter your answer.',
        when: 'Tap Check answer when you are ready, or open a hint first if you feel stuck.',
      },
      ur: {
        what: 'اب آپ مشق کا سوال شروع کر رہے ہیں تاکہ جو سیکھا اسے جانچ سکیں۔',
        how: 'سوال غور سے پڑھیں یا سنیں، پھر درست جواب منتخب کریں یا لکھیں۔',
        when: 'تیار ہوں تو جواب جانچیں دبائیں، یا مشکل ہو تو پہلے اشارہ کھول لیں۔',
      },
      sd: {
        what: 'هاڻي توهان مشق جو سوال شروع ڪري رهيا آهيو ته جيئن سکيل ڳالهه پرکي سگهو.',
        how: 'سوال غور سان پڙهو يا ٻڌو، پوءِ صحيح جواب چونڊيو يا لکو.',
        when: 'تيار هجو ته جواب چيڪ ڪريو دٻايو، يا ڏکيائي هجي ته پهرين اشارو کوليو.',
      },
    },
  },

  'exercise.hint_guide': {
    key: 'exercise.hint_guide',
    review_status: 'ai_draft',
    prompts: {
      en: {
        what: 'A step-by-step hint is now open to help you think through the question.',
        how: 'Read the clue and compare it with your choices; you can open another hint if available.',
        when: 'Try selecting or updating your answer, then tap Check answer.',
      },
      ur: {
        what: 'سوال سمجھنے میں مدد کے لیے ایک مرحلہ وار اشارہ کھل گیا ہے۔',
        how: 'اس اشارے کو پڑھیں اور اپنے جواب سے ملائیں؛ ضرورت ہو تو اگلا اشارہ بھی دیکھ سکتے ہیں۔',
        when: 'اب اپنا جواب منتخب کریں یا درست کریں، اور پھر جواب جانچیں دبائیں۔',
      },
      sd: {
        what: 'سوال سمجهڻ ۾ مدد لاءِ هڪ قدم بہ قدم اشارو کلي ويو آهي.',
        how: 'هن اشاري کي پڙهو ۽ پنهنجي جواب سان ملايو؛ ضرورت هجي ته اڳيون اشارو به کولي سگهو ٿا.',
        when: 'هاڻي پنهنجو جواب چونڊيو يا درست ڪريو، پوءِ جواب چيڪ ڪريو دٻايو.',
      },
    },
  },

  'exercise.feedback_guide': {
    key: 'exercise.feedback_guide',
    review_status: 'ai_draft',
    prompts: {
      en: {
        what: 'Your answer has been checked and the explanation is shown directly below.',
        how: 'Read why the answer works, or review the clue if your attempt was not quite right.',
        when: 'If needed, adjust your answer and check again, or continue to the next step.',
      },
      ur: {
        what: 'آپ کا جواب جانچ لیا گیا ہے اور وضاحت نیچے دکھائی جا رہی ہے۔',
        how: 'پڑھیں کہ درست جواب کیسے بنا، اور اگر غلطی ہوئی ہو تو اشارہ دیکھ کر سمجھیں۔',
        when: 'ضرورت ہو تو دوبارہ کوشش کریں، ورنہ اگلے سوال یا مرحلے پر جائیں۔',
      },
      sd: {
        what: 'اوهان جو جواب چيڪ ٿي ويو آهي ۽ وضاحت هيٺ ڏيکاريل آهي.',
        how: 'پڙهو ته صحيح جواب ڪيئن آيو، ۽ جيڪڏهن غلطي ٿي هجي ته اشارو ڏسي سمجهو.',
        when: 'ضرورت هجي ته ٻيهر ڪوشش ڪريو، يا اڳئين سوال يا مرحلي ڏانهن وڌو.',
      },
    },
  },
};

export const ALL_GUIDANCE_KEYS: GuidanceKey[] = Object.keys(
  VOICE_GUIDANCE_SCRIPTS,
) as GuidanceKey[];

export function getVoiceGuidance(key: GuidanceKey, lang: Language): StructuredGuidance {
  return VOICE_GUIDANCE_SCRIPTS[key].prompts[lang];
}

export function composeGuidanceText(
  key: GuidanceKey,
  lang: Language,
  extraContext?: string,
): string {
  const g = getVoiceGuidance(key, lang);
  const parts = [g.what, g.how, g.when];
  if (extraContext?.trim()) {
    parts.push(extraContext.trim());
  }
  return parts.join(' ');
}
