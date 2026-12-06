"""
data-pipeline/generate_phase_d_lessons.py
Generates 30 trilingual Phase D lessons (Science: 7, Agriculture: 7, Health & Safety: 7, Enterprise: 9)
with zero medicine dosing, zero chemical quantities, zero invented prices, named official sources,
and a required "when to get professional help" helpBox on every Health & Safety lesson.
Also builds web/src/content/lessons/manifest.json for lazy-loading ALL 62 lessons.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LESSONS_DIR = ROOT / "web" / "src" / "content" / "lessons"


def loc(en: str, ur: str, sd: str) -> dict[str, str]:
    return {"en": en, "ur": ur, "sd": sd}


def mc(qid: str, prompt: dict, opts: list[tuple[str, dict]], ans: str, hint: dict, ok: dict, bad: dict) -> dict:
    return {
        "id": qid,
        "type": "multiple_choice",
        "prompt": prompt,
        "options": [{"id": oid, "label": olab} for oid, olab in opts],
        "answer": ans,
        "hints": [hint],
        "explanationRight": ok,
        "explanationWrong": bad,
    }


def sort_item(qid: str, prompt: dict, b1: tuple[str, dict], b2: tuple[str, dict], cards: list[tuple[str, dict, str]], hint: dict, ok: dict, bad: dict) -> dict:
    return {
        "id": qid,
        "type": "drag_to_sort",
        "prompt": prompt,
        "buckets": [{"id": b1[0], "label": b1[1]}, {"id": b2[0], "label": b2[1]}],
        "cards": [{"id": cid, "label": clab, "bucketId": bid} for cid, clab, bid in cards],
        "hints": [hint],
        "explanationRight": ok,
        "explanationWrong": bad,
    }


def make_lesson(spec: dict) -> dict:
    lid = spec["id"]
    explain = [
        {"type": "text", "heading": spec["title"], "body": spec["body"]},
        {"type": "diagram", "heading": loc("Key Visual Summary", "اہم تصویری خلاصہ", "اهم تصويري خلاصو"), "visual": spec["visual"], "caption": spec["caption"]},
    ]
    if spec.get("district_fact"):
        cat, intro = spec["district_fact"]
        explain.append({
            "type": "district_fact",
            "heading": loc("In Your District", "آپ کے ضلع میں", "اوهان جي ضلعي ۾"),
            "factCategory": cat,
            "intro": intro,
        })

    q_specs = spec["questions"]  # list of 6 tuples: (prompt, right_opt, wrong1, wrong2, hint, explain)
    practice = []
    for idx in range(3):
        p, r, w1, w2, h, ex = q_specs[idx]
        opts = [("a", r), ("b", w1), ("c", w2)] if idx % 2 == 0 else [("a", w1), ("b", r), ("c", w2)]
        ans = "a" if idx % 2 == 0 else "b"
        practice.append(mc(f"{lid}.p{idx+1}", p, opts, ans, h, ex, ex))

    # 4th practice item: drag_to_sort
    s = spec["sort"]
    practice.append(
        sort_item(
            f"{lid}.p4",
            s["prompt"],
            s["b1"],
            s["b2"],
            s["cards"],
            loc("Think carefully about the main rule from the explanation.", "وضاحت میں بیان کردہ بنیادی اصول یاد کریں۔", "وضاحت ۾ ڏنل بنيادي اصول ياد ڪريو."),
            s["ok"],
            s["ok"],
        )
    )

    quiz = []
    for idx in range(5):
        p, r, w1, w2, h, ex = q_specs[idx + 1 if idx + 1 < len(q_specs) else idx]
        opts = [("a", w1), ("b", r), ("c", w2)] if idx % 2 == 0 else [("a", r), ("b", w1), ("c", w2)]
        ans = "b" if idx % 2 == 0 else "a"
        quiz.append(mc(f"{lid}.q{idx+1}", p, opts, ans, h, ex, ex))

    lesson = {
        "id": lid,
        "subject": spec["subject"],
        "level": spec["level"],
        "order": spec["order"],
        "prerequisites": spec["prerequisites"],
        "skills": spec["skills"],
        "title": spec["title"],
        "objective": spec["objective"],
        "explain": explain,
        "workedExample": spec["worked"],
        "practice": practice,
        "quiz": quiz,
        "remediation": {
            "title": loc("Let's Review the Core Idea", "آئیے بنیادی بات دہرائیں", "اچو ته بنيادي ڳالهه دهرايون"),
            "explanation": spec["body"],
            "example": spec["caption"],
        },
        "districtContext": {"uses": spec.get("uses", ["livelihoods"])},
        "illustrativeCurrencyNote": spec.get("currency", False),
        "review_status": "ai_draft",
        "sources": spec["sources"],
    }
    if spec.get("helpBox"):
        lesson["helpBox"] = spec["helpBox"]
    return lesson


HEALTH_HELP_BOX = {
    "title": loc("When to Get Professional Help", "پیشہ ورانہ طبی مدد کب لیں", "پيشيور طبي مدد ڪڏهن وٺجي"),
    "body": loc(
        "This lesson is for educational awareness only — never medical diagnosis or medicine dosing. Go immediately to your nearest Basic Health Unit (BHU), Rural Health Center (RHC), or qualified doctor if anyone has high fever, trouble breathing, chest pain, severe dehydration, fainting, bleeding, or symptoms that worsen.",
        "یہ سبق صرف تعلیمی آگاہی کے لیے ہے — طبی تشخیص یا دوا کی خوراک ہرگز نہیں۔ اگر کسی کو تیز بخار، سانس میں دشواری، سینے میں درد، شدید پانی کی کمی، بے ہوشی یا خون بہنے کی علامات ہوں تو فوراً قریبی بنیادی مرکز صحت (BHU)، دیہی ہیلتھ سنٹر (RHC) یا مستند ڈاکٹر سے رجوع کریں۔",
        "هي سبق رڳو تعليمي آگاهي لاءِ آهي — طبي تشخيص يا دوا جي مقدار هرگز ناهي. جيڪڏهن تيز بخار، ساهه جي تڪليف، سيني جو سور، پاڻي جي سخت گهٽتائي، بيهوشي يا رت وهڻ هجي ته فوري طور ويجھي بنيادي صحت مرڪز (BHU)، آر ايڇ سي (RHC) يا مستند ڊاڪٽر وٽ وڃو."
    ),
    "referral": loc(
        "Emergency: Rescue 1122 · Routine Care: Nearest BHU / RHC / Lady Health Worker (LHW)",
        "ایمرجنسی: ریسکیو 1122 · معمول کا معائنہ: قریبی BHU / RHC / لیڈی ہیلتھ ورکر (LHW)",
        "ايمرجنسي: ريسڪيو 1122 · معمول جو معائنو: ويجھو BHU / RHC / ليڊي هيلٿ ورڪر (LHW)"
    ),
}


def build_specs() -> list[dict]:
    specs: list[dict] = []

    def add_subject_lessons(items: list[dict]) -> None:
        specs.extend(items)

    # ================= SCIENCE (L1-L2, 7 lessons) =================
    add_subject_lessons([
        {
            "id": "sci.l1.living.01", "subject": "science", "level": "L1", "order": 1, "prerequisites": [],
            "skills": ["science.living_nonliving"],
            "title": loc("Living & Non-Living Things", "جاندار اور بے جان اشیاء", "جاندار ۽ بي جان شيون"),
            "objective": loc("Distinguish living things (grow, breathe, need food/water) from non-living objects in daily surroundings.", "اپنے اردگرد جاندار (بڑھنے، سانس لینے اور خوراک لینے والی) اور بے جان اشیاء میں فرق کرنا۔", "پنهنجي چوڌاري جاندار (وڌندڙ، ساهه کڻندڙ) ۽ بي جان شين ۾ فرق ڪرڻ."),
            "body": loc("Living things — such as humans, goats, neem trees, and wheat plants — grow, need water and food, breathe, and reproduce. Non-living things — such as stones, clay bricks, water buckets, and bicycles — do not grow or breathe on their own.", "جاندار اشیاء جیسے انسان، بکریاں، نیم کے درخت اور گندم کے پودے بڑھتے ہیں، سانس لیتے ہیں اور انہیں پانی و خوراک چاہیے۔ بے جان اشیاء جیسے پتھر، اینٹیں، بالٹیاں اور سائیکلیں خود سے نہیں بڑھتیں۔", "جاندار شيون جهڙوڪ انسان، ٻڪريون، نم جا وڻ ۽ ڪڻڪ جا ٻوٽا وڌن ٿا، ساهه کڻن ٿا ۽ پاڻي وٺن ٿا. بي جان شيون جهڙوڪ پٿر، سرون، بالٽي ۽ سائيڪل پاڻمرادو نٿيون وڌن."),
            "visual": "Living: 🐐 🌾 🌳 👧  |  Non-Living: 🪨 🧱 🪣 🚲",
            "caption": loc("Plants are living things even though they stay rooted in one place.", "پودے ایک جگہ رہتے ہوئے بھی جاندار ہوتے ہیں کیونکہ وہ بڑھتے ہیں۔", "ٻوٽا هڪ جاءِ تي رهندي به جاندار آهن ڇاڪاڻ ته اهي وڌن ٿا."),
            "worked": {
                "title": loc("Worked Example: Is a Wheat Seed Living?", "مثال: کیا گندم کا بیج جاندار ہے؟", "مثال: ڇا ڪڻڪ جو ٻج جاندار آهي؟"),
                "steps": [
                    {"prompt": loc("Check if it grows with water and soil", "دیکھیں کیا یہ پانی اور مٹی سے اگتا ہے", "ڏسو ته ڇا پاڻي ۽ مٽيءَ سان ڦٽي ٿو"), "calculationOrNote": loc("A healthy seed sprouts roots and leaves.", "صحت مند بیج سے جڑیں اور پتے نکلتے ہیں۔", "صحيح ٻج مان پاڙون ۽ پن نڪرن ٿا."), "result": loc("Living (dormant plant)", "جاندار (پودے کی ابتدائی حالت)", "جاندار")},
                    {"prompt": loc("Compare with a pebble", "کنکر سے موازنہ کریں", "پٿر سان مقابلو ڪريو"), "calculationOrNote": loc("A pebble never sprouts even with water.", "کنکر پانی دینے سے کبھی نہیں اگتا۔", "پٿر پاڻي ڏيڻ سان ڪڏهن به نٿو ڦٽي."), "result": loc("Non-living", "بے جان", "بي جان")},
                ],
            },
            "questions": [
                (loc("Which of these is a living thing?", "ان میں سے کون سی چیز جاندار ہے؟", "هنن مان ڪهڙي شيءِ جاندار آهي؟"), loc("A mango tree", "آم کا درخت", "انب جو وڻ"), loc("A clay brick", "مٹی کی اینٹ", "مٽيءَ جي سر"), loc("A metal spoon", "دھات کا چمچ", "ڌاتوءَ جو چمچو"), loc("Trees grow and need water.", "درخت بڑھتے ہیں اور پانی لیتے ہیں۔", "وڻ وڌن ٿا ۽ پاڻي وٺن ٿا."), loc("A mango tree grows, breathes, and makes fruit — it is living.", "آم کا درخت بڑھتا ہے اس لیے جاندار ہے۔", "انب جو وڻ جاندار آهي.")),
                (loc("Which of these is NON-living?", "ان میں سے کون سی چیز بے جان ہے؟", "هنن مان ڪهڙي شيءِ بي جان آهي؟"), loc("A tractor wheel", "ٹریکٹر کا پہیہ", "ٽريڪٽر جو ڦيٿو"), loc("A buffalo calf", "بھینس کا کٹا", "مينهن جو ڪٽو"), loc("A sunflower", "سورج مکھی کا پودا", "سورج مکيءَ جو ٻوٽو"), loc("Does a wheel grow by itself?", "کیا پہیہ خود سے بڑا ہوتا ہے؟", "ڇا ڦيٿو پاڻ وڏو ٿئي ٿو؟"), loc("A wheel cannot grow, eat, or breathe — it is non-living.", "پہیہ بے جان ہے۔", "ڦيٿو بي جان آهي.")),
                (loc("Why is a cotton plant classified as living?", "کپاس کے پودے کو جاندار کیوں کہا جاتا ہے؟", "ڪپهه جي ٻوٽي کي جاندار ڇو چئبو آهي؟"), loc("It grows, uses sunlight and water, and makes seeds", "یہ بڑھتا ہے، دھوپ و پانی لیتا ہے اور بیج بناتا ہے", "اهو وڌي ٿو، سج ۽ پاڻي وٺي ٿو ۽ ٻج ٺاهي ٿو"), loc("It is green in colour", "یہ صرف سبز رنگ کا ہے", "اهو رڳو سائي رنگ جو آهي"), loc("It sits in the field", "یہ کھیت میں کھڑا ہے", "اهو ٻنيءَ ۾ بيٺل آهي"), loc("Think about growth and seeds.", "نشوونما اور بیج یاد کریں۔", "واڌ ويجهه ۽ ٻج ياد ڪريو."), loc("Growth, water uptake, and reproduction define living organisms.", "بڑھنا، پانی لینا اور بیج بنانا جاندار کی نشانیاں ہیں۔", "وڌڻ ۽ ٻج ٺاهڻ جاندار جي نشاني آهي.")),
                (loc("What do ALL living things need to stay alive?", "تمام جانداروں کو زندہ رہنے کے لیے کیا چاہیے؟", "سڀني جاندارن کي زنده رهڻ لاءِ ڇا گهرجي؟"), loc("Water and energy/food", "پانی اور خوراک/توانائی", "پاڻي ۽ خوراڪ/توانائي"), loc("Electricity", "بجلی", "بجلي"), loc("Metal tools", "دھات کے اوزار", "ڌاتوءَ جا اوزار"), loc("Humans, animals, and plants all need water.", "انسان، جانور اور پودے سب کو پانی چاہیے۔", "انسان، جانور ۽ ٻوٽا سڀ پاڻي گهرن ٿا."), loc("All living things need water and energy to survive.", "تمام جانداروں کو پانی اور خوراک درکار ہے۔", "سڀني جاندارن کي پاڻي ۽ خوراڪ گهرجي.")),
                (loc("Can a stone reproduce or grow on its own?", "کیا پتھر خود سے بڑھ سکتا ہے؟", "ڇا پٿر پاڻمرادو وڌي سگهي ٿو؟"), loc("No, stones are non-living", "نہیں، پتھر بے جان ہے", "نه، پٿر بي جان آهي"), loc("Yes, if you water it", "ہاں، پانی دینے سے", "ها، پاڻي ڏيڻ سان"), loc("Yes, in winter", "ہاں، سردیوں میں", "ها، سياري ۾"), loc("Stones are rocks.", "پتھر بے جان ہوتا ہے۔", "پٿر بي جان آهي."), loc("Stones do not grow or reproduce.", "پتھر بے جان ہے۔", "پٿر بي جان آهي.")),
                (loc("Which pair contains ONLY living things?", "کس جوڑے میں صرف جاندار ہیں؟", "ڪهڙي جوڙي ۾ رڳو جاندار آهن؟"), loc("Goat and neem tree", "بکری اور نیم کا درخت", "ٻڪري ۽ نم جو وڻ"), loc("Bucket and clay pot", "بالٹی اور مٹی کا گھڑا", "بالٽي ۽ مٽيءَ جو دلو"), loc("Bicycle and goat", "سائیکل اور بکری", "سائيڪل ۽ ٻڪري"), loc("Both must grow and need water.", "دونوں کا جاندار ہونا ضروری ہے۔", "ٻنهي جو جاندار هئڻ ضروري آهي."), loc("Both a goat and a neem tree are living things.", "بکری اور نیم کا درخت دونوں جاندار ہیں۔", "ٻڪري ۽ نم جو وڻ ٻئي جاندار آهن.")),
            ],
            "sort": {
                "prompt": loc("Sort into Living vs Non-Living:", "جاندار اور بے جان الگ کریں:", "جاندار ۽ بي جان الڳ ڪريو:"),
                "b1": ("living", loc("Living", "جاندار", "جاندار")),
                "b2": ("nonliving", loc("Non-Living", "بے جان", "بي جان")),
                "cards": [
                    ("c1", loc("Wheat plant", "گندم کا پودا", "ڪڻڪ جو ٻوٽو"), "living"),
                    ("c2", loc("Sparrow", "چڑیا", "جهرڪي"), "living"),
                    ("c3", loc("Brick", "اینٹ", "سر"), "nonliving"),
                    ("c4", loc("Plastic jug", "پلاسٹک جگ", "پلاسٽڪ جڳ"), "nonliving"),
                ],
                "ok": loc("Wheat plant and sparrow are living; brick and jug are non-living.", "گندم کا پودا اور چڑیا جاندار ہیں؛ اینٹ اور جگ بے جان۔", "ڪڻڪ جو ٻوٽو ۽ جهرڪي جاندار آهن؛ سر ۽ جڳ بي جان."),
            },
            "sources": ["Single National Curriculum (SNC) Pakistan — General Science Grade 3–4"],
        },
        {
            "id": "sci.l1.plants.02", "subject": "science", "level": "L1", "order": 2, "prerequisites": ["sci.l1.living.01"],
            "skills": ["science.plant_needs"],
            "title": loc("Plants and What They Need to Grow", "پودے اور ان کی نشوونما کی ضروریات", "ٻوٽا ۽ انهن جي واڌ جون ضرورتون"),
            "objective": loc("Identify the four core needs of green plants: sunlight, water, air, and soil nutrients.", "سبز پودوں کی چار بنیادی ضروریات (دھوپ، پانی، ہوا اور مٹی کی غذائیت) پہچاننا۔", "سائي ٻوٽن جون چار بنيادي ضرورتون (اس، پاڻي، هوا ۽ مٽيءَ جي غذائيت) سڃاڻڻ."),
            "body": loc("Green plants make their own food inside their leaves using sunlight, air, and water pulled up through roots. Without sunlight a plant turns pale and weak; without water its leaves wilt.", "سبز پودے دھوپ، ہوا اور جڑوں سے حاصل کیے گئے پانی کی مدد سے پتوں میں اپنی خوراک خود بناتے ہیں۔ دھوپ نہ ملے تو پودا پیلا اور کمزور پڑ جاتا ہے اور پانی کے بغیر مرجھا جاتا ہے۔", "ساوا ٻوٽا سج جي روشني، هوا ۽ پاڙن ذريعي ورتل پاڻيءَ سان پنن ۾ پنهنجي خوراڪ پاڻ ٺاهين ٿا. سج بنا ٻوٽو پيلو ۽ ڪمزور ٿي وڃي ٿو."),
            "visual": "☀️ Sunlight + 💧 Water + 🌬️ Air + 🟤 Soil Nutrients → 🌱 Healthy Plant",
            "caption": loc("Leaves capture sunlight; roots drink water and minerals from soil.", "پتے دھوپ جذب کرتے ہیں اور جڑیں مٹی سے پانی اور نمکیات کھینچتی ہیں۔", "پن اس جذب ڪن ٿا ۽ پاڙون مٽيءَ مان پاڻي وٺن ٿيون."),
            "worked": {
                "title": loc("Worked Example: Why Did a Potted Plant Wilt?", "مثال: گملے کا پودا کیوں مرجھا گیا؟", "مثال: گملي جو ٻوٽو ڇو سڪي ويو؟"),
                "steps": [
                    {"prompt": loc("Check soil moisture", "مٹی کی نمی چیک کریں", "مٽيءَ جي آلاڻ ڏسو"), "calculationOrNote": loc("The soil is completely dry and dusty.", "مٹی بالکل خشک ہے۔", "مٽي بلڪل خشڪ آهي."), "result": loc("Needs water", "پانی کی کمی ہے", "پاڻي گهرجي")},
                    {"prompt": loc("Check light location", "دھوپ کی جگہ دیکھیں", "اس جي جاءِ ڏسو"), "calculationOrNote": loc("It was kept inside a dark cupboard.", "اسے اندھیری الماری میں رکھا گیا تھا۔", "اهو اوندهه ڪٻٽ ۾ رکيل هو."), "result": loc("Move to gentle sunlight", "روشنی میں رکھیں", "روشنيءَ ۾ رکو")},
                ],
            },
            "questions": [
                (loc("Which part of a plant pulls water up from the soil?", "پودے کا کون سا حصہ مٹی سے پانی کھینچتا ہے؟", "ٻوٽي جو ڪهڙو حصو مٽيءَ مان پاڻي ڇڪي ٿو؟"), loc("Roots", "جڑیں", "پاڙون"), loc("Petals", "پھول کی پتیاں", "گل جون پتيون"), loc("Seeds", "بیج", "ٻج"), loc("They grow underground.", "یہ زمین کے اندر ہوتی ہیں۔", "اهي زمين اندر هونديون آهن."), loc("Roots absorb water and minerals from the soil.", "جڑیں مٹی سے پانی جذب کرتی ہیں۔", "پاڙون مٽيءَ مان پاڻي جذب ڪن ٿيون.")),
                (loc("Why do green plants need sunlight?", "سبز پودوں کو دھوپ کیوں چاہیے؟", "سائي ٻوٽن کي اس ڇو گهرجي؟"), loc("To make food in their leaves", "پتوں میں خوراک بنانے کے لیے", "پنن ۾ خوراڪ ٺاهڻ لاءِ"), loc("To stay dry", "خشک رہنے کے لیے", "سڪل رهڻ لاءِ"), loc("To turn brown", "بھورا ہونے کے لیے", "ڀورو ٿيڻ لاءِ"), loc("Leaves use light energy.", "پتے روشنی سے خوراک بناتے ہیں۔", "پن روشنيءَ سان خوراڪ ٺاهين ٿا."), loc("Plants use sunlight in their leaves to produce food.", "پودے دھوپ سے پتوں میں خوراک بناتے ہیں۔", "ٻوٽا اس سان پنن ۾ خوراڪ ٺاهين ٿا.")),
                (loc("What happens if a plant is kept in complete darkness for two weeks?", "اگر پودا دو ہفتے مکمل اندھیرے میں رہے تو کیا ہوگا؟", "جيڪڏهن ٻوٽو ٻه هفتا اوندهه ۾ رهي ته ڇا ٿيندو؟"), loc("It turns pale and weakens", "یہ پیلا اور کمزور ہو جائے گا", "اهو پيلو ۽ ڪمزور ٿي ويندو"), loc("It grows twice as fast", "یہ دگنا تیز بڑھے گا", "اهو ٻيڻو تيز وڌندو"), loc("It produces more fruit", "زیادہ پھل دے گا", "وڌيڪ ميوو ڏيندو"), loc("No sunlight means no food making.", "دھوپ کے بغیر خوراک نہیں بنتی۔", "اس بنا خوراڪ نٿي ٺهي."), loc("Without sunlight, leaves cannot make food and the plant weakens.", "دھوپ کے بغیر پودا کمزور ہو جاتا ہے۔", "اس بنا ٻوٽو ڪمزور ٿئي ٿو.")),
                (loc("Which four things do most green plants need?", "زیادہ تر سبز پودوں کی چار بنیادی ضروریات کیا ہیں؟", "گهڻن سائي ٻوٽن جون چار ضرورتون ڪهڙيون آهن؟"), loc("Sunlight, water, air, and soil nutrients", "دھوپ، پانی، ہوا اور مٹی کی غذائیت", "اس، پاڻي، هوا ۽ مٽيءَ جي غذائيت"), loc("Plastic, oil, stones, and shade", "پلاسٹک، تیل، پتھر اور سایہ", "پلاسٽڪ، تيل، پٿر ۽ ڇانو"), loc("Only darkness and sand", "صرف اندھیرا اور ریت", "رڳو اوندهه ۽ واري"), loc("Check the diagram above.", "اوپر دیا گیا خاکہ دیکھیں۔", "مٿيون خاڪو ڏسو."), loc("Plants rely on sunlight, water, air, and soil nutrients.", "دھوپ، پانی، ہوا اور مٹی کی غذائیت ضروری ہیں۔", "اس، پاڻي، هوا ۽ مٽيءَ جي غذائيت ضروري آهن.")),
                (loc("What happens when soil is completely dry for many days?", "مٹی کئی دن بالکل خشک رہے تو پودے پر کیا اثر ہوگا؟", "مٽي ڪيترائي ڏينهن خشڪ رهي ته ٻوٽي تي ڇا اثر ٿيندو؟"), loc("Leaves wilt and droop", "پتے مرجھا کر لٹک جائیں گے", "پن سڪي ۽ ڪومائجي ويندا"), loc("Leaves turn to metal", "پتے دھات بن جائیں گے", "پن ڌاتو بڻجي ويندا"), loc("Nothing changes", "کوئی فرق نہیں پڑتا", "ڪو فرق نٿو پوي"), loc("Water keeps stems firm.", "پانی تنے کو سیدھا رکھتا ہے۔", "پاڻي ٻوٽي کي تازو رکي ٿو."), loc("Without water, plants wilt quickly.", "پانی کی کمی سے پودے مرجھا جاتے ہیں۔", "پاڻيءَ جي گهٽتائيءَ سان ٻوٽا ڪومائجن ٿا.")),
                (loc("Where does a plant mostly take in air and sunlight?", "پودا زیادہ تر ہوا اور دھوپ کس حصے سے لیتا ہے؟", "ٻوٽو گهڻو ڪري هوا ۽ اس ڪهڙي حصي سان وٺي ٿو؟"), loc("Leaves", "پتے", "پن"), loc("Deep rocks", "گہرے پتھر", "پٿر"), loc("Dry bark only", "صرف خشک چھال", "رڳو سڪل کل"), loc("Green flat surfaces catch light.", "سبز پتے روشنی پکڑتے ہیں۔", "ساوا پن روشني وٺن ٿا."), loc("Green leaves capture sunlight and exchange air.", "سبز پتے دھوپ اور ہوا جذب کرتے ہیں۔", "ساوا پن اس ۽ هوا جذب ڪن ٿا.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Helps a plant grow' vs 'Harms a plant':", "'پودے کی مدد کرنے والے' اور 'نقصان دہ' الگ کریں:", "'ٻوٽي لاءِ مفيد' ۽ 'نقصانڪار' الڳ ڪريو:"),
                "b1": ("helps", loc("Helps plant grow", "پودے کے لیے مفید", "ٻوٽي لاءِ مفيد")),
                "b2": ("harms", loc("Harms plant", "پودے کے لیے نقصان دہ", "ٻوٽي لاءِ نقصانڪار")),
                "cards": [
                    ("c1", loc("Gentle sunlight", "مناسب دھوپ", "مناسب اس"), "helps"),
                    ("c2", loc("Clean water", "صاف پانی", "صاف پاڻي"), "helps"),
                    ("c3", loc("Total darkness", "مکمل اندھیرا", "مڪمل اوندهه"), "harms"),
                    ("c4", loc("Pouring engine oil on soil", "مٹی میں انجن آئل ڈالنا", "مٽيءَ ۾ انجن آئل وجهڻ"), "harms"),
                ],
                "ok": loc("Sunlight and water help plants; total darkness and engine oil harm them.", "دھوپ اور پانی مفید ہیں؛ اندھیرا اور انجن آئل نقصان دہ۔", "اس ۽ پاڻي مفيد آهن؛ اوندهه ۽ انجن آئل نقصانڪار."),
            },
            "sources": ["Single National Curriculum (SNC) Pakistan — General Science Grade 4"],
        },
        {
            "id": "sci.l1.materials.03", "subject": "science", "level": "L1", "order": 3, "prerequisites": ["sci.l1.living.01"],
            "skills": ["science.materials"],
            "title": loc("Materials: What Everyday Things Are Made Of", "مادے: روزمرہ اشیاء کس چیز سے بنتی ہیں", "مادا: روزمره جون شيون ڪهڙي شيءِ مان ٺهن ٿيون"),
            "objective": loc("Identify wood, clay, metal, cloth, and plastic and match each material to its practical property.", "لکڑی، مٹی، دھات، کپڑے اور پلاسٹک کی خصوصیات اور روزمرہ استعمال پہچاننا۔", "ڪاٺ، مٽي، ڌاتو، ڪپڙي ۽ پلاسٽڪ جون خوبيون ۽ استعمال سڃاڻڻ."),
            "body": loc("Every object is made from a material chosen for its properties. Metal conducts heat well for cooking pots; clay keeps drinking water cool in summer; cotton cloth breathes in heat; plastic is waterproof for buckets.", "ہر چیز اس کی خصوصیات کے مطابق خاص مادے سے بنائی جاتی ہے۔ دھات گرمی پہنچاتی ہے اس لیے برتن بنتے ہیں، مٹی کا گھڑا پانی ٹھنڈا رکھتا ہے، سوتی کپڑا گرمی میں آرام دہ ہے اور پلاسٹک پانی روکتا ہے۔", "هر شيءِ ان جي خاصيت موجب ٺاهي ويندي آهي. ڌاتو گرمي پهچائي ٿو تنهنڪري ديڳڙا ٺهن ٿا، مٽيءَ جو دلو پاڻي ٿڌو رکي ٿو ۽ سوتي ڪپڙو گرميءَ ۾ آرام ڏئي ٿو."),
            "visual": "Metal (heat/strong) · Clay (cooling) · Cotton (breathable) · Plastic (waterproof)",
            "caption": loc("Choose materials by whether you need strength, heat, cooling, or waterproofing.", "مضبوطی، گرمی، ٹھنڈک یا پانی روکنے کے مطابق درست مادہ منتخب کریں۔", "مضبوطي، گرمي، ٿڌڪ يا پاڻي روڪڻ موجب صحيح مادو چونڊيو."),
            "worked": {
                "title": loc("Worked Example: Why Cooking Pots Have Wooden Handles", "مثال: پتیلی کا دستہ لکڑی کا کیوں ہوتا ہے؟", "مثال: ديڳڙي جو دستو ڪاٺ جو ڇو هوندو آهي؟"),
                "steps": [
                    {"prompt": loc("Check the pot body (metal)", "برتن کے حصے (دھات) کو دیکھیں", "ديڳڙي جو جسم (ڌاتو) ڏسو"), "calculationOrNote": loc("Metal heats up fast to cook food.", "دھات جلدی گرم ہو کر کھانا پکاتی ہے۔", "ڌاتو جلدي گرم ٿي کاڌو پچائي ٿو."), "result": loc("Good heat conductor", "گرمی کا اچھا موصل", "گرميءَ جو سٺو موصل")},
                    {"prompt": loc("Check the handle (wood)", "لکڑی کے دستے کو دیکھیں", "ڪاٺ جو دستو ڏسو"), "calculationOrNote": loc("Wood stays cool so your hand does not burn.", "لکڑی ٹھنڈی رہتی ہے تاکہ ہاتھ نہ جلے۔", "ڪاٺ ٿڌو رهي ٿو ته هٿ نه سڙي."), "result": loc("Heat insulator", "گرمی روکنے والا", "گرمي روڪيندڙ")},
                ],
            },
            "questions": [
                (loc("Why is a cooking pot made of metal rather than wood?", "کھانا پکانے کی دیگچی لکڑی کے بجائے دھات کی کیوں بنتی ہے؟", "کاڌي پچائڻ جي ديڳڙي ڪاٺ بدران ڌاتوءَ جي ڇو ٺهي ٿي؟"), loc("Metal conducts heat and does not burn", "دھات گرمی پہنچاتی ہے اور جلتی نہیں", "ڌاتو گرمي پهچائي ٿو ۽ سڙي نٿو"), loc("Wood is heavier", "لکڑی زیادہ بھاری ہے", "ڪاٺ وڌيڪ ڳرو آهي"), loc("Metal melts in water", "دھات پانی میں گھل جاتی ہے", "ڌاتو پاڻيءَ ۾ ڳري وڃي ٿو"), loc("Think about fire under the pot.", "آگ اور گرمی کے بارے میں سوچیں۔", "باهه ۽ گرميءَ بابت سوچيو."), loc("Metal transfers heat safely without catching fire.", "دھات بغیر جلے گرمی کھانے تک پہنچاتی ہے۔", "ڌاتو بنا سڙڻ جي گرمي پهچائي ٿو.")),
                (loc("Which material is best for summer clothing in Pakistan?", "پاکستان کی گرمیوں میں لباس کے لیے کون سا مادہ سب سے بہتر ہے؟", "پاڪستان جي اونهاري ۾ ڪپڙن لاءِ ڪهڙو مادو بهتر آهي؟"), loc("Cotton cloth", "سوتی کپڑا", "سوتي ڪپڙو"), loc("Thick plastic sheet", "موٹی پلاسٹک شیٹ", "ٿلهي پلاسٽڪ"), loc("Iron wire", "لوہے کی تار", "لوهه جي تار"), loc("Cotton lets air pass through.", "سوتی کپڑے سے ہوا گزرتی ہے۔", "سوتي ڪپڙي مان هوا گذري ٿي."), loc("Cotton cloth is light, breathable, and absorbs sweat.", "سوتی کپڑا ہلکا اور ہوا دار ہوتا ہے۔", "سوتي ڪپڙو هلڪو ۽ هوادار آهي.")),
                (loc("Why do earthen matkas (clay pots) keep water cool?", "مٹی کا گھڑا پانی کو ٹھنڈا کیوں رکھتا ہے؟", "مٽيءَ جو دلو پاڻيءَ کي ٿڌو ڇو رکي ٿو؟"), loc("Tiny pores allow slow evaporation that cools the water", "باریک مساموں سے ہلکی تبخیر پانی کو ٹھنڈا کرتی ہے", "ننڍڙن سوراخن مان بخار اڏامڻ سان پاڻي ٿڌو رهي ٿو"), loc("Clay contains ice", "مٹی میں برف ہوتی ہے", "مٽيءَ ۾ برف هوندي آهي"), loc("Clay blocks all air", "مٹی ہوا روک دیتی ہے", "مٽي هوا روڪي ٿي"), loc("Evaporation cools surfaces.", "تبخیر سے ٹھنڈک پیدا ہوتی ہے۔", "بخار اڏامڻ سان ٿڌڪ ٿئي ٿي."), loc("Evaporation through clay pores naturally cools stored water.", "مٹی کے مساموں سے تبخیر پانی ٹھنڈا رکھتی ہے۔", "مٽيءَ جي سوراخن مان تبخير پاڻي ٿڌو رکي ٿي.")),
                (loc("Which material is waterproof and used for rain covers?", "کون سا مادہ پانی روکتا ہے اور بارش سے بچاؤ میں کام آتا ہے؟", "ڪهڙو مادو پاڻي روڪي ٿو ۽ مينهن کان بچاءُ ۾ ڪم اچي ٿو؟"), loc("Plastic", "پلاسٹک", "پلاسٽڪ"), loc("Dry paper", "خشک کاغذ", "سڪل ڪاغذ"), loc("Cotton wool", "روئی", "ڪپهه"), loc("Water runs right off it.", "اس پر سے پانی پھسل جاتا ہے۔", "ان تان پاڻي لڙهي وڃي ٿو."), loc("Plastic is waterproof and shields grain or goods from rain.", "پلاسٹک پانی نہیں گزرنے دیتا۔", "پلاسٽڪ پاڻي روڪي ٿو.")),
                (loc("Why should plastic bags never be burned in open piles?", "پلاسٹک کی تھیلیاں کھلے عام کیوں نہیں جلانی چاہئیں؟", "پلاسٽڪ جون ٿيلهيون کليل جاءِ تي ڇو نه ساڙڻ گهرجن؟"), loc("They release toxic smoke harmful to lungs", "ان سے زہریلا دھواں نکلتا ہے جو پھیپھڑوں کو نقصان دیتا ہے", "انهن مان زهريلو دونهون نڪري ٿو جيڪو ڦڦڙن لاءِ نقصانڪار آهي"), loc("They turn into drinking water", "وہ پینے کا پانی بن جاتی ہیں", "اهي پيئڻ جو پاڻي بڻجي وڃن ٿيون"), loc("They cool the air", "ہوا کو ٹھنڈا کرتی ہیں", "هوا کي ٿڌو ڪن ٿيون"), loc("Think about smoke inhalation.", "دھوئیں کے نقصان سوچیں۔", "دونهي جو نقصان سوچيو."), loc("Burning plastic creates harmful fumes; reuse or dispose of it safely.", "پلاسٹک جلانے سے زہریلا دھواں پیدا ہوتا ہے۔", "پلاسٽڪ ساڙڻ سان زهريلو دونهون پيدا ٿئي ٿو.")),
                (loc("Which material is naturally magnetic?", "کون سا مادہ مقناطیس سے چپکتا ہے؟", "ڪهڙو مادو مقناطيس سان چمبڙي ٿو؟"), loc("Iron", "لوہا", "لوهه"), loc("Wood", "لکڑی", "ڪاٺ"), loc("Clay", "مٹی", "مٽي"), loc("Think of nails and tools.", "کیل اور اوزار یاد کریں۔", "ڪوڪا ۽ اوزار ياد ڪريو."), loc("Iron and steel are attracted to magnets.", "لوہا مقناطیس سے چپکتا ہے۔", "لوهه مقناطيس سان چمبڙي ٿو.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Natural material' vs 'Manufactured material':", "'قدرتی مادہ' اور 'انسان کا بنایا مادہ' الگ کریں:", "'قدرتي مادو' ۽ 'هٿرادو مادو' الڳ ڪريو:"),
                "b1": ("natural", loc("Natural", "قدرتی", "قدرتي")),
                "b2": ("made", loc("Manufactured", "مصنوعی / تیار کردہ", "هٿرادو")),
                "cards": [
                    ("c1", loc("Wood", "لکڑی", "ڪاٺ"), "natural"),
                    ("c2", loc("Cotton", "کپاس / روئی", "ڪپهه"), "natural"),
                    ("c3", loc("Plastic bottle", "پلاسٹک بوتل", "پلاسٽڪ بوتل"), "made"),
                    ("c4", loc("Glass sheet", "شیشے کی شیٹ", "شيشي جي شيٽ"), "made"),
                ],
                "ok": loc("Wood and cotton come directly from nature; plastic and glass are manufactured.", "لکڑی اور کپاس قدرتی ہیں؛ پلاسٹک اور شیشہ تیار کردہ۔", "ڪاٺ ۽ ڪپهه قدرتي آهن؛ پلاسٽڪ ۽ شيشو هٿرادو."),
            },
            "sources": ["Single National Curriculum (SNC) Pakistan — General Science Grade 4"],
        },
        {
            "id": "sci.l1.seasons.04", "subject": "science", "level": "L1", "order": 4, "prerequisites": ["sci.l1.plants.02"],
            "skills": ["science.seasons_pakistan"],
            "title": loc("Seasons and Weather in Pakistan", "پاکستان کے موسم اور آب و ہوا", "پاڪستان جون موسمون ۽ آبهوا"),
            "objective": loc("Identify Pakistan's four seasons plus the monsoon rains, and link weather patterns to daily life and farming.", "پاکستان کے چار موسم اور مون سون بارشیں پہچاننا اور انہیں روزمرہ زندگی و زراعت سے جوڑنا۔", "پاڪستان جون چار موسمون ۽ مون سون مينهن سڃاڻڻ ۽ انهن کي زراعت سان ڳنڍڻ."),
            "body": loc("Pakistan experiences hot summers (May–June), monsoon rains (July–September), mild autumn (October–November), cool winters (December–February), and pleasant spring (March–April). Weather shapes what we wear, how we store water, and when crops are sown.", "پاکستان میں شدید گرمی (مئی تا جون)، مون سون بارشیں (جولائی تا ستمبر)، خزاں (اکتوبر تا نومبر)، سردی (دسمبر تا فروری) اور بہار (مارچ تا اپریل) کے موسم آتے ہیں۔ موسم ہمارے لباس اور فصلوں کی بوائی طے کرتا ہے۔", "پاڪستان ۾ سخت گرمي (مئي–جون)، مون سون برساتون (جولاءِ–سيپٽمبر)، خزان، سيارو ۽ بهار جون موسمون اچن ٿيون. موسم اسان جي لباس ۽ فصلن جي پوکائي طئي ڪري ٿي."),
            "visual": "Winter (Dec–Feb) → Spring (Mar–Apr) → Summer (May–Jun) → Monsoon (Jul–Sep) → Autumn (Oct–Nov)",
            "caption": loc("Monsoon rains refill rivers and reservoirs but can also bring flash floods.", "مون سون بارشیں دریا اور ڈیم بھرتی ہیں مگر سیلاب کا خطرہ بھی لا سکتی ہیں۔", "مون سون برساتون درياهه ڀرين ٿيون پر ٻوڏ جو خطرو به آڻي سگهن ٿيون."),
            "worked": {
                "title": loc("Worked Example: Preparing for July Monsoon", "مثال: جولائی کے مون سون کی تیاری", "مثال: جولاءِ جي مون سون جي تياري"),
                "steps": [
                    {"prompt": loc("Check roof and courtyard drains", "چھت اور صحن کی نالیاں چیک کریں", "ڇت ۽ اڱڻ جون ناليون چيڪ ڪريو"), "calculationOrNote": loc("Clear leaves and mud before heavy rain.", "تیز بارش سے پہلے نالیاں صاف کریں۔", "تيز مينهن کان اڳ ناليون صاف ڪريو."), "result": loc("Prevents standing water", "پانی جمع نہیں ہوتا", "پاڻي بيهي نٿو")},
                    {"prompt": loc("Cover stored grain", "ذخیرہ شدہ اناج ڈھانپیں", "رکيل اناج ڍڪيو"), "calculationOrNote": loc("Moisture spoils grain in storage.", "نمی سے اناج خراب ہو جاتا ہے۔", "آلاڻ سان اناج خراب ٿئي ٿو."), "result": loc("Keeps harvest dry", "فصل خشک رہتی ہے", "فصل سڪل رهي ٿي")},
                ],
            },
            "questions": [
                (loc("When do monsoon rains typically arrive in Pakistan?", "پاکستان میں مون سون کی بارشیں عموماً کب آتی ہیں؟", "پاڪستان ۾ مون سون جون برساتون عام طور ڪڏهن پون ٿيون؟"), loc("July to September", "جولائی تا ستمبر", "جولاءِ کان سيپٽمبر"), loc("January to February", "جنوری تا فروری", "جنوري کان فيبروري"), loc("November to December", "نومبر تا دسمبر", "نومبر کان ڊسمبر"), loc("They follow the peak summer heat.", "یہ شدید گرمی کے بعد آتی ہیں۔", "اهي سخت گرميءَ کان پوءِ اچن ٿيون."), loc("Monsoon rains usually fall between July and September.", "مون سون جولائی سے ستمبر تک ہوتا ہے۔", "مون سون جولاءِ کان سيپٽمبر تائين هوندو آهي.")),
                (loc("Which months are usually the coldest in most of Pakistan?", "پاکستان کے بیشتر علاقوں میں سب سے زیادہ سردی کن مہینوں میں ہوتی ہے؟", "پاڪستان جي گهڻن علائقن ۾ سڀ کان وڌيڪ سيءُ ڪهڙن مهينن ۾ پوي ٿو؟"), loc("December and January", "دسمبر اور جنوری", "ڊسمبر ۽ جنوري"), loc("May and June", "مئی اور جون", "مئي ۽ جون"), loc("July and August", "جولائی اور اگست", "جولاءِ ۽ آگسٽ"), loc("Think of winter nights.", "سردی کی راتیں یاد کریں۔", "سياري جون راتيون ياد ڪريو."), loc("December and January are the coldest winter months.", "دسمبر اور جنوری سرد ترین مہینے ہیں۔", "ڊسمبر ۽ جنوري سڀ کان ٿڌا مهينا آهن.")),
                (loc("Why is checking Pakistan Meteorological Department (PMD) weather alerts helpful?", "محکمہ موسمیات (PMD) کی پیش گوئی سننا کیوں مفید ہے؟", "موسميات کاتي (PMD) جون اڳڪٿيون ٻڌڻ ڇو مفيد آهي؟"), loc("Families can protect crops and prepare for heatwaves or floods", "خاندان فصل بچا سکتے ہیں اور گرمی یا سیلاب کی تیاری کر سکتے ہیں", "خاندان فصل بچائي سگهن ٿا ۽ گرمي يا ٻوڏ جي تياري ڪري سگهن ٿا"), loc("It changes the sun's path", "یہ سورج کا راستہ بدل دیتی ہے", "اهو سج جو رستو بدلائي ٿو"), loc("It makes rain stop immediately", "بارش فوراً رک جاتی ہے", "مينهن فوري بند ٿي وڃي ٿو"), loc("Early warning gives time to act.", "پیشگی اطلاع سے تیاری کا وقت ملتا ہے۔", "اڳواٽ اطلاع سان تياريءَ جو وقت ملي ٿو."), loc("Forecasts help families and farmers plan safely.", "پیش گوئی سے خاندان اور کسان محفوظ منصوبہ بندی کرتے ہیں۔", "اڳڪٿي سان محفوظ تياري ممڪن آهي.")),
                (loc("What is the main difference between weather and season?", "روزانہ موسم (Weather) اور رُت (Season) میں کیا فرق ہے؟", "روزاني موسم ۽ رُت (Season) ۾ ڇا فرق آهي؟"), loc("Weather can change daily; seasons last several months", "موسم روز بدل سکتا ہے جبکہ رُت کئی مہینے رہتی ہے", "موسم روز بدلجي سگهي ٿي؛ رُت ڪيترائي مهينا رهي ٿي"), loc("They are always identical", "دونوں بالکل ایک ہیں", "ٻئي هڪ جهڙا آهن"), loc("Seasons change every hour", "رُت ہر گھنٹے بدلتی ہے", "رُت هر ڪلاڪ بدلجي ٿي"), loc("A rainy day can happen inside a dry month.", "خشک مہینے میں ایک دن بارش ہو سکتی ہے۔", "هڪ ڏينهن مينهن پئجي سگهي ٿو."), loc("Weather describes day-to-day conditions; seasons are multi-month patterns.", "موسم روزمرہ کیفیت ہے اور رُت طویل دورانیہ۔", "موسم روزاني حالت آهي ۽ رُت گهڻن مهينن جو دور آهي.")),
                (loc("Which season immediately follows winter in Pakistan?", "پاکستان میں سردی کے فوراً بعد کون سا موسم آتا ہے؟", "پاڪستان ۾ سياري کان فوري پوءِ ڪهڙي موسم اچي ٿي؟"), loc("Spring (March–April)", "بہار (مارچ تا اپریل)", "بهار (مارچ–اپريل)"), loc("Monsoon", "مون سون", "مون سون"), loc("Autumn", "خزاں", "خزان"), loc("Flowers bloom and wheat ripens.", "پھول کھلتے ہیں اور گندم پکتی ہے۔", "گل ٽڙن ٿا ۽ ڪڻڪ پچي ٿي."), loc("Spring arrives in March–April right after winter.", "سردی کے بعد بہار آتی ہے۔", "سياري کان پوءِ بهار اچي ٿي.")),
                (loc("During May–June heatwaves, when is it safest to do outdoor work?", "مئی جون کی شدید گرمی میں باہر کام کرنے کا محفوظ وقت کون سا ہے؟", "مئي جون جي سخت گرميءَ ۾ ٻاهر ڪم ڪرڻ جو محفوظ وقت ڪهڙو آهي؟"), loc("Early morning or late afternoon", "صبح سویرے یا شام کے وقت", "صبح سوير يا شام جو"), loc("At 2:00 PM under direct sun", "دوپہر ۲ بجے تیز دھوپ میں", "منجهند ۲ وڳي تيز اس ۾"), loc("Without drinking any water", "بغیر پانی پیے", "پاڻي پيئڻ بنا"), loc("Avoid peak midday sun.", "دوپہر کی تیز دھوپ سے بچیں۔", "منجهند جي تيز اس کان بچو."), loc("Working early morning or late afternoon reduces heatstroke risk.", "صبح یا شام کو کام کرنے سے لو لگنے کا خطرہ کم ہوتا ہے۔", "صبح يا شام ڪم ڪرڻ سان گرميءَ جو خطرو گهٽجي ٿو.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Summer / Monsoon habits' vs 'Winter habits':", "'گرمی / مون سون' اور 'سردی' کی عادات الگ کریں:", "'اونهاري / مون سون' ۽ 'سياري' جون عادتون الڳ ڪريو:"),
                "b1": ("summer", loc("Summer / Monsoon", "گرمی / مون سون", "اونهارو / مون سون")),
                "b2": ("winter", loc("Winter", "سردی", "سيارو")),
                "cards": [
                    ("c1", loc("Wear light cotton clothes", "ہلکے سوتی کپڑے پہننا", "هلڪا سوتي ڪپڙا پائڻ"), "summer"),
                    ("c2", loc("Clear rainwater drains", "بارش کی نالیاں صاف کرنا", "مينهن جون ناليون صاف ڪرڻ"), "summer"),
                    ("c3", loc("Wear warm wool shawl", "گرم اونی شال اوڑھنا", "گرم شال پائڻ"), "winter"),
                    ("c4", loc("Protect seedlings from frost", "پودوں کو کہر سے بچانا", "ٻوٽن کي پارو کان بچائڻ"), "winter"),
                ],
                "ok": loc("Cotton and drain clearing fit summer/monsoon; warm wool and frost protection fit winter.", "سوتی کپڑے گرمی کے لیے اور گرم شال سردی کے لیے۔", "سوتي ڪپڙا اونهاري لاءِ ۽ گرم شال سياري لاءِ."),
            },
            "sources": ["Pakistan Meteorological Department (PMD) Seasonal Overview", "Single National Curriculum (SNC) General Science"],
        },
        {
            "id": "sci.l2.watercycle.05", "subject": "science", "level": "L2", "order": 5, "prerequisites": ["sci.l1.seasons.04"],
            "skills": ["science.water_cycle"],
            "title": loc("The Water Cycle: Evaporation, Clouds & Rain", "پانی کا چکر: تبخیر، بادل اور بارش", "پاڻيءَ جو چڪر: بخار، ڪڪر ۽ مينهن"),
            "objective": loc("Explain how water moves continuously through evaporation, condensation, precipitation, and collection.", "تبخیر، تکثیف (بادل بننا)، بارش اور زمین میں پانی جمع ہونے کے چکر کو سمجھنا۔", "بخار بڻجڻ، ڪڪر ٺهڻ، مينهن پوڻ ۽ پاڻي گڏ ٿيڻ جي چڪر کي سمجهڻ."),
            "body": loc("The sun warms water in rivers, canals, and seas so it rises into the air as invisible water vapour (evaporation). High in the cool sky, vapour cools into tiny droplets forming clouds (condensation). When droplets grow heavy, they fall as rain or snow (precipitation) and flow back into rivers and groundwater.", "سورج کی گرمی سے دریاؤں، نہروں اور سمندر کا پانی بھاپ بن کر اوپر اٹھتا ہے (تبخیر)۔ اوپر ٹھنڈی ہوا میں یہ بھاپ ننھے قطروں میں بدل کر بادل بناتی ہے (تکثیف)۔ پھر یہی پانی بارش یا برف بن کر زمین، دریاؤں اور زیرِ زمین پانی میں واپس آتا ہے۔", "سج جي گرميءَ سان درياهن ۽ سمنڊ جو پاڻي بخار بڻجي مٿي چڙهي ٿو. مٿي ٿڌي هوا ۾ ڪڪر ٺهن ٿا ۽ پوءِ مينهن يا برف بڻجي زمين ۽ درياهن ۾ واپس اچي ٿو."),
            "visual": "🌊 River/Sea → ☀️ Evaporation → ☁️ Condensation (Clouds) → 🌧️ Rain → 🏞️ Rivers & Groundwater",
            "caption": loc("The same water cycles endlessly — protecting rivers and groundwater protects everyone.", "وہی پانی بار بار گردش کرتا ہے؛ دریاؤں اور زیرِ زمین پانی کی حفاظت سب کی حفاظت ہے۔", "اهو ئي پاڻي بار بار ڦري ٿو؛ درياهن ۽ زيرزمين پاڻيءَ جي حفاظت سڀني جي حفاظت آهي."),
            "worked": {
                "title": loc("Worked Example: Why Wet Clothes Dry Faster in Sunlight", "مثال: گیلے کپڑے دھوپ میں جلدی کیوں سوکھتے ہیں؟", "مثال: آلا ڪپڙا اس ۾ جلدي ڇو سڪن ٿا؟"),
                "steps": [
                    {"prompt": loc("Sun warms the wet cloth", "دھوپ گیلے کپڑے کو گرم کرتی ہے", "اس آلي ڪپڙي کي گرم ڪري ٿي"), "calculationOrNote": loc("Liquid water turns into vapour.", "مائع پانی بھاپ بن جاتا ہے۔", "پاڻي بخار بڻجي هوا ۾ ملي وڃي ٿو."), "result": loc("Evaporation", "تبخیر", "بخار بڻجڻ")},
                    {"prompt": loc("Breeze carries vapour away", "ہوا بھاپ کو دور لے جاتی ہے", "هوا بخار کي پري کڻي وڃي ٿي"), "calculationOrNote": loc("Cloth becomes dry.", "کپڑا خشک ہو جاتا ہے۔", "ڪپڙو سڪي وڃي ٿو."), "result": loc("Faster drying", "جلدی سوکھنا", "جلدي سڪڻ")},
                ],
            },
            "questions": [
                (loc("What is it called when liquid water turns into water vapour in the sun?", "دھوپ میں پانی کے بھاپ بن کر اڑنے کو کیا کہتے ہیں؟", "اس ۾ پاڻيءَ جي بخار بڻجي اڏامڻ کي ڇا چئبو آهي؟"), loc("Evaporation", "تبخیر (Evaporation)", "بخار بڻجڻ (Evaporation)"), loc("Freezing", "جمنا", "ڄمڻ"), loc("Digging", "کھدائی", "کوٽائي"), loc("Think of wet clothes drying.", "گیلے کپڑے سوکھنا یاد کریں۔", "آلا ڪپڙا سڪڻ ياد ڪريو."), loc("Evaporation turns liquid water into invisible vapour.", "تبخیر میں پانی بھاپ بن کر ہوا میں شامل ہوتا ہے۔", "بخار بڻجڻ ۾ پاڻي هوا ۾ شامل ٿئي ٿو.")),
                (loc("How do clouds form high in the sky?", "آسمان کی بلندی پر بادل کیسے بنتے ہیں؟", "آسمان ۾ مٿي ڪڪر ڪيئن ٺهن ٿا؟"), loc("Warm vapour cools into tiny water droplets (condensation)", "بھاپ ٹھنڈی ہو کر ننھے قطروں میں بدلتی ہے (تکثیف)", "بخار ٿڌو ٿي ننڍن قطرن ۾ بدلجي ٿو"), loc("Dust turns into rocks", "مٹی پتھر بن جاتی ہے", "مٽي پٿر بڻجي ٿي"), loc("Trees push water up", "درخت پانی پھینکتے ہیں", "وڻ پاڻي اڇلائين ٿا"), loc("Cool air turns steam back into drops.", "ٹھنڈی ہوا بھاپ کو قطرے بناتی ہے۔", "ٿڌي هوا بخار کي قطرا بڻائي ٿي."), loc("Condensation cools water vapour into cloud droplets.", "تکثیف سے بادل بنتے ہیں۔", "بخار ٿڌو ٿيڻ سان ڪڪر ٺهن ٿا.")),
                (loc("What powers the water cycle?", "پانی کے چکر کو کون سی توانائی چلاتی ہے؟", "پاڻيءَ جي چڪر کي ڪهڙي توانائي هلائي ٿي؟"), loc("Energy from the Sun", "سورج کی گرمی / توانائی", "سج جي گرمي / توانائي"), loc("Car engines", "گاڑیوں کے انجن", "گاڏين جا انجن"), loc("Street lights", "اسٹریٹ لائٹس", "اسٽريٽ لائيٽس"), loc("What warms seas and rivers?", "دریا اور سمندر کو کون گرم کرتا ہے؟", "درياهن ۽ سمنڊ کي ڪير گرم ڪري ٿو؟"), loc("Solar heat drives evaporation across oceans and rivers.", "سورج کی گرمی تبخیر کی اصل طاقت ہے۔", "سج جي گرمي بخار پيدا ڪري ٿي.")),
                (loc("Where does rainwater go after hitting the ground?", "بارش کا پانی زمین پر گرنے کے بعد کہاں جاتا ہے؟", "مينهن جو پاڻي زمين تي پوڻ کان پوءِ ڪٿي وڃي ٿو؟"), loc("Into streams, rivers, soil, and underground aquifers", "نالوں، دریاؤں، مٹی اور زیرِ زمین ذخائر میں", "ندين، درياهن، مٽي ۽ زيرزمين ذخيرن ۾"), loc("It vanishes forever", "ہمیشہ کے لیے غائب ہو جاتا ہے", "هميشه لاءِ غائب ٿي وڃي ٿو"), loc("It turns into metal", "دھات بن جاتا ہے", "ڌاتو بڻجي وڃي ٿو"), loc("Water is conserved in the cycle.", "پانی زمین اور دریاؤں میں جمع ہوتا ہے۔", "پاڻي زمين ۽ درياهن ۾ گڏ ٿئي ٿو."), loc("Rain refills surface water and groundwater.", "بارش دریاؤں اور زیرِ زمین پانی کو بھرتی ہے۔", "مينهن درياهن ۽ زيرزمين پاڻي ڀري ٿو.")),
                (loc("Why do water droplets appear on the outside of a cold steel glass in summer?", "گرمیوں میں ٹھنڈے گلاس کے باہر پانی کے قطرے کیوں جم جاتے ہیں؟", "اونهاري ۾ ٿڌي گلاس جي ٻاهر پاڻيءَ جا قطرا ڇو ڄمي وڃن ٿا؟"), loc("Water vapour in warm air condenses on the cold glass", "ہوا میں موجود بھاپ ٹھنڈے گلاس سے لگ کر قطرے بنتی ہے", "هوا ۾ موجود بخار ٿڌي گلاس تي لڳي قطرا بڻجن ٿا"), loc("The steel glass is leaking", "گلاس میں سوراخ ہے", "گلاس ۾ سوراخ آهي"), loc("Water jumps over the rim", "پانی کنارے سے اچھلتا ہے", "پاڻي ڪناري تان ٽپي ٿو"), loc("This is condensation in action.", "یہ تکثیف کی سادہ مثال ہے۔", "هي بخار ٿڌو ٿي قطرا بڻجڻ جو مثال آهي."), loc("Humid air cools against the glass and condenses into droplets.", "ہوا کی نمی ٹھنڈی سطح پر قطرے بناتی ہے۔", "هوا جي آلاڻ ٿڌي گلاس تي قطرا بڻائي ٿي.")),
                (loc("How can farmers reduce water lost to evaporation in summer?", "کسان گرمیوں میں تبخیر سے پانی کا ضیاع کیسے کم کر سکتے ہیں؟", "هاري اونهاري ۾ بخار ذريعي پاڻيءَ جو ضايع ٿيڻ ڪيئن گهٽائي سگهن ٿا؟"), loc("Irrigate early morning or evening and use mulch", "صبح یا شام کو آبپاشی کریں اور ملچنگ استعمال کریں", "صبح يا شام جو پاڻي ڏيو ۽ ملچنگ استعمال ڪريو"), loc("Irrigate only at hot midday", "صرف تیز دوپہر میں پانی دیں", "رڳو تيز منجهند ۾ پاڻي ڏيو"), loc("Leave broken channels leaking", "ٹوٹی نالیاں کھلی چھوڑ دیں", "ٽٽل ناليون کليل ڇڏيو"), loc("Less midday sun means less evaporation.", "کم دھوپ میں پانی کم اڑتا ہے۔", "گهٽ اس ۾ پاڻي گهٽ اڏامي ٿو."), loc("Irrigating in cooler hours saves substantial water.", "ٹھنڈے اوقات میں آبپاشی سے پانی بچتا ہے۔", "ٿڌي وقت ۾ پاڻي ڏيڻ سان پاڻي بچي ٿو.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Water rising (Evaporation)' vs 'Water falling/cooling':", "'پانی اوپر جانا (تبخیر)' اور 'ٹھنڈا ہو کر نیچے آنا' الگ کریں:", "'پاڻي مٿي وڃڻ (بخار)' ۽ 'ٿڌو ٿي هيٺ اچڻ' الڳ ڪريو:"),
                "b1": ("up", loc("Evaporation (rising)", "تبخیر (اوپر جانا)", "بخار (مٿي وڃڻ)")),
                "b2": ("down", loc("Condensation / Rain", "بادل / بارش", "ڪڪر / مينهن")),
                "cards": [
                    ("c1", loc("Puddle drying in the sun", "دھوپ میں جوہڑ سوکھنا", "اس ۾ پاڻي سڪڻ"), "up"),
                    ("c2", loc("Steam rising from boiling pot", "ابلتے برتن سے بھاپ اٹھنا", "ٽهڪندڙ ديڳڙي مان ٻاڦ"), "up"),
                    ("c3", loc("Monsoon rain falling", "مون سون کی بارش", "مون سون مينهن"), "down"),
                    ("c4", loc("Morning dew on grass", "گھاس پر صبح کی شبنم", "گھاهه تي صبح جي ماڪ"), "down"),
                ],
                "ok": loc("Drying puddles and steam are evaporation; rain and dew are condensation/precipitation.", "جوہڑ سوکھنا اور بھاپ تبخیر ہیں؛ بارش اور شبنم تکثیف و برسات۔", "پاڻي سڪڻ ۽ ٻاڦ بخار آهن؛ مينهن ۽ ماڪ ٿڌو ٿيڻ."),
            },
            "sources": ["Single National Curriculum (SNC) Pakistan — General Science Grade 5"],
        },
        {
            "id": "sci.l2.machines.06", "subject": "science", "level": "L2", "order": 6, "prerequisites": ["sci.l1.materials.03"],
            "skills": ["science.simple_machines"],
            "title": loc("Simple Machines in Everyday Life", "روزمرہ زندگی میں سادہ مشینیں", "روزمره جي زندگيءَ ۾ ساديون مشينون"),
            "objective": loc("Recognise levers, pulleys, ramps (inclined planes), and wheels in village and household tools.", "گاؤں اور گھر کے اوزاروں میں لیور، چرخی، ڈھلوان اور پہیے کی شناخت کرنا۔", "ڳوٺ ۽ گهر جي اوزارن ۾ ليور، چرخي، ڍلوان ۽ ڦيٿي جي سڃاڻپ ڪرڻ."),
            "body": loc("Simple machines make heavy work easier by changing the direction or size of force. A pulley at a well lets you pull downward to lift a bucket up; a wooden ramp lets you roll a sack onto a cart; a wheelbarrow uses a wheel and lever together.", "سادہ مشینیں طاقت کا رخ یا اثر بدل کر بھاری کام آسان بناتی ہیں۔ کنویں کی چرخی سے نیچے کھینچ کر بالٹی اوپر آتی ہے، ڈھلوان تختے سے بوری گاڑی پر چڑھتی ہے اور ہاتھ ریڑھی پہیے اور لیور کی مدد سے وزن آسان کرتی ہے۔", "ساديون مشينون ڳرو ڪم سولو ڪن ٿيون. کوهه جي چرخي هيٺ ڇڪڻ سان بالٽي مٿي آڻي ٿي، ڍلوان تختي تان ڳوڻي گاڏيءَ تي چڙهي ٿي ۽ هٿ ريڙهي ڦيٿي ۽ ليور سان وزن کڻي ٿي."),
            "visual": "Lever (crowbar/scissors) · Pulley (well wheel) · Ramp (loading plank) · Wheel & Axle (cart)",
            "caption": loc("Simple machines save effort and prevent back injuries when lifting.", "سادہ مشینیں محنت کم کرتی ہیں اور کمر کی چوٹ سے بچاتی ہیں۔", "ساديون مشينون محنت گهٽائين ٿيون ۽ چيلهه جي تڪليف کان بچائين ٿيون."),
            "worked": {
                "title": loc("Worked Example: Loading a Heavy Flour Sack", "مثال: آٹے کی بھاری بوری گاڑی پر چڑھانا", "مثال: اٽي جي ڳري ڳوڻي گاڏيءَ تي چاڙهڻ"),
                "steps": [
                    {"prompt": loc("Place a sturdy wooden plank as a ramp", "مضبوط لکڑی کا تختہ ڈھلوان کے طور پر رکھیں", "مضبوط ڪاٺ جو تختو ڍلوان طور رکو"), "calculationOrNote": loc("Pushing up a gentle slope needs less force than lifting straight up.", "سیدھا اٹھانے کے بجائے ڈھلوان پر دھکیلنا آسان ہے۔", "سڌو کڻڻ بدران ڍلوان تي ڌڪڻ سولو آهي."), "result": loc("Inclined plane (ramp)", "ڈھلوان (سادہ مشین)", "ڍلوان (سادي مشين)")},
                    {"prompt": loc("Use a hand-cart with wheels", "پہیے والی ریڑھی استعمال کریں", "ڦيٿي واري ريڙهي استعمال ڪريو"), "calculationOrNote": loc("Wheels reduce friction against the ground.", "پہیے رگڑ کو کم کر دیتے ہیں۔", "ڦيٿا زمين سان رڳڙ گهٽائين ٿا."), "result": loc("Wheel and axle", "پہیہ اور ایکسل", "ڦيٿو ۽ ايڪسل")},
                ],
            },
            "questions": [
                (loc("Which simple machine is used at a traditional well to lift a water bucket?", "کنویں سے پانی کی بالٹی کھینچنے کے لیے کون سی سادہ مشین استعمال ہوتی ہے؟", "کوهه مان پاڻيءَ جي بالٽي ڪڍڻ لاءِ ڪهڙي سادي مشين استعمال ٿئي ٿي؟"), loc("Pulley", "چرخی (Pulley)", "چرخي (Pulley)"), loc("Magnet", "مقناطیس", "مقناطيس"), loc("Thermometer", "تھرمامیٹر", "ٿرماميٽر"), loc("A rope runs over a grooved wheel.", "رسی ایک پہیے کے اوپر سے گزرتی ہے۔", "رسو هڪ ڦيٿي مٿان گذري ٿو."), loc("A pulley redirects your downward pull to lift the bucket upward.", "چرخی نیچے کھینچنے سے بالٹی اوپر اٹھاتی ہے۔", "چرخي هيٺ ڇڪڻ سان بالٽي مٿي کڻي ٿي.")),
                (loc("A pair of tailor's scissors is an example of which simple machine?", "درزی کی قینچی کس سادہ مشین کی مثال ہے؟", "درزيءَ جي ڪينچي ڪهڙي سادي مشين جو مثال آهي؟"), loc("Lever", "لیور (Lever)", "ليور (Lever)"), loc("Pulley", "چرخی", "چرخي"), loc("Ramp", "ڈھلوان", "ڍلوان"), loc("Two blades pivot on a central screw.", "دو بلیڈ درمیان کے پیچ پر گھومتے ہیں۔", "ٻه ڦر وچ واري پيچ تي ڦرن ٿا."), loc("Scissors are a double lever pivoting at the center pin.", "قینچی لیور کی مثال ہے۔", "ڪينچي ليور جو مثال آهي.")),
                (loc("Why does a ramp make loading heavy sacks easier?", "ڈھلوان تختے سے بھاری بوری چڑھانا کیوں آسان ہوتا ہے؟", "ڍلوان تختي سان ڳري ڳوڻي چاڙهڻ ڇو سولو هوندو آهي؟"), loc("It spreads the lifting effort over a longer distance", "یہ وزن اٹھانے کی طاقت کو لمبے فاصلے پر بانٹ دیتا ہے", "اهو وزن کڻڻ جي طاقت کي وڌيڪ مفاصلي تي ورهائي ٿو"), loc("It makes the sack weigh zero", "بوری کا وزن صفر کر دیتا ہے", "ڳوڻيءَ جو وزن صفر ڪري ٿو"), loc("It shrinks the sack", "بوری چھوٹی کر دیتا ہے", "ڳوڻي ننڍي ڪري ٿو"), loc("Longer gentle slope = less push needed.", "کم ڈھلان پر کم زور لگتا ہے۔", "هلڪي ڍلوان تي گهٽ زور لڳي ٿو."), loc("A ramp reduces the force needed at each moment.", "ڈھلوان ہر لمحے درکار زور کو کم کرتی ہے۔", "ڍلوان گهربل زور گهٽائي ٿي.")),
                (loc("What does a wheel reduce when moving a cart across a road?", "پہیہ گاڑی چلاتے وقت کس چیز کو کم کرتا ہے؟", "ڦيٿو گاڏي هلائڻ وقت ڪهڙي شيءِ گهٽائي ٿو؟"), loc("Friction against the ground", "زمین کے ساتھ رگڑ", "زمين سان رڳڙ"), loc("Sunlight", "دھوپ", "اس"), loc("Rain", "بارش", "مينهن"), loc("Dragging a box is much harder than rolling it.", "ڈبہ گھسیٹنے کے مقابلے میں پہیے پر چلانا آسان ہے۔", "دٻو گهلڻ کان ڦيٿي تي هلائڻ سولو آهي."), loc("Wheels dramatically lower sliding friction.", "پہیے رگڑ کو بہت کم کر دیتے ہیں۔", "ڦيٿا رڳڙ گهٽائين ٿا.")),
                (loc("Which household tool uses a wedge to split wood or cut vegetables?", "کون سا گھریلو اوزار لکڑی چیرنے یا سبزی کاٹنے کے لیے پچّر (Wedge) استعمال کرتا ہے؟", "ڪهڙو گهريلو اوزار ڪاٺ ڦاڙڻ يا ڀاڄي ڪٽڻ لاءِ تيز ڌار (Wedge) استعمال ڪري ٿو؟"), loc("Knife or axe blade", "چھری یا کلہاڑی کا پھل", "ڇري يا ڪهاڙيءَ جو ڦر"), loc("Rubber ball", "ربڑ کی گیند", "ربڙ جو بال"), loc("Cotton rope", "سوتی رسی", "سوتي رسو"), loc("Sharp sloped edges push material apart.", "تیز دھار چیز کو دو حصوں میں بانٹتی ہے۔", "تيز ڌار شيءِ کي ٻن حصن ۾ ڪٽي ٿي."), loc("Knives and axes are wedges.", "چھری اور کلہاڑی پچّر (Wedge) کی مثالیں ہیں۔", "ڇري ۽ ڪهاڙي تيز ڌار وارا اوزار آهن.")),
                (loc("How should you lift a heavy box to protect your back?", "کمر کو محفوظ رکھنے کے لیے بھاری ڈبہ کیسے اٹھائیں؟", "چيلهه بچائڻ لاءِ ڳرو دٻو ڪيئن کڻجي؟"), loc("Bend your knees and keep your back straight, or use a cart", "گھٹنے موڑ کر کمر سیدھی رکھیں یا ریڑھی استعمال کریں", "گوڏا موڙي چيلهه سڌي رکو يا ريڙهي استعمال ڪريو"), loc("Bend only your waist sharply", "صرف کمر جھکا کر جھٹکے سے اٹھائیں", "رڳو چيلهه جهڪائي جهٽڪي سان کڻو"), loc("Twist while lifting", "اٹھاتے وقت کمر مروڑیں", "کڻندي چيلهه مروڙيو"), loc("Strong leg muscles protect your spine.", "ٹانگوں کی طاقت کمر کو بچاتی ہے۔", "ٽنگن جي طاقت چيلهه بچائي ٿي."), loc("Bending knees or using a wheeled cart prevents back injury.", "گھٹنے موڑ کر اٹھانا یا ریڑھی استعمال کرنا محفوظ ہے۔", "گوڏا موڙي کڻڻ يا ريڙهي استعمال ڪرڻ محفوظ آهي.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Lever' vs 'Wheel / Pulley':", "'لیور' اور 'پہیہ / چرخی' الگ کریں:", "'ليور' ۽ 'ڦيٿو / چرخي' الڳ ڪريو:"),
                "b1": ("lever", loc("Lever", "لیور", "ليور")),
                "b2": ("wheel", loc("Wheel / Pulley", "پہیہ / چرخی", "ڦيٿو / چرخي")),
                "cards": [
                    ("c1", loc("Scissors", "قینچی", "ڪينچي"), "lever"),
                    ("c2", loc("Crowbar", "سبل / لوہے کا سریا", "لوهه جو سريو"), "lever"),
                    ("c3", loc("Well pulley", "کنویں کی چرخی", "کوهه جي چرخي"), "wheel"),
                    ("c4", loc("Bicycle wheel", "سائیکل کا پہیہ", "سائيڪل جو ڦيٿو"), "wheel"),
                ],
                "ok": loc("Scissors and crowbar are levers; well pulley and bicycle wheel use wheels.", "قینچی اور سبل لیور ہیں؛ چرخی اور سائیکل کا پہیہ پہیہ/چرخی ہیں۔", "ڪينچي ۽ سريو ليور آهن؛ چرخي ۽ سائيڪل جو ڦيٿو ڦيٿو/چرخي آهن."),
            },
            "sources": ["Single National Curriculum (SNC) Pakistan — General Science Grade 5"],
        },
        {
            "id": "sci.l2.electricity.07", "subject": "science", "level": "L2", "order": 7, "prerequisites": ["sci.l1.materials.03"],
            "skills": ["science.electricity_safety"],
            "title": loc("Electricity Safety Basics at Home & Outdoors", "گھر اور باہر بجلی سے حفاظت کے بنیادی اصول", "گهر ۽ ٻاهر بجليءَ کان حفاظت جا بنيادي اصول"),
            "objective": loc("Follow essential electrical safety rules: dry hands, intact insulation, avoiding fallen wires in rain.", "بجلی سے حفاظت کے لازمی اصول (خشک ہاتھ، محفوظ تاریں، بارش میں گری تاروں سے دوری) اپنانا۔", "بجليءَ کان حفاظت جا لازمي اصول (سڪل هٿ، محفوظ تارون، مينهن ۾ ڪريل تارن کان پري رهڻ) اختيار ڪرڻ."),
            "body": loc("Electricity travels easily through metal and water — and through the human body. Always dry your hands before touching switches, never poke metal into sockets, keep cords away from water, and stay far away from poles or fallen wires during monsoon rain.", "بجلی دھات، پانی اور انسانی جسم سے آسانی سے گزر سکتی ہے۔ سوئچ چھونے سے پہلے ہاتھ خشک کریں، ساکٹ میں دھات ہرگز نہ ڈالیں، خراب تار نہ چھوئیں اور بارش میں بجلی کے کھمبوں اور گری ہوئی تاروں سے دور رہیں۔", "بجلي ڌاتو، پاڻي ۽ انساني جسم مان آسانيءَ سان گذري ٿي. سوئچ ڇهڻ کان اڳ هٿ سڪايو، ساڪٽ ۾ ڌاتو نه وجھو ۽ مينهن ۾ بجليءَ جي ٿنڀن ۽ ڪريل تارن کان پري رهو."),
            "visual": "✅ Dry Hands · Intact Cords · Switch Off First   |   ❌ Wet Hands · Bare Wires · Rain Poles",
            "caption": loc("During rain or flooding, treat every fallen wire as live and call your electric utility or 1122.", "بارش یا سیلاب میں ہر گری ہوئی تار کو کرنٹ والی سمجھیں اور متعلقہ ادارے یا 1122 کو اطلاع دیں۔", "مينهن يا ٻوڏ ۾ هر ڪريل تار کي خطرناڪ سمجهو ۽ 1122 يا بجلي کاتي کي اطلاع ڏيو."),
            "worked": {
                "title": loc("Worked Example: A Frayed Fan Wire", "مثال: پنکھے کی کٹی ہوئی تار", "مثال: پکي جي ڦاٽل تار"),
                "steps": [
                    {"prompt": loc("Switch off power at the wall first", "پہلے دیوار سے سوئچ بند کریں", "پهرين ڀت تان سوئچ بند ڪريو"), "calculationOrNote": loc("Never touch bare copper while plugged in.", "پلگ لگے ہونے پر ننگی تار ہرگز نہ چھوئیں۔", "پلگ لڳل هجي ته ننگي تار نه ڇهو."), "result": loc("Power isolated", "بجلی منقطع", "بجلي بند")},
                    {"prompt": loc("Have a trained electrician replace the cord", "ماہر الیکٹریشن سے تار بدلوائیں", "ماهر اليڪٽريشن کان تار بدلايو"), "calculationOrNote": loc("Improper tape can come loose.", "کچی مرمت دوبارہ خطرہ بن سکتی ہے۔", "ڪچي مرمت وري خطرو بڻجي سگهي ٿي."), "result": loc("Safe repair", "محفوظ مرمت", "محفوظ مرمت")},
                ],
            },
            "questions": [
                (loc("Why must your hands be completely dry before touching an electric switch?", "بجلی کا سوئچ چھونے سے پہلے ہاتھ خشک ہونا کیوں ضروری ہے؟", "بجليءَ جو سوئچ ڇهڻ کان اڳ هٿ سڪل هئڻ ڇو ضروري آهي؟"), loc("Water conducts electricity and increases shock risk", "پانی سے بجلی گزرتی ہے جس سے کرنٹ لگنے کا خطرہ بڑھتا ہے", "پاڻي مان بجلي گذري ٿي جنهن سان ڪرنٽ جو خطرو وڌي ٿو"), loc("Switches rust in 1 second", "سوئچ ایک سیکنڈ میں زنگ لگ جاتا ہے", "سوئچ هڪ سيڪنڊ ۾ زنگجي ٿو"), loc("Lights turn dimmer", "روشنی مدھم ہو جاتی ہے", "روشني گهٽ ٿئي ٿي"), loc("Water is a conductor.", "پانی بجلی کا موصل ہے۔", "پاڻي بجليءَ جو موصل آهي."), loc("Wet skin lowers resistance and makes electric shock much more dangerous.", "گیلے ہاتھوں سے کرنٹ لگنے کا خطرہ بہت زیادہ ہوتا ہے۔", "آلي هٿن سان ڪرنٽ جو خطرو تمام وڌيڪ هوندو آهي.")),
                (loc("What should you do if you see a fallen electric wire on a wet street?", "گیلی گلی میں بجلی کی گری ہوئی تار دیکھیں تو کیا کریں؟", "آلي گهٽيءَ ۾ بجليءَ جي ڪريل تار ڏسو ته ڇا ڪريو؟"), loc("Stay far away, warn others, and report it to the utility or 1122", "دور رہیں، دوسروں کو روکیں اور بجلی کمپنی یا 1122 کو اطلاع دیں", "پري رهو، ٻين کي روڪيو ۽ بجلي کاتي يا 1122 کي اطلاع ڏيو"), loc("Pick it up with a wet stick", "گیلی لکڑی سے اٹھا لیں", "آلي ڪاٺيءَ سان کڻو"), loc("Step over it quickly", "تیزی سے اوپر سے گزر جائیں", "تيزيءَ سان مٿان لنگهي وڃو"), loc("Puddles near fallen wires can carry electricity.", "گری تار کے آس پاس پانی میں کرنٹ ہو سکتا ہے۔", "ڪريل تار ويجهو پاڻيءَ ۾ ڪرنٽ هوندو آهي."), loc("Keep everyone far away and alert authorities immediately.", "سب کو دور رکھیں اور فوراً اطلاع دیں۔", "سڀني کي پري رکو ۽ فوري اطلاع ڏيو.")),
                (loc("Which material is used to cover electric wires because it blocks electricity?", "بجلی کی تاروں پر کون سا مادہ چڑھایا جاتا ہے جو کرنٹ روکتا ہے؟", "بجليءَ جي تارن تي ڪهڙو مادو چاڙهيو ويندو آهي جيڪو ڪرنٽ روڪي ٿو؟"), loc("Rubber or plastic insulation", "ربڑ یا پلاسٹک کی تہہ", "ربڙ يا پلاسٽڪ جو غلاف"), loc("Wet cloth", "گیلا کپڑا", "آلو ڪپڙو"), loc("Bare iron", "ننگا لوہا", "ننگو لوهه"), loc("Insulators stop current from reaching your hand.", "انسولیٹر کرنٹ کو روکتے ہیں۔", "انسوليٽر ڪرنٽ روڪين ٿا."), loc("Plastic and rubber are electrical insulators.", "پلاسٹک اور ربڑ بجلی روکتے ہیں۔", "پلاسٽڪ ۽ ربڙ بجلي روڪين ٿا.")),
                (loc("Where should children NEVER poke keys, pins, or metal wires?", "بچوں کو چابیاں، پن یا دھاتی تاریں کہاں ہرگز نہیں ڈالنی چاہئیں؟", "ٻارن کي چاٻيون، پن يا تارون ڪٿي هرگز نه وجھڻ گهرجن؟"), loc("Wall power sockets", "دیوار کے بجلی ساکٹ میں", "ڀت جي بجلي ساڪٽ ۾"), loc("Pencil boxes", "پنسل باکس میں", "پينسل باڪس ۾"), loc("School bags", "اسکول بیگ میں", "اسڪول بيگ ۾"), loc("Metal conducts electricity straight into the hand.", "دھات کرنٹ سیدھا ہاتھ تک پہنچاتی ہے۔", "ڌاتو ڪرنٽ سڌو هٿ تائين پهچائي ٿو."), loc("Never insert any object except a proper plug into a wall socket.", "ساکٹ میں پلگ کے سوا کچھ نہ ڈالیں۔", "ساڪٽ ۾ پلگ کان سواءِ ڪجهه نه وجھو.")),
                (loc("During monsoon rain, why should you avoid leaning on metal electric poles?", "مون سون بارش میں بجلی کے کھمبوں کے ساتھ کیوں نہیں لگنا چاہیے؟", "مون سون مينهن ۾ بجليءَ جي ٿنڀن سان ڇو نه لڳڻ گهرجي؟"), loc("Leaking current on wet metal poles can cause fatal shock", "گیلے کھمبوں میں کرنٹ اترنے سے جان لیوا جھٹکا لگ سکتا ہے", "آلي ٿنڀن ۾ ڪرنٽ لهڻ سان جاني خطرو ٿي سگهي ٿو"), loc("Poles are too cold", "کھمبے ٹھنڈے ہوتے ہیں", "ٿنڀا ٿڌا هوندا آهن"), loc("Poles block the wind", "کھمبے ہوا روکتے ہیں", "ٿنڀا هوا روڪين ٿا"), loc("Rain + damaged wiring = energized pole.", "بارش میں کھمبے میں کرنٹ اتر سکتا ہے۔", "مينهن ۾ ٿنڀي ۾ ڪرنٽ لهي سگهي ٿو."), loc("Always keep a safe distance from poles and transformers in rain.", "بارش میں کھمبوں اور ٹرانسفارمرز سے دور رہیں۔", "مينهن ۾ ٿنڀن ۽ ٽرانسفارمرن کان پري رهو.")),
                (loc("Before unplugging an iron or fan, what is the safest first step?", "استری یا پنکھے کا پلگ نکالنے سے پہلے محفوظ ترین پہلا قدم کیا ہے؟", "استري يا پکي جو پلگ ڪڍڻ کان اڳ محفوظ پهريون قدم ڇا آهي؟"), loc("Turn the wall switch OFF, then pull the plug — not the cord", "پہلے دیوار کا سوئچ بند کریں، پھر پلگ پکڑ کر نکالیں", "پهرين سوئچ بند ڪريو، پوءِ پلگ پڪڙي ڪڍو"), loc("Yank the thin wire from across the room", "دور سے تار کھینچ لیں", "پري کان تار ڇڪي ڪڍو"), loc("Splash water on the socket", "ساکٹ پر پانی چھڑکیں", "ساڪٽ تي پاڻي هاريو"), loc("Pulling cords damages insulation.", "تار کھینچنے سے تار کٹ سکتی ہے۔", "تار ڇڪڻ سان غلاف ڦاٽي سگهي ٿو."), loc("Switch off first and grip the plastic plug body.", "سوئچ بند کر کے پلگ سے پکڑ کر نکالیں۔", "سوئچ بند ڪري پلگ پڪڙي ڪڍو.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Safe Electrical Habit' vs 'Dangerous Habit':", "'محفوظ عادت' اور 'خطرناک عادت' الگ کریں:", "'محفوظ عادت' ۽ 'خطرناڪ عادت' الڳ ڪريو:"),
                "b1": ("safe", loc("Safe Habit", "محفوظ عادت", "محفوظ عادت")),
                "b2": ("danger", loc("Dangerous", "خطرناک", "خطرناڪ")),
                "cards": [
                    ("c1", loc("Dry hands before touching switch", "سوئچ سے پہلے ہاتھ خشک کرنا", "سوئچ کان اڳ هٿ سڪائڻ"), "safe"),
                    ("c2", loc("Call electrician for damaged cord", "خراب تار کے لیے الیکٹریشن بلانا", "خراب تار لاءِ اليڪٽريشن سڏڻ"), "safe"),
                    ("c3", loc("Touching a fallen wire in rain", "بارش میں گری تار چھونا", "مينهن ۾ ڪريل تار ڇهڻ"), "danger"),
                    ("c4", loc("Poking a nail into a socket", "ساکٹ میں کیل ڈالنا", "ساڪٽ ۾ ڪوڪو وجھڻ"), "danger"),
                ],
                "ok": loc("Dry hands and qualified repair keep everyone safe; fallen wires and metal in sockets are deadly.", "خشک ہاتھ اور ماہر مرمت محفوظ ہیں؛ گری تار اور ساکٹ میں دھات جان لیوا۔", "سڪل هٿ محفوظ آهن؛ ڪريل تار ۽ ساڪٽ ۾ لوهه جان ليوا."),
            },
            "sources": ["NEPRA / DISCO Public Electrical Safety Guidelines (Pakistan)", "NDMA Monsoon Safety Advisory"],
        },
    ])

    # ================= AGRICULTURE (L1-L2, 7 lessons) =================
    add_subject_lessons([
        {
            "id": "agri.l1.seasons.01", "subject": "agriculture", "level": "L1", "order": 1, "prerequisites": [],
            "skills": ["agri.kharif_rabi"],
            "title": loc("Kharif & Rabi Crop Seasons in Pakistan", "پاکستان کے زرعی موسم: خریف اور ربیع", "پاڪستان جون زرعي موسمون: خريف ۽ ربيع"),
            "objective": loc("Distinguish Kharif (summer/monsoon) and Rabi (winter) cropping seasons using official MNFSR crop data.", "ایم این ایف ایس آر کے مستند اعداد کی مدد سے خریف (گرمی/مون سون) اور ربیع (سردی) کی فصلوں میں فرق کرنا۔", "ايم اين ايف ايس آر جي مستند انگن جي مدد سان خريف ۽ ربيع جي فصلن ۾ فرق ڪرڻ."),
            "body": loc("Pakistan has two main cropping seasons. Kharif crops (such as rice, cotton, sugarcane, and maize) are sown in April–June and harvested in October–December. Rabi crops (such as wheat and gram) are sown in October–December and harvested in April–May.", "پاکستان میں دو بڑے زرعی موسم ہیں۔ خریف کی فصلیں (چاول، کپاس، گنا، مکئی) اپریل تا جون میں بوئی اور اکتوبر تا دسمبر میں کاٹی جاتی ہیں۔ ربیع کی فصلیں (گندم، چنا) اکتوبر تا دسمبر میں بوئی اور اپریل تا مئی میں کاٹی جاتی ہیں۔", "پاڪستان ۾ ٻه وڏيون زرعي موسمون آهن. خريف جا فصل (چانور، ڪپهه، ڪمند، مڪئي) اپريل–جون ۾ پوکيا ۽ آڪٽوبر–ڊسمبر ۾ لڻيا وڃن ٿا. ربيع جا فصل (ڪڻڪ، چڻا) آڪٽوبر–ڊسمبر ۾ پوکيا ۽ اپريل–مئي ۾ لڻيا وڃن ٿا."),
            "visual": "☀️ Kharif (Apr–Dec): Rice · Cotton · Sugarcane · Maize  |  ❄️ Rabi (Oct–May): Wheat · Gram",
            "caption": loc("Knowing Kharif vs Rabi helps families plan seed, water, and harvest labour.", "خریف اور ربیع کی پہچان بیج، پانی اور کٹائی کی منصوبہ بندی میں مدد دیتی ہے۔", "خريف ۽ ربيع جي سڃاڻپ ٻج، پاڻي ۽ لاباري جي منصوبابنديءَ ۾ مدد ڪري ٿي."),
            "district_fact": ("crops", loc("Look at official 2024–25 crop acreage recorded for your district:", "اپنے ضلع کے ۲۰۲۴-۲۵ کے مستند فصل رقبے دیکھیں:", "پنهنجي ضلعي جا ۲۰۲۴-۲۵ جا مستند فصل انگ ڏسو:")),
            "uses": ["crops"],
            "worked": {
                "title": loc("Worked Example: Planning a Two-Season Field", "مثال: ایک کھیت میں دو موسمی فصلیں", "مثال: هڪ زمين تي ٻه موسمي فصل"),
                "steps": [
                    {"prompt": loc("Summer / Kharif slot (May–Oct)", "گرمی / خریف کا دورانیہ (مئی تا اکتوبر)", "اونهاري / خريف جو دور (مئي–آڪٽوبر)"), "calculationOrNote": loc("Plant a Kharif crop like rice or cotton depending on water availability.", "پانی کی دستیابی کے مطابق چاول یا کپاس بوئیں۔", "پاڻيءَ موجب چانور يا ڪپهه پوکيو."), "result": loc("Kharif harvest in Oct–Nov", "اکتوبر نومبر میں کٹائی", "آڪٽوبر نومبر ۾ لابارو")},
                    {"prompt": loc("Winter / Rabi slot (Nov–Apr)", "سردی / ربیع کا دورانیہ (نومبر تا اپریل)", "سياري / ربيع جو دور (نومبر–اپريل)"), "calculationOrNote": loc("Prepare the field and sow wheat or gram.", "کھیت تیار کر کے گندم یا چنا بوئیں۔", "زمين تيار ڪري ڪڻڪ يا چڻا پوکيو."), "result": loc("Rabi harvest in Apr–May", "اپریل مئی میں کٹائی", "اپريل مئي ۾ لابارو")},
                ],
            },
            "questions": [
                (loc("Wheat is Pakistan's main crop of which season?", "گندم پاکستان کے کس زرعی موسم کی سب سے بڑی فصل ہے؟", "ڪڻڪ پاڪستان جي ڪهڙي زرعي موسم جو مکيه فصل آهي؟"), loc("Rabi (winter)", "ربیع (سردی)", "ربيع (سيارو)"), loc("Kharif (monsoon)", "خریف (گرمی)", "خريف (اونهارو)"), loc("Only one week in July", "صرف جولائی کا ایک ہفتہ", "رڳو جولاءِ جو هڪ هفتو"), loc("Wheat is sown in Nov and harvested in Apr.", "گندم نومبر میں بوئی اور اپریل میں کاٹی جاتی ہے۔", "ڪڻڪ نومبر ۾ پوکي ۽ اپريل ۾ لڻي وڃي ٿي."), loc("Wheat is the flagship Rabi (winter) crop across Pakistan.", "گندم ربیع کی اہم ترین فصل ہے۔", "ڪڻڪ ربيع جو مکيه فصل آهي.")),
                (loc("Which pair of crops belongs to the Kharif (summer) season?", "کون سا جوڑا خریف (گرمی) کے موسم کی فصلوں کا ہے؟", "ڪهڙو جوڙو خريف (اونهاري) جي فصلن جو آهي؟"), loc("Rice and Cotton", "چاول اور کپاس", "چانور ۽ ڪپهه"), loc("Wheat and Gram", "گندم اور چنا", "ڪڻڪ ۽ چڻا"), loc("Only winter peas", "صرف سردی کے مٹر", "رڳو سياري جا مٽر"), loc("Think of crops growing during monsoon.", "مون سون میں اگنے والی فصلیں یاد کریں۔", "مون سون ۾ وڌندڙ فصل ياد ڪريو."), loc("Rice and cotton are major Kharif crops.", "چاول اور کپاس خریف کی بڑی فصلیں ہیں۔", "چانور ۽ ڪپهه خريف جا وڏا فصل آهن.")),
                (loc("When are Rabi crops generally harvested in the plains of Pakistan?", "پاکستان کے میدانی علاقوں میں ربیع کی فصلیں عموماً کب کاٹی جاتی ہیں؟", "پاڪستان جي ميداني علائقن ۾ ربيع جا فصل عام طور ڪڏهن لڻيا وڃن ٿا؟"), loc("April to May", "اپریل تا مئی", "اپريل کان مئي"), loc("August to September", "اگست تا ستمبر", "آگسٽ کان سيپٽمبر"), loc("December to January", "دسمبر تا جنوری", "ڊسمبر کان جنوري"), loc("Right after spring warms up.", "بہار کے آخر میں۔", "بهار جي آخر ۾."), loc("Rabi wheat and gram are harvested in April–May.", "ربیع کی کٹائی اپریل مئی میں ہوتی ہے۔", "ربيع جو لابارو اپريل مئي ۾ ٿئي ٿو.")),
                (loc("Where should farmers check local sowing dates and seed advice for their tehsil?", "کسان اپنی تحصیل میں بوائی کی درست تاریخ اور بیج کے مشورے کے لیے کہاں رجوع کریں؟", "هاري پنهنجي تعلقي ۾ پوکائيءَ جي تاريخ ۽ ٻج جي مشوري لاءِ ڪنهن سان رابطو ڪن؟"), loc("Local Agriculture Extension Officer / PARC advisory", "مقامی محکمہ زراعت (ایگریکلچر ایکسٹینشن) یا پی اے آر سی", "مقامي زراعت کاتو (ايگريڪلچر ايڪسٽينشن) يا پي اي آر سي"), loc("Unverified rumours", "غیر مصدقہ افواہیں", "غير تصديق ٿيل افواهه"), loc("Random guesses", "اندازہ لگانا", "اندازو لڳائڻ"), loc("Trained extension officers know local soil and climate.", "زرعی افسران مقامی زمین اور موسم سے واقف ہوتے ہیں۔", "زرعي عملدار مقامي زمين ۽ موسم کان واقف هوندا آهن."), loc("Consult your local Agriculture Extension Office for tehsil-specific sowing windows.", "اپنی تحصیل کے محکمہ زراعت سے مشورہ کریں۔", "پنهنجي تعلقي جي زراعت کاتي سان مشورو ڪريو.")),
                (loc("Gram (chana) is mostly grown in which cropping season?", "چنا عموماً کس زرعی موسم میں کاشت کیا جاتا ہے؟", "چڻا عام طور ڪهڙي موسم ۾ پوکيا وڃن ٿا؟"), loc("Rabi", "ربیع", "ربيع"), loc("Kharif only", "صرف خریف", "رڳو خريف"), loc("Mid-monsoon flood", "سیلاب کے دوران", "ٻوڏ دوران"), loc("It is sown in autumn/winter like wheat.", "یہ گندم کی طرح سردیوں میں بویا جاتا ہے۔", "اهو ڪڻڪ جيان سياري ۾ پوکيو وڃي ٿو."), loc("Gram is a Rabi crop.", "چنا ربیع کی فصل ہے۔", "چڻا ربيع جو فصل آهي.")),
                (loc("Why is rotating crops between seasons helpful for soil?", "موسموں کے درمیان فصلیں بدل کر لگانا زمین کے لیے کیوں فائدہ مند ہے؟", "موسمن ۾ فصل مٽائي پوکڻ زمين لاءِ ڇو فائديمند آهي؟"), loc("It helps maintain soil nutrients and reduces pest buildup", "اس سے مٹی کی زرخیزی برقرار رہتی ہے اور کیڑے کم ہوتے ہیں", "ان سان زمين جي زرخيزي برقرار رهي ٿي ۽ جيت گهٽجن ٿا"), loc("It removes all water from soil", "مٹی سے سارا پانی ختم ہو جاتا ہے", "مٽيءَ مان سڄو پاڻي ختم ٿئي ٿو"), loc("It turns soil into stone", "مٹی پتھر بن جاتی ہے", "مٽي پٿر بڻجي ٿي"), loc("Different crops use different nutrients.", "مختلف فصلیں مختلف غذائی اجزاء استعمال کرتی ہیں۔", "مختلف فصل مختلف غذائي جزا استعمال ڪن ٿا."), loc("Crop rotation protects soil fertility and breaks pest cycles.", "فصلوں کی ادل بدل مٹی کو صحت مند رکھتی ہے۔", "فصل مٽائي پوکڻ زمين کي صحت مند رکي ٿو.")),
            ],
            "sort": {
                "prompt": loc("Sort each crop into Kharif (summer) vs Rabi (winter):", "فصلوں کو خریف (گرمی) اور ربیع (سردی) میں الگ کریں:", "فصلن کي خريف (اونهارو) ۽ ربيع (سيارو) ۾ ورهايو:"),
                "b1": ("kharif", loc("Kharif (Summer)", "خریف (گرمی)", "خريف (اونهارو)")),
                "b2": ("rabi", loc("Rabi (Winter)", "ربیع (سردی)", "ربيع (سيارو)")),
                "cards": [
                    ("c1", loc("Rice", "چاول", "چانور"), "kharif"),
                    ("c2", loc("Cotton", "کپاس", "ڪپهه"), "kharif"),
                    ("c3", loc("Wheat", "گندم", "ڪڻڪ"), "rabi"),
                    ("c4", loc("Gram", "چنا", "چڻا"), "rabi"),
                ],
                "ok": loc("Rice and cotton are Kharif; wheat and gram are Rabi.", "چاول اور کپاس خریف جبکہ گندم اور چنا ربیع ہیں۔", "چانور ۽ ڪپهه خريف ۽ ڪڻڪ ۽ چڻا ربيع آهن."),
            },
            "sources": ["mnfsr-cap-2024-25", "PARC Pakistan Cropping Calendar"],
        },
        {
            "id": "agri.l1.plantparts.02", "subject": "agriculture", "level": "L1", "order": 2, "prerequisites": ["agri.l1.seasons.01"],
            "skills": ["agri.plant_parts"],
            "title": loc("Parts of a Plant & Their Roles on the Farm", "پودے کے حصے اور کھیت میں ان کا کردار", "ٻوٽي جا حصا ۽ ٻنيءَ ۾ انهن جو ڪردار"),
            "objective": loc("Match roots, stems, leaves, flowers, and seeds to their jobs in crop growth.", "جڑ، تنے، پتے، پھول اور بیج کے کام کو فصل کی نشوونما سے جوڑنا۔", "پاڙن، ٿڙ، پنن، گلن ۽ ٻجن جي ڪم کي فصل جي واڌ سان ڳنڍڻ."),
            "body": loc("Every part of a crop plant has a job: roots anchor the plant and absorb water; stems carry water up and hold leaves toward sunlight; leaves make food; flowers form fruits and seeds that produce the next harvest.", "فصل کے ہر حصے کا الگ کام ہے: جڑیں پودے کو مضبوط رکھتی اور پانی جذب کرتی ہیں؛ تنا پانی اوپر پہنچاتا ہے؛ پتے خوراک بناتے ہیں؛ پھول سے پھل اور بیج بنتے ہیں جو اگلی فصل دیتے ہیں۔", "ٻوٽي جي هر حصي جو الڳ ڪم آهي: پاڙون پاڻي جذب ڪن ٿيون؛ ٿڙ پاڻي مٿي پهچائي ٿو؛ پن خوراڪ ٺاهين ٿا؛ گلن مان ميوو ۽ ٻج ٺهن ٿا."),
            "visual": "🌱 Roots (water/anchor) → 🌿 Stem (transport) → 🍃 Leaves (food) → 🌼 Flower → 🌾 Seed",
            "caption": loc("Healthy roots and clean leaves are essential for strong grain filling.", "مضبوط جڑیں اور صحت مند پتے بہتر پیداوار کی بنیاد ہیں۔", "مضبوط پاڙون ۽ صحت مند پن سٺي پيداوار جو بنياد آهن."),
            "worked": {
                "title": loc("Worked Example: Checking a Young Cotton Plant", "مثال: کپاس کے نئے پودے کا معائنہ", "مثال: ڪپهه جي نئين ٻوٽي جو معائنو"),
                "steps": [
                    {"prompt": loc("Inspect the leaves", "پتوں کا معائنہ کریں", "پنن جو معائنو ڪريو"), "calculationOrNote": loc("Green, clean leaves make energy for boll growth.", "سبز اور صاف پتے پودے کو توانائی دیتے ہیں۔", "ساوا ۽ صاف پن ٻوٽي کي توانائي ڏين ٿا."), "result": loc("Healthy food factory", "صحت مند خوراک سازی", "صحت مند خوراڪ سازي")},
                    {"prompt": loc("Check the soil around roots", "جڑوں کے گرد مٹی دیکھیں", "پاڙن وٽ مٽي ڏسو"), "calculationOrNote": loc("Loose, moist (not waterlogged) soil lets roots breathe.", "نرم اور متوازن نم مٹی میں جڑیں سانس لیتی ہیں۔", "نرم ۽ مناسب آلي مٽيءَ ۾ پاڙون ساهه کڻن ٿيون."), "result": loc("Strong root system", "مضبوط جڑیں", "مضبوط پاڙون")},
                ],
            },
            "questions": [
                (loc("Which plant part carries water from the roots up to the leaves?", "پودے کا کون سا حصہ جڑوں سے پانی پتوں تک پہنچاتا ہے؟", "ٻوٽي جو ڪهڙو حصو پاڙن مان پاڻي پنن تائين پهچائي ٿو؟"), loc("Stem", "تنا", "ٿڙ"), loc("Seed coat", "بیج کا چھلکا", "ٻج جو کل"), loc("Flower petal", "پھول کی پتی", "گل جي پتي"), loc("It acts like pipes connecting roots and leaves.", "یہ جڑوں اور پتوں کے درمیان نالی کا کام کرتا ہے۔", "اهو پاڙن ۽ پنن کي ڳنڍي ٿو."), loc("The stem transports water upward and supports the plant.", "تنا پانی اوپر پہنچاتا اور پودے کو سہارا دیتا ہے۔", "ٿڙ پاڻي مٿي پهچائي ٿو.")),
                (loc("Which part of a plant anchors it firmly in the soil?", "پودے کا کون سا حصہ اسے مٹی میں مضبوطی سے تھامے رکھتا ہے؟", "ٻوٽي جو ڪهڙو حصو ان کي مٽيءَ ۾ مضبوط رکي ٿو؟"), loc("Roots", "جڑیں", "پاڙون"), loc("Leaves", "پتے", "پن"), loc("Flowers", "پھول", "گل"), loc("They spread underground.", "یہ زمین کے نیچے پھیلتی ہیں۔", "اهي زمين هيٺ پکڙجن ٿيون."), loc("Roots anchor the plant and absorb water and nutrients.", "جڑیں پودے کو تھامے رکھتی ہیں۔", "پاڙون ٻوٽي کي مضبوط رکن ٿيون.")),
                (loc("Where does a plant make most of its food?", "پودا اپنی زیادہ تر خوراک کہاں بناتا ہے؟", "ٻوٽو پنهنجي گهڻي خوراڪ ڪٿي ٺاهي ٿو؟"), loc("In its green leaves", "سبز پتوں میں", "سائي پنن ۾"), loc("In dry roots", "خشک جڑوں میں", "سڪل پاڙن ۾"), loc("In fallen bark", "گری ہوئی چھال میں", "ڪريل کل ۾"), loc("Leaves catch sunlight.", "پتے دھوپ جذب کرتے ہیں۔", "پن اس جذب ڪن ٿا."), loc("Green leaves use sunlight, air, and water to make food.", "سبز پتے دھوپ کی مدد سے خوراک بناتے ہیں۔", "ساوا پن اس سان خوراڪ ٺاهين ٿا.")),
                (loc("What develops from a pollinated flower?", "پھول کے بعد عموماً کیا بنتا ہے؟", "گل کان پوءِ عام طور ڇا ٺهي ٿو؟"), loc("Fruit and seeds", "پھل اور بیج", "ميوو ۽ ٻج"), loc("Soil stones", "مٹی کے پتھر", "مٽيءَ جا پٿر"), loc("Roots", "جڑیں", "پاڙون"), loc("Seeds grow inside fruits or pods.", "بیج پھل یا پھلی کے اندر بنتے ہیں۔", "ٻج ميوي يا ڦريءَ اندر ٺهن ٿا."), loc("Flowers produce fruits containing seeds for the next crop.", "پھولوں سے پھل اور بیج بنتے ہیں۔", "گلن مان ميوو ۽ ٻج ٺهن ٿا.")),
                (loc("Why is standing floodwater for many days harmful to most crop roots?", "کئی دن تک کھڑا پانی زیادہ تر فصلوں کی جڑوں کو کیوں نقصان دیتا ہے؟", "ڪيترائي ڏينهن بيٺل پاڻي گهڻن فصلن جي پاڙن لاءِ ڇو نقصانڪار آهي؟"), loc("Roots also need tiny air spaces in soil to breathe", "جڑوں کو سانس لینے کے لیے مٹی میں ہوا کی ضرورت ہوتی ہے", "پاڙن کي ساهه کڻڻ لاءِ مٽيءَ ۾ هوا گهرجي"), loc("Water turns roots into glass", "پانی جڑوں کو شیشہ بنا دیتا ہے", "پاڻي پاڙن کي شيشو بڻائي ٿو"), loc("Roots dislike all moisture", "جڑوں کو نمی پسند نہیں", "پاڙن کي آلاڻ پسند ناهي"), loc("Waterlogging blocks oxygen around roots.", "سیم یا کھڑے پانی سے جڑوں کو ہوا نہیں ملتی۔", "بيٺل پاڻيءَ سان پاڙن کي هوا نٿي ملي."), loc("Waterlogged soil suffocates roots (except specially adapted crops like paddy rice).", "کھڑا پانی جڑوں کی ہوا بند کر دیتا ہے۔", "بيٺل پاڻي پاڙن جي هوا بند ڪري ٿو.")),
                (loc("Which part of wheat do we harvest and mill into flour?", "گندم کا کون سا حصہ ہم کاٹ کر آٹا بناتے ہیں؟", "ڪڻڪ جو ڪهڙو حصو اسان اٽي لاءِ استعمال ڪريون ٿا؟"), loc("The seeds (grain)", "بیج (دانہ / اناج)", "ٻج (داڻو / اناج)"), loc("The roots", "جڑیں", "پاڙون"), loc("Only green leaves", "صرف سبز پتے", "رڳو ساوا پن"), loc("Grain is the seed at the top of the wheat stalk.", "دانہ گندم کا بیج ہوتا ہے۔", "داڻو ڪڻڪ جو ٻج هوندو آهي."), loc("Wheat grain is the seed of the wheat plant.", "گندم کا دانہ ہی اس کا بیج ہے۔", "ڪڻڪ جو داڻو ان جو ٻج آهي.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Below ground' vs 'Above ground':", "'زمین کے نیچے' اور 'زمین کے اوپر' الگ کریں:", "'زمين هيٺ' ۽ 'زمين مٿان' الڳ ڪريو:"),
                "b1": ("below", loc("Below ground", "زمین کے نیچے", "زمين هيٺ")),
                "b2": ("above", loc("Above ground", "زمین کے اوپر", "زمين مٿان")),
                "cards": [
                    ("c1", loc("Main roots", "بنیادی جڑیں", "مکيه پاڙون"), "below"),
                    ("c2", loc("Root hairs", "باریک جڑیں", "ننڍيون پاڙون"), "below"),
                    ("c3", loc("Leaves", "پتے", "پن"), "above"),
                    ("c4", loc("Flowers", "پھول", "گل"), "above"),
                ],
                "ok": loc("Roots grow below ground; leaves and flowers grow above ground in sunlight.", "جڑیں زمین کے نیچے اور پتے و پھول اوپر اگتے ہیں۔", "پاڙون زمين هيٺ ۽ پن ۽ گل مٿي اڀرن ٿا."),
            },
            "sources": ["PARC Basic Crop Botany Guide", "SNC General Science Grade 4"],
        },
        {
            "id": "agri.l1.soil.03", "subject": "agriculture", "level": "L1", "order": 3, "prerequisites": ["agri.l1.plantparts.02"],
            "skills": ["agri.soil_basics"],
            "title": loc("Soil Basics: Clay, Loam, Sand & Organic Matter", "مٹی کی بنیادی اقسام: چکنی، میرا، ریتلی اور کھاد", "مٽيءَ جا بنيادي قسم: چيڪي، لٽ، وارياسي ۽ نامياتي ڀاڻ"),
            "objective": loc("Compare sandy, clay, and loamy soils and understand how compost improves soil health.", "ریتلی، چکنی اور میرا مٹی کا موازنہ کرنا اور دیسی کھاد (کمپوسٹ) کے فوائد سمجھنا۔", "وارياسي، چيڪي ۽ لٽ مٽيءَ جو مقابلو ڪرڻ ۽ ديسي ڀاڻ جا فائدا سمجهڻ."),
            "body": loc("Soil is more than dirt — it is a living mix of mineral particles, water, air, and organic matter. Sandy soil drains water very fast; heavy clay holds water tightly and cracks when dry; loamy soil (میرا مٹی) balances drainage and moisture for most crops. Adding well-rotted farmyard manure or compost improves both sandy and clay soils.", "مٹی صرف دھول نہیں بلکہ ذرات، پانی، ہوا اور نامیاتی مادے کا مجموعہ ہے۔ ریتلی مٹی سے پانی تیزی سے نکل جاتا ہے، چکنی مٹی پانی روکتی ہے اور میرا مٹی زیادہ تر فصلوں کے لیے متوازن ہوتی ہے۔ گلی سڑی دیسی کھاد (کمپوسٹ) ہر مٹی کو بہتر بناتی ہے۔", "مٽي رڳو ڌوڙ ناهي پر ذرن، پاڻي، هوا ۽ نامياتي مادي جو ميلاپ آهي. وارياسي مٽيءَ مان پاڻي جلدي نڪري وڃي ٿو، چيڪي مٽي پاڻي روڪي ٿي ۽ لٽ مٽي گهڻن فصلن لاءِ بهترين آهي. ديسي ڀاڻ مٽيءَ کي زرخيز بڻائي ٿو."),
            "visual": "Sand (fast drain) · Loam / میرا (balanced) · Clay (holds water) + Compost = Rich Soil",
            "caption": loc("For soil salinity or fertilizer advice, always get a soil test through your local agriculture lab — never guess chemical amounts.", "مٹی کی جانچ اور کھاد کی مقدار کے لیے مقامی زرعی لیبارٹری یا افسر سے مشورہ لیں — اندازے سے کیمیکل نہ ڈالیں۔", "مٽيءَ جي ٽيسٽ ۽ ڀاڻ لاءِ مقامي زرعي ليبارٽري يا عملدار کان مشورو وٺو — اندازي سان ڪيميڪل نه وجھو."),
            "worked": {
                "title": loc("Worked Example: Simple Hand Feel Check for Soil", "مثال: ہاتھ سے مٹی کی پہچان", "مثال: هٿ سان مٽيءَ جي سڃاڻپ"),
                "steps": [
                    {"prompt": loc("Moisten a handful of soil and squeeze gently", "مٹھی بھر مٹی گیلی کر کے دبائیں", "مٺ ڀر مٽي آلي ڪري دٻايو"), "calculationOrNote": loc("If it crumbles immediately and feels gritty, it is sandy. If it forms a sticky ribbon, it is clay.", "اگر فوراً بکھر جائے تو ریتلی؛ چپک کر لیس دار بنے تو چکنی۔", "جيڪڏهن فوري ڀري پوي ته وارياسي؛ جي چنبڙي ته چيڪي."), "result": loc("Soft ball that breaks cleanly = Loam", "نرم گولا جو آسانی سے ٹوٹے = میرا مٹی", "نرم گولو جيڪو آسانيءَ سان ٽٽي = لٽ مٽي")},
                    {"prompt": loc("Need exact nutrient or salinity advice?", "نمکیات یا کھاد کی درست ضرورت جاننی ہو؟", "لوڻاٺ يا ڀاڻ جي صحيح ضرورت ڄاڻڻي هجي؟"), "calculationOrNote": loc("Take a sample to your district Soil & Water Testing Lab.", "اپنے ضلع کی سوائل ٹیسٹنگ لیب سے جانچ کروائیں۔", "پنهنجي ضلعي جي سوائل ٽيسٽنگ ليب مان ٽيسٽ ڪرايو."), "result": loc("Safe, tested guidance", "مستند زرعی رہنمائی", "مستند زرعي رهنمائي")},
                ],
            },
            "questions": [
                (loc("Which soil type generally holds a balanced mix of water and air for most crops?", "کون سی مٹی زیادہ تر فصلوں کے لیے پانی اور ہوا کا بہترین توازن رکھتی ہے؟", "ڪهڙي مٽي گهڻن فصلن لاءِ پاڻي ۽ هوا جو بهترين توازن رکي ٿي؟"), loc("Loam (میرا مٹی)", "میرا مٹی (Loam)", "لٽ مٽي (Loam)"), loc("Pure gravel", "صرف بجری", "رڳو بجري"), loc("Solid concrete", "کنکریٹ", "ڪنڪريٽ"), loc("It combines sand, silt, and clay.", "یہ ریت، سلٹ اور چکنی مٹی کا متوازن مجموعہ ہے۔", "اها واري، لٽ ۽ چيڪي مٽيءَ جو متوازن ميلاپ آهي."), loc("Loamy soil drains well while holding enough moisture for roots.", "میرا مٹی پانی اور ہوا کا بہترین توازن رکھتی ہے۔", "لٽ مٽي پاڻي ۽ هوا جو بهترين توازن رکي ٿي.")),
                (loc("What happens when you pour water onto very sandy soil?", "بہت زیادہ ریتلی مٹی میں پانی ڈالنے سے کیا ہوتا ہے؟", "گهڻي وارياسي مٽيءَ ۾ پاڻي وجهڻ سان ڇا ٿئي ٿو؟"), loc("Water drains through very quickly", "پانی بہت تیزی سے نیچے نکل جاتا ہے", "پاڻي تمام جلدي هيٺ نڪري وڃي ٿو"), loc("Water stays pooled for a month", "پانی ایک مہینے تک کھڑا رہتا ہے", "پاڻي هڪ مهينو بيٺو رهي ٿو"), loc("Sand turns into clay", "ریت چکنی مٹی بن جاتی ہے", "واري چيڪي مٽي بڻجي ٿي"), loc("Sand particles are large with big gaps.", "ریت کے ذرات بڑے ہوتے ہیں۔", "واريءَ جا ذرا وڏا هوندا آهن."), loc("Large gaps between sand grains let water pass through rapidly.", "ریتلی مٹی میں پانی جلدی نیچے چلا جاتا ہے۔", "وارياسي مٽيءَ ۾ پاڻي جلدي هيٺ هليو وڃي ٿو.")),
                (loc("How does well-rotted compost or farmyard manure help soil?", "گلی سڑی دیسی کھاد (کمپوسٹ) مٹی کی کیسے مدد کرتی ہے؟", "ڳريل ديسي ڀاڻ (ڪمپوسٽ) مٽيءَ جي ڪيئن مدد ڪري ٿو؟"), loc("It adds organic matter, improves moisture holding, and feeds soil life", "یہ نامیاتی مادہ بڑھاتی، نمی محفوظ رکھتی اور مٹی کو زرخیز بناتی ہے", "اهو نامياتي مادو وڌائي ٿو، آلاڻ رکي ٿو ۽ مٽي زرخيز ڪري ٿو"), loc("It hardens soil like brick", "مٹی کو اینٹ جیسا سخت بناتی ہے", "مٽيءَ کي سر جهڙو سخت ڪري ٿو"), loc("It removes all air", "ساری ہوا نکال دیتی ہے", "سڄي هوا ڪڍي ڇڏي ٿو"), loc("Organic matter acts like a sponge.", "نامیاتی مادہ مٹی کو نرم اور زرخیز بناتا ہے۔", "نامياتي مادو مٽيءَ کي نرم ۽ زرخيز بڻائي ٿو."), loc("Compost improves structure and fertility in both sandy and clay soils.", "کمپوسٹ مٹی کی ساخت اور زرخیزی بہتر بناتی ہے۔", "ديسي ڀاڻ مٽيءَ جي بناوت ۽ زرخيزي بهتر ڪري ٿو.")),
                (loc("Before applying any chemical fertilizer or salinity treatment, what is the safest step?", "کوئی بھی کیمیائی کھاد استعمال کرنے سے پہلے محفوظ ترین قدم کیا ہے؟", "ڪو به ڪيميائي ڀاڻ وجهڻ کان اڳ محفوظ ترين قدم ڇا آهي؟"), loc("Get a soil test and consult your district Agriculture Extension Officer", "مٹی کا ٹیسٹ کروائیں اور مقامی زرعی افسر سے مشورہ کریں", "مٽيءَ جي ٽيسٽ ڪرايو ۽ مقامي زرعي عملدار کان مشورو وٺو"), loc("Double the amount blindly", "بغیر سوچے دگنی مقدار ڈال دیں", "بنا سوچي ٻيڻي مقدار وجھو"), loc("Mix unknown chemicals together", "نامعلوم کیمیکل ملا دیں", "اڻڄاتل ڪيميڪل ملايو"), loc("Never guess chemical quantities.", "کیمیکل کی مقدار کا اندازہ نہ لگائیں۔", "ڪيميڪل جي مقدار جو اندازو نه لڳايو."), loc("District soil labs give exact, safe recommendations and save money.", "مٹی کے ٹیسٹ سے درست رہنمائی ملتی ہے اور خرچ بچتا ہے۔", "مٽيءَ جي ٽيسٽ سان صحيح رهنمائي ملي ٿي.")),
                (loc("Which soil feels sticky when wet and cracks deeply when completely dry?", "کون سی مٹی گیلی ہونے پر چپچپی اور سوکھنے پر دراڑیں بناتی ہے؟", "ڪهڙي مٽي آلي هئڻ تي چنبڙندڙ ۽ سڪڻ تي ڏار ٺاهي ٿي؟"), loc("Clay soil", "چکنی مٹی", "چيڪي مٽي"), loc("Pure sand", "خالص ریت", "خالص واري"), loc("Dry leaves", "خشک پتے", "سڪل پن"), loc("Clay particles are tiny and pack tightly.", "چکنی مٹی کے ذرات بہت باریک ہوتے ہیں۔", "چيڪي مٽيءَ جا ذرا تمام باريڪ هوندا آهن."), loc("Heavy clay holds water tightly and cracks as it dries.", "چکنی مٹی گیلی ہونے پر چپچپی اور خشک ہونے پر پھٹتی ہے۔", "چيڪي مٽي سڪڻ تي ڏار ٺاهي ٿي.")),
                (loc("Why is burning crop stubble in the field discouraged by agriculture and health departments?", "کھیت میں فصل کی باقیات جلانے سے کیوں منع کیا جاتا ہے؟", "ٻنيءَ ۾ فصل جو ٻوسو ساڙڻ کان ڇو منع ڪيو وڃي ٿو؟"), loc("It destroys helpful soil organisms and creates dangerous smog", "اس سے مٹی کے مفید جرثومے ختم ہوتے ہیں اور خطرناک سموگ پھیلتا ہے", "ان سان زمين جا مفيد جيوڙا مرن ٿا ۽ خطرناڪ سموگ پکڙجي ٿو"), loc("It makes rain fall faster", "بارش تیز ہوتی ہے", "مينهن تيز پوي ٿو"), loc("It cools the air", "ہوا ٹھنڈی ہوتی ہے", "هوا ٿڌي ٿئي ٿي"), loc("Think of Punjab/Sindh winter smog and soil humus.", "سموگ اور مٹی کی زرخیزی کا نقصان یاد کریں۔", "سموگ ۽ مٽيءَ جي نقصان بابت سوچيو."), loc("Incorporating stubble or composting preserves soil health and clean air.", "باقیات جلانے کے بجائے کھاد بنانا مٹی اور صحت دونوں کے لیے بہتر ہے۔", "ٻوسو ساڙڻ بدران ڀاڻ ٺاهڻ زمين ۽ صحت لاءِ بهتر آهي.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Improves Soil Health' vs 'Harms Soil Health':", "'مٹی کو بہتر بنانے والے' اور 'نقصان دہ' الگ کریں:", "'مٽيءَ لاءِ مفيد' ۽ 'نقصانڪار' الڳ ڪريو:"),
                "b1": ("good", loc("Improves Soil", "مٹی کے لیے مفید", "مٽيءَ لاءِ مفيد")),
                "b2": ("bad", loc("Harms Soil", "مٹی کے لیے نقصان دہ", "مٽيءَ لاءِ نقصانڪار")),
                "cards": [
                    ("c1", loc("Well-rotted compost", "گلی سڑی دیسی کھاد", "ڳريل ديسي ڀاڻ"), "good"),
                    ("c2", loc("Crop rotation", "فصلوں کی ادل بدل", "فصل مٽائي پوکڻ"), "good"),
                    ("c3", loc("Burning crop stubble", "فصل کی باقیات جلانا", "فصل جو ٻوسو ساڙڻ"), "bad"),
                    ("c4", loc("Dumping plastic waste", "پلاسٹک کچرا پھینکنا", "پلاسٽڪ ڪچرو اڇلائڻ"), "bad"),
                ],
                "ok": loc("Compost and crop rotation nourish soil; burning stubble and dumping plastic degrade it.", "دیسی کھاد اور فصلوں کی ادل بدل مٹی کو زرخیز بناتی ہیں۔", "ديسي ڀاڻ ۽ فصل مٽائڻ زمين لاءِ مفيد آهن."),
            },
            "sources": ["PARC Soil Fertility & Management Guidelines", "Punjab/Sindh Agriculture Extension Advisory"],
        },
        {
            "id": "agri.l1.livestock.04", "subject": "agriculture", "level": "L1", "order": 4, "prerequisites": ["agri.l1.seasons.01"],
            "skills": ["agri.livestock_care"],
            "title": loc("Livestock Care Basics: Feed, Water, Shade & Calling a Vet", "مویشیوں کی بنیادی دیکھ بھال: چارہ، صاف پانی، سایہ اور ویٹ ڈاکٹر", "مال مويشين جي سار سنڀال: چارو، صاف پاڻي، ڇانو ۽ ويٽ ڊاڪٽر"),
            "objective": loc("Apply daily care fundamentals (clean water, shade, balanced fodder, hygiene) and recognise when to call a Veterinary Officer — without ever guessing drug dosages.", "مویشیوں کے لیے صاف پانی، سایہ، متوازن چارہ اور صفائی کے اصول اپنانا اور جاننا کہ ویٹرنری ڈاکٹر کو کب بلانا ہے — بغیر خود سے دوا کی مقدار بتائے۔", "مال مويشين لاءِ صاف پاڻي، ڇانو، متوازن چارو ۽ صفائيءَ جا اصول سکڻ ۽ ڄاڻڻ ته ويٽرنري ڊاڪٽر کي ڪڏهن سڏجي."),
            "body": loc("Healthy cattle, buffaloes, sheep, and goats need four daily essentials: clean fresh drinking water, balanced green and dry fodder, cool shade in Pakistan's hot summers, and a dry clean shelter. Never give unprescribed medicines or guess injection dosages — if an animal stops eating, bloats, has fever, or cannot stand, call your local Civil Veterinary Hospital or Livestock Officer immediately.", "صحت مند گائے، بھینس، بھیڑ اور بکریوں کو روزانہ چار چیزیں درکار ہیں: صاف تازہ پانی، متوازن سبز و خشک چارہ، گرمیوں میں ٹھنڈا سایہ اور صاف خشک باڑہ۔ خود سے دوائی یا ٹیکے کی مقدار ہرگز تجویز نہ کریں — اگر جانور چارہ چھوڑ دے، پیٹ پھولے، بخار ہو یا اٹھ نہ سکے تو فوراً قریبی ویٹرنری اسپتال یا لائیو اسٹاک افسر کو بلائیں۔", "صحت مند ڳئون، مينهن ۽ ٻڪرين کي روزانو چار شيون گهرجن: صاف تازو پاڻي، متوازن چارو، اونهاري ۾ ڇانو ۽ صاف سڪل واڙو. پنهنجي مرضيءَ سان دوا يا سئي جي مقدار هرگز نه ڏيو — بيماريءَ جي صورت ۾ فوري ويٽرنري ڊاڪٽر کي سڏيو."),
            "visual": "💧 Clean Water · 🌿 Balanced Fodder · 🌳 Summer Shade · 🩺 Call Vet for Illness (NO self-dosing)",
            "caption": loc("Vaccination schedules and treatments must always come from a qualified Veterinary Officer.", "ویکسینیشن شیڈول اور علاج ہمیشہ مستند ویٹرنری افسر کے مشورے سے کروائیں۔", "ويڪسينيشن ۽ علاج هميشه مستند ويٽرنري ڊاڪٽر جي مشوري سان ڪرايو."),
            "district_fact": ("livestock", loc("Official 2024–25 PBS Agricultural Census livestock counts in your district:", "پی بی ایس زرعی مردم شماری ۲۰۲۴-۲۵ کے مطابق آپ کے ضلع میں مویشی:", "پي بي ايس زرعي مردم شماري ۲۰۲۴-۲۵ موجب اوهان جي ضلعي ۾ مال مويشي:")),
            "uses": ["livestock"],
            "worked": {
                "title": loc("Worked Example: Heat Stress Check in June", "مثال: جون کی گرمی میں بھینس کی دیکھ بھال", "مثال: جون جي گرميءَ ۾ مينهن جي سار سنڀال"),
                "steps": [
                    {"prompt": loc("Provide shade and fresh cool water", "سایہ اور تازہ ٹھنڈا پانی فراہم کریں", "ڇانو ۽ تازو ٿڌو پاڻي ڏيو"), "calculationOrNote": loc("Buffaloes overheat quickly in direct midday sun and lose milk yield.", "تیز دھوپ میں بھینسیں جلد گرمی کا شکار ہوتی ہیں اور دودھ کم ہو جاتا ہے۔", "تيز اس ۾ مينهن جلدي گرميءَ جو شکار ٿين ٿيون ۽ کير گهٽجي ٿو."), "result": loc("Cooler animal, steadier milk", "جانور محفوظ اور دودھ برقرار", "جانور محفوظ ۽ کير برقرار")},
                    {"prompt": loc("What if the animal refuses fodder and breathes rapidly?", "اگر جانور چارہ چھوڑ دے اور تیز سانس لے؟", "جيڪڏهن جانور چارو ڇڏي ۽ تيز ساهه کڻي؟"), "calculationOrNote": loc("Do not pour home mixtures or guess medicine doses.", "خود سے ٹوٹکے یا اندازے سے دوا ہرگز نہ دیں۔", "اندازي سان دوا هرگز نه ڏيو."), "result": loc("Call local Veterinary Officer", "فوراً ویٹرنری ڈاکٹر کو بلائیں", "فوري ويٽرنري ڊاڪٽر کي سڏيو")},
                ],
            },
            "questions": [
                (loc("Which four daily basics keep livestock healthy?", "کون سی چار روزمرہ بنیادی چیزیں مویشیوں کو صحت مند رکھتی ہیں؟", "ڪهڙيون چار روزمره شيون مال مويشين کي صحت مند رکن ٿيون؟"), loc("Clean water, balanced fodder, summer shade, and a clean dry shelter", "صاف پانی، متوازن چارہ، سایہ اور صاف خشک باڑہ", "صاف پاڻي، متوازن چارو، ڇانو ۽ صاف سڪل واڙو"), loc("Dirty stagnant water only", "صرف گندا کھڑا پانی", "رڳو گندو بيٺل پاڻي"), loc("Direct midday sun with no shelter", "بغیر سائے کے تیز دھوپ", "بنا ڇانو تيز اس"), loc("Think of comfort, hydration, and hygiene.", "پانی، خوراک، سایہ اور صفائی یاد کریں۔", "پاڻي، خوراڪ، ڇانو ۽ صفائي ياد ڪريو."), loc("Clean water, fodder, shade, and hygiene prevent most avoidable stress.", "صاف پانی، چارہ، سایہ اور صفائی بنیادی ضروریات ہیں۔", "صاف پاڻي، چارو، ڇانو ۽ صفائي بنيادي ضرورتون آهن.")),
                (loc("If a cow or buffalo stops eating, bloats, or cannot stand, what should you do?", "اگر گائے یا بھینس چارہ چھوڑ دے، پیٹ پھولے یا اٹھ نہ سکے تو کیا کریں؟", "جيڪڏهن ڳئون يا مينهن چارو ڇڏي، پيٽ ڦوڪجي يا اٿي نه سگهي ته ڇا ڪريو؟"), loc("Call the nearest Civil Veterinary Hospital / Veterinary Officer immediately", "فوراً قریبی سرکاری ویٹرنری اسپتال یا ویٹ ڈاکٹر کو بلائیں", "فوري ويجھي سرڪاري ويٽرنري اسپتال يا ڊاڪٽر کي سڏيو"), loc("Guess an antibiotic dose from a neighbour", "پڑوسی کے اندازے سے دوا دے دیں", "پاڙيسريءَ جي اندازي سان دوا ڏيو"), loc("Wait one full week", "پورا ہفتہ انتظار کریں", "سڄو هفتو انتظار ڪريو"), loc("Downer or bloated animals are urgent vet emergencies.", "یہ ہنگامی حالت ہے؛ فوراً ویٹ ڈاکٹر کو بلائیں۔", "هي ايمرجنسي آهي؛ فوري ويٽرنري ڊاڪٽر سڏيو."), loc("Prompt veterinary care saves animals; never self-dose medicines.", "بروقت ویٹرنری علاج جانور کی جان بچاتا ہے۔", "بروقت ويٽرنري علاج جانور بچائي ٿو.")),
                (loc("Why should livestock drinking troughs be scrubbed regularly?", "مویشیوں کے پانی کی کھرلی باقاعدگی سے صاف کرنا کیوں ضروری ہے؟", "مال جي پاڻيءَ جي حوضي باقاعدگيءَ سان صاف ڪرڻ ڇو ضروري آهي؟"), loc("To prevent algae, dirt, and waterborne illness", "کائی، گندگی اور پانی کی بیماریوں سے بچاؤ کے لیے", "گندگي ۽ پاڻيءَ جي بيمارين کان بچاءُ لاءِ"), loc("To make the trough heavier", "کھرلی بھاری کرنے کے لیے", "حوضي ڳري ڪرڻ لاءِ"), loc("Animals prefer muddy water", "جانور گندا پانی پسند کرتے ہیں", "جانور گندو پاڻي پسند ڪن ٿا"), loc("Clean water keeps digestion and milk safe.", "صاف پانی ہاضمے اور دودھ کے لیے ضروری ہے۔", "صاف پاڻي صحت ۽ کير لاءِ ضروري آهي."), loc("Clean troughs reduce infection and encourage animals to drink enough water.", "صاف کھرلی سے جانور بیماریوں سے محفوظ رہتے ہیں۔", "صاف پاڻيءَ سان جانور بيمارين کان محفوظ رهن ٿا.")),
                (loc("Why is keeping the animal shed dry and removing dung daily helpful?", "باڑہ خشک رکھنا اور گوبر روزانہ صاف کرنا کیوں مفید ہے؟", "واڙو سڪل رکڻ ۽ ڇيڻو روز صاف ڪرڻ ڇو مفيد آهي؟"), loc("It reduces flies, hoof infections, and udder problems", "اس سے مکھیاں، کھر اور تھن کی بیماریاں کم ہوتی ہیں", "ان سان مکيون، کُرن ۽ ٿڻن جون بيماريون گهٽجن ٿيون"), loc("It stops animals from sleeping", "جانور سوتے نہیں", "جانور سمهن نٿا"), loc("It wastes time", "وقت ضائع ہوتا ہے", "وقت ضايع ٿئي ٿو"), loc("Wet dirty floors cause hoof rot and mastitis.", "گندے گیلے فرش سے بیماریاں پھیلتی ہیں۔", "گندي آلي فرش سان بيماريون پکڙجن ٿيون."), loc("Clean, dry bedding protects hooves and milk hygiene.", "صاف خشک باڑہ کھر اور دودھ دونوں کی حفاظت کرتا ہے۔", "صاف سڪل واڙو جانورن ۽ کير جي حفاظت ڪري ٿو.")),
                (loc("Who should set the vaccination schedule for your herd?", "آپ کے مویشیوں کی ویکسینیشن کا شیڈول کون طے کرے گا؟", "اوهان جي مال جي ويڪسينيشن جو شيڊول ڪير طئي ڪندو؟"), loc("Your provincial Livestock Department / Veterinary Officer", "صوبائی محکمہ لائیو اسٹاک یا ویٹرنری افسر", "صوبائي لائيو اسٽاڪ کاتو يا ويٽرنري آفيسر"), loc("An online guess", "انٹرنیٹ کا اندازہ", "انٽرنيٽ جو اندازو"), loc("No one ever needs vaccines", "ویکسین کی ضرورت نہیں", "ويڪسين جي ضرورت ناهي"), loc("Government Livestock Departments run seasonal FMD/HS drives.", "محکمہ لائیو اسٹاک موسمی ویکسینیشن مہم چلاتا ہے۔", "لائيو اسٽاڪ کاتو موسمي ويڪسينيشن هلائي ٿو."), loc("Follow your local Livestock Department's official vaccination calendar.", "محکمہ لائیو اسٹاک کے مستند شیڈول پر عمل کریں۔", "لائيو اسٽاڪ کاتي جي شيڊول تي عمل ڪريو.")),
                (loc("What should you do before milking a cow or buffalo?", "گائے یا بھینس کا دودھ دوہنے سے پہلے کیا کرنا چاہیے؟", "ڳئون يا مينهن جو کير ڏهڻ کان اڳ ڇا ڪرڻ گهرجي؟"), loc("Wash your hands, clean the udder gently, and use a clean steel bucket", "ہاتھ دھوئیں، تھن صاف کریں اور صاف اسٹیل کی بالٹی استعمال کریں", "هٿ ڌوئو، ٿڻ صاف ڪريو ۽ صاف بالٽي استعمال ڪريو"), loc("Use a dusty unwashed bucket", "گندی بالٹی استعمال کریں", "گندي بالٽي استعمال ڪريو"), loc("Skip handwashing", "ہاتھ نہ دھوئیں", "هٿ نه ڌوئو"), loc("Clean milking keeps milk fresh longer.", "صفائی سے دودھ دیر تک خراب نہیں ہوتا۔", "صفائيءَ سان کير دير تائين خراب نٿو ٿئي."), loc("Clean hands, clean udder, and clean vessels protect family health and milk quality.", "صفائی سے دودھ محفوظ اور معیاری رہتا ہے۔", "صفائيءَ سان کير محفوظ ۽ معياري رهي ٿو.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Good Livestock Care' vs 'Unsafe Practice':", "'بہتر دیکھ بھال' اور 'غیر محفوظ عمل' الگ کریں:", "'سٺي سار سنڀال' ۽ 'غير محفوظ عمل' الڳ ڪريو:"),
                "b1": ("good", loc("Good Care", "بہتر دیکھ بھال", "سٺي سار سنڀال")),
                "b2": ("unsafe", loc("Unsafe Practice", "غیر محفوظ عمل", "غير محفوظ عمل")),
                "cards": [
                    ("c1", loc("Provide summer shade & fresh water", "گرمی میں سایہ اور تازہ پانی", "اونهاري ۾ ڇانو ۽ تازو پاڻي"), "good"),
                    ("c2", loc("Call Vet Officer for sick animal", "بیمار جانور کے لیے ویٹ ڈاکٹر بلانا", "بيمار جانور لاءِ ويٽ ڊاڪٽر سڏڻ"), "good"),
                    ("c3", loc("Guessing injection dosage yourself", "خود سے ٹیکے کی مقدار کا اندازہ", "پاڻمرادو سئي جي مقدار جو اندازو"), "unsafe"),
                    ("c4", loc("Leaving shed muddy for weeks", "ہفتوں باڑہ کیچڑ میں چھوڑنا", "هفتن تائين واڙو گندو ڇڏڻ"), "unsafe"),
                ],
                "ok": loc("Shade, water, and qualified vet care protect herds; self-dosing and muddy sheds cause harm.", "سایہ، صاف پانی اور ویٹ ڈاکٹر محفوظ ہیں؛ خود سے دوا اور گندگی خطرناک۔", "ڇانو، پاڻي ۽ ويٽ ڊاڪٽر محفوظ آهن؛ پاڻمرادو دوا خطرناڪ."),
            },
            "sources": ["pbs-ag-census-2024-country", "Provincial Livestock & Dairy Development Department Extension Guide (Pakistan)"],
        },
        {
            "id": "agri.l2.records.05", "subject": "agriculture", "level": "L2", "order": 5, "prerequisites": ["agri.l1.seasons.01"],
            "skills": ["agri.farm_records"],
            "title": loc("Simple Record-Keeping for a Small Farm", "چھوٹے فارم کا سادہ حساب کتاب اور ریکارڈ", "ننڍي فارم جو سادو حساب ڪتاب ۽ رڪارڊ"),
            "objective": loc("Write down dates, input expenses, irrigation turns, and harvest weights in a simple farm notebook.", "سادہ کھاتے میں بوائی کی تاریخ، اخراجات، پانی کی باری اور پیداوار کا وزن درج کرنا۔", "سادي کاتي ۾ پوکائيءَ جي تاريخ، خرچ، پاڻيءَ جي واري ۽ پيداوار جو وزن لکڻ."),
            "body": loc("Memory fades over a six-month crop season. A simple notebook with four columns — Date, Item, Cash Out (your own numbers), and Cash In — shows whether a crop truly earned a surplus after subtracting seed, ploughing, water, labour, and transport.", "چھ ماہ کے زرعی موسم میں زبانی یادداشت بھول جاتی ہے۔ چار خانوں والی سادہ کاپی — تاریخ، تفصیل، خرچ اور آمدنی (اپنے حقیقی اعداد) — واضح کر دیتی ہے کہ بیج، ہل، پانی، مزدوری اور کرایہ نکال کر واقعی کتنا بچا۔", "ڇهن مهينن جي موسم ۾ زباني حساب وسري وڃي ٿو. چئن خانن واري سادي ڪاپي — تاريخ، تفصيل، خرچ ۽ آمدني — صاف ٻڌائي ٿي ته ٻج، هر، پاڻي ۽ مزدوري ڪڍي حقيقت ۾ ڪيترو بچيو."),
            "visual": "| Date | Activity / Item | Expense (Your Rs.) | Income (Your Rs.) |",
            "caption": loc("Always record your own actual bills — never rely on guesswork.", "ہمیشہ اپنی اصل رسیدیں اور اخراجات درج کریں — اندازوں پر بھروسہ نہ کریں۔", "هميشه پنهنجون اصل رسيدون ۽ خرچ لکو — اندازن تي ڀروسو نه ڪريو."),
            "currency": True,
            "worked": {
                "title": loc("Worked Example: One-Page Seasonal Summary (Illustrative)", "مثال: ایک صفحے کا موسمی خلاصہ (علامتی اعداد)", "مثال: هڪ صفحي جو موسمي خلاصو (علامتي انگ)"),
                "steps": [
                    {"prompt": loc("Add all recorded costs (illustrative)", "تمام درج اخراجات جمع کریں (علامتی)", "سڀ لکيل خرچ جوڙيو (علامتي)"), "calculationOrNote": loc("Seed 4,000 + Ploughing 6,000 + Harvest/Transport 5,000 = 15,000", "بیج ۴۰۰۰ + ہل ۶۰۰۰ + کٹائی و کرایہ ۵۰۰۰ = ۱۵۰۰۰", "ٻج 4000 + هر 6000 + لابارو 5000 = 15000"), "result": loc("Total Cost = 15,000", "کل خرچ = ۱۵۰۰۰", "ڪل خرچ = 15000")},
                    {"prompt": loc("Subtract Total Cost from Sales (illustrative 22,000)", "فروخت (علامتی ۲۲۰۰۰) سے کل خرچ گھٹائیں", "وڪري (علامتي 22000) مان ڪل خرچ ڪٽيو"), "calculationOrNote": loc("22,000 - 15,000 = 7,000", "۲۲۰۰۰ - ۱۵۰۰۰ = ۷۰۰۰", "22000 - 15000 = 7000"), "result": loc("Net Surplus = 7,000", "خالص بچت = ۷۰۰۰", "خالص بچت = 7000")},
                ],
            },
            "questions": [
                (loc("Why is writing down every farm expense better than keeping it in memory?", "ہر زرعی خرچ کاپی میں لکھنا زبانی یاد رکھنے سے کیوں بہتر ہے؟", "هر زرعي خرچ ڪاپيءَ ۾ لکڻ زباني ياد رکڻ کان ڇو بهتر آهي؟"), loc("Small bills add up over months and written records show true profit or loss", "چھوٹے خرچ مہینوں میں جمع ہو جاتے ہیں اور تحریری کھاتہ اصل نفع یا نقصان دکھاتا ہے", "ننڍا خرچ مهينن ۾ گڏ ٿين ٿا ۽ لکيل کاتو اصل نفعو يا نقصان ڏيکاري ٿو"), loc("Notebooks grow crops automatically", "کاپی خود فصل اگاتی ہے", "ڪاپي پاڻ فصل پوکي ٿي"), loc("Paper costs nothing", "کاغذ مفت ہے", "ڪاغذ مفت آهي"), loc("Think of 6 months of small fuel, labour, and transport costs.", "۶ ماہ کے چھوٹے اخراجات یاد رکھنا مشکل ہوتا ہے۔", "ڇهن مهينن جا ننڍا خرچ ياد رکڻ ڏکيو آهي."), loc("Written records prevent forgetting hidden costs like transport and labour.", "تحریری کھاتہ کرایہ اور مزدوری جیسے اخراجات بھولنے نہیں دیتا۔", "لکيل کاتو لڪل خرچ وسرڻ نٿو ڏئي.")),
                (loc("Which four columns are enough for a starter farm record book?", "ابتدائی فارم کھاتے کے لیے کون سے چار خانے کافی ہیں؟", "شروعاتي فارم کاتي لاءِ ڪهڙا چار خانا ڪافي آهن؟"), loc("Date, Item/Activity, Expense, Income", "تاریخ، تفصیل، خرچ اور آمدنی", "تاريخ، تفصيل، خرچ ۽ آمدني"), loc("Only weather drawings", "صرف موسم کی تصویریں", "رڳو موسم جون تصويرون"), loc("Neighbours' names only", "صرف پڑوسیوں کے نام", "رڳو پاڙيسرين جا نالا"), loc("You need when, what, cash out, and cash in.", "کب، کیا، کتنا گیا اور کتنا آیا۔", "ڪڏهن، ڇا، ڪيترو خرچ ۽ ڪيتري آمدني."), loc("Date, Item, Expense, and Income capture every key transaction.", "یہ چار خانے مکمل حساب رکھتے ہیں۔", "هي چار خانا مڪمل حساب رکن ٿا.")),
                (loc("When should you write an expense in your notebook?", "خرچ کاپی میں کب درج کرنا چاہیے؟", "خرچ ڪاپيءَ ۾ ڪڏهن لکڻ گهرجي؟"), loc("The same day you spend or receive money", "اسی دن جب رقم خرچ ہو یا وصول ہو", "انهيءَ ڏينهن جڏهن پئسا خرچ ٿين يا ملن"), loc("Once a year from memory", "سال بعد یادداشت سے", "سال کان پوءِ يادگيريءَ مان"), loc("Never write small costs", "چھوٹے خرچ کبھی نہ لکھیں", "ننڍا خرچ ڪڏهن نه لکو"), loc("Same-day entries are accurate.", "اسی دن لکھنے سے غلطی نہیں ہوتی۔", "انهيءَ ڏينهن لکڻ سان غلطي نٿي ٿئي."), loc("Recording transactions the same day keeps figures accurate.", "اسی دن اندراج کرنے سے حساب درست رہتا ہے۔", "انهيءَ ڏينهن لکڻ سان حساب صحيح رهي ٿو.")),
                (loc("What non-cash details are also useful to note in a farm diary?", "نقد رقم کے علاوہ فارم ڈائری میں کون سی معلومات لکھنا مفید ہے؟", "پئسن کانسواءِ فارم ڊائريءَ ۾ ڪهڙي معلومات لکڻ مفيد آهي؟"), loc("Sowing date, seed variety, irrigation dates, and total weight harvested", "بوائی کی تاریخ، بیج کی قسم، آبپاشی کی تاریخیں اور کل پیداوار", "پوکائيءَ جي تاريخ، ٻج جو قسم، پاڻيءَ جون تاريخون ۽ ڪل پيداوار"), loc("Only TV dramas", "صرف ٹی وی ڈرامے", "رڳو ٽي وي ڊراما"), loc("Blank pages", "خالی صفحات", "خالي صفحا"), loc("Next year you can compare which sowing date yielded better.", "اگلے سال موازنہ کرنے میں مدد ملتی ہے۔", "ايندڙ سال مقابلو ڪرڻ ۾ مدد ملي ٿي."), loc("Logging dates and harvest weights helps improve decisions next season.", "تاریخیں اور وزن لکھنے سے اگلے موسم میں بہتر فیصلے ہوتے ہیں۔", "تاريخون ۽ وزن لکڻ سان ايندڙ موسم ۾ بهتر فيصلا ٿين ٿا.")),
                (loc("If total sales are less than total expenses, what does the record show?", "اگر کل فروخت کل اخراجات سے کم ہو تو کھاتہ کیا ظاہر کرتا ہے؟", "جيڪڏهن ڪل وڪرو ڪل خرچ کان گهٽ هجي ته کاتو ڇا ڏيکاري ٿو؟"), loc("A loss — time to review costs or yield next season", "نقصان — اگلے موسم میں اخراجات یا پیداوار کا جائزہ لینا ضروری ہے", "نقصان — ايندڙ موسم ۾ خرچ يا پيداوار جو جائزو وٺڻ ضروري آهي"), loc("A guaranteed profit", "یقینی منافع", "پڪو نفعو"), loc("Double income", "دگنی آمدنی", "ٻيڻي آمدني"), loc("Income minus Expense is negative.", "آمدنی میں سے خرچ گھٹانے پر منفی جواب آتا ہے۔", "آمدنيءَ مان خرچ ڪٽڻ تي ڪاٽو جواب اچي ٿو."), loc("When expenses exceed income, the farm made a loss.", "اخراجات زیادہ ہوں تو نقصان ہوتا ہے۔", "خرچ وڌيڪ هجن ته نقصان ٿئي ٿو.")),
                (loc("Why should you keep mandi receipts and weigh-bridge slips?", "منڈی کی پرچیاں اور کانٹے کی رسیدیں کیوں سنبھالنی چاہئیں؟", "منڊيءَ جون پرچيون ۽ ڪانٽي جون رسيدون ڇو سنڀالڻ گهرجن؟"), loc("To verify exact weight, deductions, and payment received", "درست وزن، کٹوتی اور وصول شدہ رقم کی تصدیق کے لیے", "صحيح وزن، ڪٽوتي ۽ مليل رقم جي تصديق لاءِ"), loc("To burn them immediately", "فوراً جلانے کے لیے", "فوري ساڙڻ لاءِ"), loc("They have no use", "ان کا کوئی فائدہ نہیں", "انهن جو ڪو فائدو ناهي"), loc("Receipts are proof of exact weight and commission.", "رسیدیں درست وزن اور کمیشن کا ثبوت ہوتی ہیں۔", "رسيدون صحيح وزن ۽ ڪميشن جو ثبوت آهن."), loc("Keeping slips protects farmers against calculation disputes.", "پرچیاں سنبھالنے سے حساب میں غلطی سے بچاؤ ہوتا ہے۔", "پرچيون سنڀالڻ سان حساب جي غلطيءَ کان بچاءُ ٿئي ٿو.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Farm Expense (Cash Out)' vs 'Farm Income (Cash In)':", "'فارم خرچ' اور 'فارم آمدنی' الگ کریں:", "'فارم خرچ' ۽ 'فارم آمدني' الڳ ڪريو:"),
                "b1": ("exp", loc("Expense (Out)", "خرچ (باہر گیا)", "خرچ (ٻاهر ويو)")),
                "b2": ("inc", loc("Income (In)", "آمدنی (اندر آیا)", "آمدني (اندر آيو)")),
                "cards": [
                    ("c1", loc("Buying certified seed", "مستند بیج خریدنا", "مستند ٻج خريدڻ"), "exp"),
                    ("c2", loc("Tractor ploughing fee", "ٹریکٹر ہل کا کرایہ", "ٽريڪٽر هر جو ڀاڙو"), "exp"),
                    ("c3", loc("Selling wheat grain", "گندم فروخت کرنا", "ڪڻڪ وڪڻڻ"), "inc"),
                    ("c4", loc("Selling fresh milk", "تازہ دودھ بیچنا", "تازو کير وڪڻڻ"), "inc"),
                ],
                "ok": loc("Seed and tractor fees are expenses; selling grain and milk brings in income.", "بیج اور ہل خرچ ہیں؛ گندم اور دودھ کی فروخت آمدنی۔", "ٻج ۽ هر خرچ آهن؛ ڪڻڪ ۽ کير جو وڪرو آمدني."),
            },
            "sources": ["FAO Farm Business School — Simple Record-Keeping Guide"],
        },
        {
            "id": "agri.l2.storage.06", "subject": "agriculture", "level": "L2", "order": 6, "prerequisites": ["agri.l1.seasons.01"],
            "skills": ["agri.post_harvest"],
            "title": loc("Post-Harvest Storage & Reducing Grain Waste", "کٹائی کے بعد محفوظ ذخیرہ اور نقصان میں کمی", "لاباري کان پوءِ محفوظ ذخيرو ۽ نقصان گهٽائڻ"),
            "objective": loc("Protect harvested grain from moisture, rodents, and mould using clean, dry, elevated storage practices — without guessing chemical fumigants.", "کٹائی کے بعد اناج کو نمی، چوہوں اور پھپھوندی سے بچانے کے محفوظ طریقے سیکھنا — بغیر خود سے کیمیکل کی مقدار تجویز کیے۔", "لاباري کان پوءِ اناج کي آلاڻ، ڪوئن ۽ فنگس کان بچائڻ جا محفوظ طريقا سکڻ."),
            "body": loc("A large share of rural harvest value is lost AFTER harvest due to damp grain, leaky roofs, rats, and dirty old sacks. Drying grain thoroughly before storing, cleaning bins, placing sacks on wooden pallets off the floor, and keeping storage rooms cool and dry cuts waste safely. Never use chemical fumigant tablets without trained extension supervision — they are highly toxic inside homes.", "فصل کا بڑا حصہ کٹائی کے بعد نمی، ٹپکتی چھت، چوہوں اور گندی بوریوں کی وجہ سے ضائع ہو جاتا ہے۔ ذخیرہ کرنے سے پہلے اناج کو اچھی طرح خشک کرنا، بھڑولہ صاف کرنا اور بوریوں کو زمین سے اونچے لکڑی کے تختوں پر رکھنا محفوظ طریقے ہیں۔ گھر کے اندر کیمیائی زہر کی گولیاں ہرگز اندازے سے استعمال نہ کریں۔", "فصل جو وڏو حصو لاباري کان پوءِ آلاڻ، ڪوئن ۽ گندي ڳوڻين سبب ضايع ٿي وڃي ٿو. اناج کي چڱيءَ طرح سڪائڻ، صاف ڀڙولي ۾ رکڻ ۽ ڳوڻين کي زمين کان مٿي ڪاٺ جي تختن تي رکڻ محفوظ طريقا آهن. گهر اندر زهريليون گوريون هرگز اندازي سان استعمال نه ڪريو."),
            "visual": "☀️ Dry Grain Thoroughly → 🧹 Clean Container → 🪵 Raised Off Floor → 🔒 Rodent-Tight Lid",
            "caption": loc("Keep grain storage separate from living rooms and strictly away from children if any pest control is advised by an officer.", "اناج کا ذخیرہ رہائشی کمروں اور بچوں کی پہنچ سے الگ محفوظ رکھیں۔", "اناج جو ذخيرو رهائشي ڪمرن ۽ ٻارن جي پهچ کان الڳ رکو."),
            "worked": {
                "title": loc("Worked Example: Checking a Grain Room Before Wheat Storage", "مثال: گندم ذخیرہ کرنے سے پہلے کمرے کی جانچ", "مثال: ڪڻڪ رکڻ کان اڳ ڪمري جي جاچ"),
                "steps": [
                    {"prompt": loc("Check floor and walls for dampness", "فرش اور دیواروں میں نمی چیک کریں", "فرش ۽ ڀتين ۾ آلاڻ چيڪ ڪريو"), "calculationOrNote": loc("Place sacks on wooden planks rather than directly on damp cement.", "بوریوں کو سیدھے فرش کے بجائے لکڑی کے تختوں پر رکھیں۔", "ڳوڻيون سڌي فرش بدران ڪاٺ جي تختن تي رکو."), "result": loc("Stops ground moisture", "زمینی نمی سے بچاؤ", "زميني آلاڻ کان بچاءُ")},
                    {"prompt": loc("Seal holes and clean out old spilled grain", "سوراخ بند کریں اور پرانے گرے دانے صاف کریں", "سوراخ بند ڪريو ۽ پراڻا داڻا صاف ڪريو"), "calculationOrNote": loc("Old grain attracts weevils and rodents to the new harvest.", "پرانے دانوں میں موجود کیڑے نئی فصل کو لگ جاتے ہیں۔", "پراڻن داڻن جا جيت نئين فصل کي لڳن ٿا."), "result": loc("Clean, pest-resistant store", "صاف اور محفوظ ذخیرہ", "صاف ۽ محفوظ ذخيرو")},
                ],
            },
            "questions": [
                (loc("What is the #1 cause of mould and spoilage in stored wheat or maize?", "ذخیرہ شدہ گندم یا مکئی میں پھپھوندی اور خرابی کی سب سے بڑی وجہ کیا ہے؟", "رکيل ڪڻڪ يا مڪئي ۾ فنگس ۽ خرابيءَ جو سڀ کان وڏو سبب ڇا آهي؟"), loc("Storing grain while it is still damp (high moisture)", "اناج کو نم حالت میں ذخیرہ کرنا", "اناج کي آلي حالت ۾ ذخيرو ڪرڻ"), loc("Storing grain in clean dry bins", "صاف خشک ڈرم میں رکھنا", "صاف سڪل ڊرم ۾ رکڻ"), loc("Raising sacks on wooden pallets", "بوریوں کو لکڑی کے تختوں پر رکھنا", "ڳوڻين کي ڪاٺ جي تختن تي رکڻ"), loc("Mould grows whenever moisture is trapped.", "نمی سے پھپھوندی پیدا ہوتی ہے۔", "آلاڻ سان فنگس پيدا ٿئي ٿي."), loc("Drying grain well before storage prevents mould and heating.", "ذخیرہ کرنے سے پہلے اناج کو خشک کرنا پھپھوندی سے بچاتا ہے۔", "اناج سڪائي رکڻ فنگس کان بچائي ٿو.")),
                (loc("Why should grain sacks be stacked on wooden planks instead of bare ground?", "اناج کی بوریاں ننگی زمین کے بجائے لکڑی کے تختوں پر کیوں رکھنی چاہئیں؟", "اناج جون ڳوڻيون خالي زمين بدران ڪاٺ جي تختن تي ڇو رکڻ گهرجن؟"), loc("To stop floor moisture from seeping into the bottom sacks", "فرش کی نمی کو نیچے والی بوریوں میں جانے سے روکنے کے لیے", "فرش جي آلاڻ کي هيٺين ڳوڻين ۾ وڃڻ کان روڪڻ لاءِ"), loc("To make sacks heavier", "بوریاں بھاری کرنے کے لیے", "ڳوڻيون ڳريون ڪرڻ لاءِ"), loc("So rats can reach easily", "تاکہ چوہے آسانی سے پہنچیں", "ته جيئن ڪوئا آسانيءَ سان پهچن"), loc("Cement and mud floors wick moisture upward.", "فرش سے نمی بوریوں میں چڑھ جاتی ہے۔", "فرش مان آلاڻ ڳوڻين ۾ چڙهي ٿي."), loc("Raising sacks off the floor keeps bottom layers dry.", "اونچے تختوں پر رکھنے سے نیچے کی بوریاں خشک رہتی ہیں۔", "مٿي تختن تي رکڻ سان ڳوڻيون سڪل رهن ٿيون.")),
                (loc("Why must toxic grain-fumigant tablets NEVER be used carelessly inside living spaces?", "اناج کی زہریلی گولیاں رہائشی کمروں میں لاپروائی سے کیوں نہیں رکھنی چاہئیں؟", "اناج جون زهريليون گوريون رهائشي ڪمرن ۾ ڇو نه رکڻ گهرجن؟"), loc("They release deadly poisonous gas that can kill family members", "ان سے جان لیوا زہریلی گیس نکلتی ہے جو گھر والوں کے لیے مہلک ہے", "انهن مان جان ليوا زهريلي گيس نڪري ٿي جيڪا خاندان لاءِ مهلك آهي"), loc("They make grain taste sweet", "اناج میٹھا ہو جاتا ہے", "اناج مٺو ٿئي ٿو"), loc("They turn wheat into rice", "گندم چاول بن جاتی ہے", "ڪڻڪ چانور بڻجي ٿي"), loc("Phosphine fumigants are a leading cause of rural accidental poisoning.", "یہ گولیاں شدید زہریلی گیس خارج کرتی ہیں۔", "اهي گوريون سخت زهريلي گيس ڇڏين ٿيون."), loc("Avoid toxic fumigants in homes; use dry, clean airtight bins (like metal silos) and consult extension officers.", "گھر میں زہریلی گولیاں نہ رکھیں؛ صاف خشک دھاتی ڈرم یا محفوظ طریقے اپنائیں۔", "گهر ۾ زهريليون گوريون نه رکو؛ صاف سڪل ڊرم استعمال ڪريو.")),
                (loc("What should you do with old spilled grain before bringing in the new harvest?", "نئی فصل لانے سے پہلے گودام میں بکھرے پرانے دانوں کا کیا کریں؟", "نئون فصل آڻڻ کان اڳ گودام ۾ پيل پراڻن داڻن جو ڇا ڪريو؟"), loc("Sweep and clean the store completely so old insects do not infest new grain", "مکمل صفائی کریں تاکہ پرانے کیڑے نئے اناج کو نہ لگیں", "مڪمل صفائي ڪريو ته جيئن پراڻا جيت نئين اناج کي نه لڳن"), loc("Mix old insect-ridden grain with fresh grain", "پرانے کیڑے والے دانے نئے میں ملا دیں", "پراڻا جيتن وارا داڻا نئين ۾ ملايو"), loc("Leave it in the corners", "کونوں میں پڑا رہنے دیں", "ڪنڊن ۾ پيل رهڻ ڏيو"), loc("Old residues hide weevils.", "پرانے دانوں میں سسری چھپی ہوتی ہے۔", "پراڻن داڻن ۾ جيت لڪل هوندا آهن."), loc("Thorough cleaning breaks the storage-pest cycle.", "گودام کی مکمل صفائی نئی فصل کو کیڑوں سے بچاتی ہے۔", "گودام جي صفائي نئين فصل کي جيتن کان بچائي ٿي.")),
                (loc("How can vegetable or fruit farmers reduce bruising on the way to market?", "سبزی اور پھل کے کسان منڈی لے جاتے وقت نقصان کیسے کم کر سکتے ہیں؟", "ڀاڄي ۽ ميوي جا هاري منڊي وڃندي نقصان ڪيئن گهٽائي سگهن ٿا؟"), loc("Pack in sturdy ventilated crates instead of overstuffed sacks", "بھری ہوئی بوریوں کے بجائے مضبوط ہوا دار کریٹس میں پیک کریں", "ڀريل ڳوڻين بدران مضبوط هوادار ڪريٽن ۾ پيڪ ڪريو"), loc("Stack heavy stones on top of mangoes", "آموں پر بھاری پتھر رکھیں", "انبن تي ڳرا پٿر رکو"), loc("Leave produce in hot noon sun for hours", "تیز دھوپ میں گھنٹوں چھوڑ دیں", "تيز اس ۾ ڪلاڪن تائين ڇڏيو"), loc("Crushed produce sells for far less.", "دبے اور خراب پھل کی قیمت کم ملتی ہے۔", "دٻيل ميوي جو اگهه گهٽ ملي ٿو."), loc("Ventilated crates and shaded transport keep produce fresh and higher value.", "ہوا دار کریٹس اور سائے میں ترسیل سے معیار برقرار رہتا ہے۔", "هوادار ڪريٽ ۽ ڇانو ۾ پهچائڻ سان معيار برقرار رهي ٿو.")),
                (loc("How often should you inspect stored grain during monsoon?", "مون سون کے دوران ذخیرہ شدہ اناج کا معائنہ کتنی بار کرنا چاہیے؟", "مون سون دوران رکيل اناج جو معائنو ڪيتري وقت کان پوءِ ڪرڻ گهرجي؟"), loc("Regularly every 1–2 weeks to catch dampness or leaks early", "ہر ۱ سے ۲ ہفتے بعد تاکہ نمی یا رساؤ کا فوراً پتہ چلے", "هر ۱ کان ۲ هفتن بعد ته جيئن آلاڻ يا ٽمڻ جي فوري خبر پوي"), loc("Never check until next year", "اگلے سال تک کبھی نہ دیکھیں", "ايندڙ سال تائين ڪڏهن نه ڏسو"), loc("Leave roof leaks open", "چھت کا رساؤ کھلا چھوڑ دیں", "ڇت جو ٽمڻ کليل ڇڏيو"), loc("Early checks prevent losing the entire bin.", "جلد معائنے سے پورا ذخیرہ بچایا جا سکتا ہے۔", "جلدي معائني سان سڄو ذخيرو بچي سگهي ٿو."), loc("Regular checks let you re-dry grain before spoilage spreads.", "باقاعدہ معائنے سے بروقت کارروائی ممکن ہوتی ہے۔", "باقاعدي معائني سان بروقت بچاءُ ممڪن آهي.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Safe Storage Practice' vs 'Causes Waste / Danger':", "'محفوظ ذخیرہ کاری' اور 'نقصان / خطرہ' الگ کریں:", "'محفوظ ذخيرو' ۽ 'نقصان / خطرو' الڳ ڪريو:"),
                "b1": ("safe", loc("Safe Storage", "محفوظ ذخیرہ", "محفوظ ذخيرو")),
                "b2": ("bad", loc("Waste / Danger", "نقصان / خطرہ", "نقصان / خطرو")),
                "cards": [
                    ("c1", loc("Dry grain well before bagging", "بوری میں بھرنے سے پہلے اناج خشک کرنا", "ڳوڻيءَ کان اڳ اناج سڪائڻ"), "safe"),
                    ("c2", loc("Use raised wooden pallets", "زمین سے اونچے تختوں پر رکھنا", "زمين کان مٿي تختن تي رکڻ"), "safe"),
                    ("c3", loc("Stacking sacks on damp floor", "گیلے فرش پر بوریاں رکھنا", "آلي فرش تي ڳوڻيون رکڻ"), "bad"),
                    ("c4", loc("Keeping toxic tablets in bedroom", "رہائشی کمرے میں زہریلی گولیاں رکھنا", "رهائشي ڪمري ۾ زهريليون گوريون رکڻ"), "bad"),
                ],
                "ok": loc("Dry grain and raised pallets preserve harvest; damp floors and indoor fumigants cause spoilage and poisoning.", "خشک اناج اور اونچے تختے محفوظ ہیں؛ گیلے فرش اور زہریلی گولیاں خطرناک۔", "سڪل اناج ۽ مٿي تختا محفوظ آهن؛ آلو فرش ۽ زهريليون گوريون خطرناڪ."),
            },
            "sources": ["FAO Post-Harvest Grain Storage Guidelines", "PARC Grain Storage Advisory"],
        },
        {
            "id": "agri.l2.croptable.07", "subject": "agriculture", "level": "L2", "order": 7, "prerequisites": ["agri.l1.seasons.01", "agri.l2.records.05"],
            "skills": ["agri.reading_crop_tables"],
            "title": loc("Reading a Crop Table for Your Own District", "اپنے ضلع کے فصل جدول کو پڑھنا اور سمجھنا", "پنهنجي ضلعي جو فصل جدول پڙهڻ ۽ سمجهڻ"),
            "objective": loc("Read area (acres), production (tonnes/bales), season, and source citations in an official district crop table.", "سرکاری ضلعی فصل جدول میں رقبہ (ایکڑ)، پیداوار (ٹن/گانٹھ)، موسم اور سرکاری حوالہ پڑھنا۔", "سرڪاري ضلعي فصل جدول ۾ ايراضي (ايڪڙ)، پيداوار، موسم ۽ سرڪاري حوالو پڙهڻ."),
            "body": loc("Official agricultural tables — like MNFSR Crops Area & Production (CAP) 2024–25 — list each crop's planted area and total production. Area tells you how much land was planted; production tells you how much was harvested; dividing production by area gives average yield per acre. Always check the year and source citation!", "سرکاری زرعی جدول — جیسے ایم این ایف ایس آر ۲۰۲۴-۲۵ — ہر فصل کا کاشت کردہ رقبہ اور کل پیداوار دکھاتے ہیں۔ رقبہ بتاتا ہے کتنی زمین پر فصل بوئی گئی، پیداوار بتاتی ہے کل کتنا اناج نکلا، اور پیداوار کو رقبے پر تقسیم کرنے سے فی ایکڑ اوسط پیداوار نکلتی ہے۔ ہمیشہ سال اور ماخذ ضرور دیکھیں۔", "سرڪاري زرعي جدول — جهڙوڪ ايم اين ايف ايس آر ۲۰۲۴-۲۵ — هر فصل جي ايراضي ۽ ڪل پيداوار ڏيکارين ٿا. پيداوار کي ايراضيءَ تي ورهائڻ سان في ايڪڙ اوسط پيداوار نڪري ٿي. هميشه سال ۽ ذريعو ضرور ڏسو."),
            "visual": "Area (Acres) + Production (Tonnes) → Yield per Acre = Production ÷ Area",
            "caption": loc("A district table shows what is grown across the whole district — never a guaranteed profit for one farm.", "ضلعی جدول پورے ضلع کی کاشت دکھاتا ہے، کسی ایک فارم کے یقینی منافع کی ضمانت نہیں۔", "ضلعي جدول سڄي ضلعي جي پوک ڏيکاري ٿو، ڪنهن هڪ فارم جي پڪي نفعي جي ضمانت ناهي."),
            "district_fact": ("crops", loc("Inspect the real 2024–25 official crop rows extracted for your district:", "اپنے ضلع کے مستند ۲۰۲۴-۲۵ فصل اعداد کا جائزہ لیں:", "پنهنجي ضلعي جا مستند ۲۰۲۴-۲۵ فصل انگ ڏسو:")),
            "uses": ["crops"],
            "worked": {
                "title": loc("Worked Example: Calculating Yield per Acre", "مثال: فی ایکڑ پیداوار نکالنا", "مثال: في ايڪڙ پيداوار ڪڍڻ"),
                "steps": [
                    {"prompt": loc("Read Area and Production (illustrative)", "رقبہ اور پیداوار پڑھیں (علامتی مثال)", "ايراضي ۽ پيداوار پڙهو (علامتي مثال)"), "calculationOrNote": loc("Area = 10 acres, Production = 15 tonnes.", "رقبہ = ۱۰ ایکڑ، پیداوار = ۱۵ ٹن۔", "ايراضي = 10 ايڪڙ، پيداوار = 15 ٽن."), "result": loc("Two numbers ready", "دونوں اعداد تیار", "ٻئي انگ تيار")},
                    {"prompt": loc("Divide Production by Area", "پیداوار کو رقبے پر تقسیم کریں", "پيداوار کي ايراضيءَ تي ورهايو"), "calculationOrNote": loc("15 ÷ 10 = 1.5 tonnes per acre.", "۱۵ ÷ ۱۰ = ۱.۵ ٹن فی ایکڑ۔", "15 ÷ 10 = 1.5 ٽن في ايڪڙ."), "result": loc("Yield = 1.5 tonnes/acre", "اوسط پیداوار = ۱.۵ ٹن فی ایکڑ", "اوسط پيداوار = 1.5 ٽن في ايڪڙ")},
                ],
            },
            "questions": [
                (loc("In a district crop table, what does the 'Area (Acres)' column tell you?", "ضلعی فصل جدول میں 'رقبہ (ایکڑ)' کا کالم کیا بتاتا ہے؟", "ضلعي فصل جدول ۾ 'ايراضي (ايڪڙ)' جو ڪالم ڇا ٻڌائي ٿو؟"), loc("How much land was planted with that crop in the district", "ضلع میں اس فصل کے زیرِ کاشت زمین کی مقدار", "ضلعي ۾ ان فصل هيٺ پوکيل زمين جي مقدار"), loc("The price per kg in the shop", "دکان پر فی کلو قیمت", "دڪان تي في ڪلو اگهه"), loc("The farmer's phone number", "کسان کا فون نمبر", "هاريءَ جو فون نمبر"), loc("Area measures land size.", "رقبہ زمین کی پیمائش ہے۔", "ايراضي زمين جي ماپ آهي."), loc("Area shows total planted acreage for that crop.", "رقبہ اس فصل کی کاشت شدہ زمین دکھاتا ہے۔", "ايراضي پوکيل زمين ڏيکاري ٿي.")),
                (loc("How do you calculate average yield per acre from a table?", "جدول سے فی ایکڑ اوسط پیداوار کیسے نکالی جاتی ہے؟", "جدول مان في ايڪڙ اوسط پيداوار ڪيئن ڪڍبي آهي؟"), loc("Divide total production by total area", "کل پیداوار کو کل رقبے پر تقسیم کر کے", "ڪل پيداوار کي ڪل ايراضيءَ تي ورهائي"), loc("Add area and year together", "رقبہ اور سال جمع کر کے", "ايراضي ۽ سال جوڙي"), loc("Multiply area by 100", "رقبے کو ۱۰۰ سے ضرب دے کر", "ايراضيءَ کي 100 سان ضرب ڏئي"), loc("Yield = Production ÷ Area.", "پیداوار ÷ رقبہ = فی ایکڑ اوسط۔", "پيداوار ÷ ايراضي = في ايڪڙ اوسط."), loc("Dividing production by area gives average yield per acre.", "کل پیداوار ÷ کل رقبہ = فی ایکڑ اوسط پیداوار۔", "ڪل پيداوار ÷ ڪل ايراضي = في ايڪڙ پيداوار.")),
                (loc("Why is the 'Source & Year' citation important on every data table?", "ہر اعداد و شمار کے جدول پر 'ماخذ اور سال' کا حوالہ کیوں ضروری ہے؟", "هر انگن اکرن جي جدول تي 'ذريعو ۽ سال' جو حوالو ڇو ضروري آهي؟"), loc("So you know where the numbers came from and whether they are recent", "تاکہ معلوم ہو اعداد کہاں سے آئے اور کتنے تازہ ہیں", "ته جيئن خبر پوي انگ ڪٿان آيا ۽ ڪيترا تازا آهن"), loc("It is only decoration", "یہ صرف سجاوٹ ہے", "اهو رڳو سجاوٽ آهي"), loc("It changes the crop weight", "فصل کا وزن بدل دیتا ہے", "فصل جو وزن بدلائي ٿو"), loc("Data from 10 years ago may differ from 2024–25.", "پرانے اور نئے اعداد میں فرق ہو سکتا ہے۔", "پراڻن ۽ نون انگن ۾ فرق هوندو آهي."), loc("Citations let learners and facilitators verify accuracy and freshness.", "حوالہ اعداد کی تصدیق اور تازگی جانچنے میں مدد دیتا ہے۔", "حوالو انگن جي تصديق ۾ مدد ڪري ٿو.")),
                (loc("If a district shows 'Data pending' for crops, what does that mean?", "اگر کسی ضلع کی فصلوں پر 'اعداد و شمار زیرِ تکمیل' لکھا ہو تو اس کا کیا مطلب ہے؟", "جيڪڏهن ڪنهن ضلعي جي فصلن تي 'انگ اکر تيار ٿي رهيا آهن' لکيل هجي ته ڇا مطلب آهي؟"), loc("The official PDF did not list separate crop rows for that district, so no numbers were invented", "سرکاری فائل میں اس ضلع کی الگ قطار موجود نہیں تھی اس لیے کوئی عدد گھڑا نہیں گیا", "سرڪاري فائيل ۾ هن ضلعي جي الڳ قطار نه هئي تنهنڪري ڪو انگ ٺاهيو ناهي ويو"), loc("Zero food is eaten in that district", "وہاں کوئی خوراک نہیں", "اتي ڪا خوراڪ ناهي"), loc("The phone is broken", "فون خراب ہے", "فون خراب آهي"), loc("Honesty beats guessing.", "ایمانداری سے 'زیرِ تکمیل' لکھنا اندازے سے بہتر ہے۔", "ايمانداريءَ سان ٻڌائڻ اندازي کان بهتر آهي."), loc("'Data pending' means official district rows were unavailable; provincial context is shown instead.", "'اعداد و شمار زیرِ تکمیل' کا مطلب کوئی عدد فرض نہیں کیا گیا۔", "'انگ اکر تيار ٿي رهيا آهن' معنيٰ ڪو انگ گهڙيو ناهي ويو.")),
                (loc("Does a large crop acreage in your district automatically guarantee profit?", "کیا ضلع میں کسی فصل کا زیادہ رقبہ خود بخود منافع کی ضمانت ہے؟", "ڇا ضلعي ۾ ڪنهن فصل جي وڌيڪ ايراضي پاڻمرادو نفعي جي ضمانت آهي؟"), loc("No — profit depends on your own costs, yield, water, and local market prices", "نہیں — منافع آپ کے اخراجات، پیداوار، پانی اور منڈی کے نرخ پر منحصر ہے", "نه — نفعو اوهان جي خرچن، پيداوار ۽ منڊيءَ جي اگهه تي ٻڌل آهي"), loc("Yes, always 100% guaranteed", "ہاں، ہمیشہ ۱۰۰ فیصد یقینی", "ها، هميشه پڪو"), loc("Costs do not matter", "اخراجات کی کوئی اہمیت نہیں", "خرچن جي ڪا اهميت ناهي"), loc("District production is context, not a guarantee.", "ضلعی اعداد صرف تناظر ہیں، منافع کی ضمانت نہیں۔", "ضلعي انگ رڳو تناظر آهن، ضمانت ناهن."), loc("Always calculate your own costs and check local market conditions.", "ہمیشہ اپنے اخراجات اور مقامی منڈی کا حساب لگائیں۔", "هميشه پنهنجا خرچ ۽ مقامي منڊي چيڪ ڪريو.")),
                (loc("In MNFSR tables, 1 hectare equals roughly how many acres?", "ایم این ایف ایس آر جدول میں ۱ ہیکٹر تقریباً کتنے ایکڑ کے برابر ہے؟", "ايم اين ايف ايس آر جدول ۾ ۱ هيڪٽر تقريبن ڪيترن ايڪڙن جي برابر آهي؟"), loc("2.47 acres", "۲.۴۷ ایکڑ", "2.47 ايڪڙ"), loc("10 acres", "۱۰ ایکڑ", "10 ايڪڙ"), loc("0.5 acres", "۰.۵ ایکڑ", "0.5 ايڪڙ"), loc("1 ha = 2.47105 acres.", "۱ ہیکٹر = ۲.۴۷۱۰۵ ایکڑ۔", "1 هيڪٽر = 2.47105 ايڪڙ."), loc("1 hectare = 2.47105 acres (about 2.47 acres).", "۱ ہیکٹر تقریباً ۲.۴۷ ایکڑ کے برابر ہے۔", "1 هيڪٽر تقريبن 2.47 ايڪڙ آهي.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Found in Official District Crop Table' vs 'Check Locally (Not in Table)':", "'سرکاری فصل جدول میں موجود' اور 'مقامی طور پر معلوم کریں' الگ کریں:", "'سرڪاري فصل جدول ۾ موجود' ۽ 'مقامي طور پڇو' الڳ ڪريو:"),
                "b1": ("table", loc("In Official Table", "سرکاری جدول میں", "سرڪاري جدول ۾")),
                "b2": ("local", loc("Check Locally", "مقامی طور پر معلوم کریں", "مقامي طور پڇو")),
                "cards": [
                    ("c1", loc("District planted acres (2024–25)", "ضلع کا کاشت رقبہ", "ضلعي جي پوکيل ايراضي"), "table"),
                    ("c2", loc("Official MNFSR citation", "سرکاری حوالہ", "سرڪاري حوالو"), "table"),
                    ("c3", loc("Today's live mandi rate", "آج کا منڈی ریٹ", "اڄ جو منڊي اگهه"), "local"),
                    ("c4", loc("Your own tractor rent", "آپ کے ٹریکٹر کا کرایہ", "اوهان جي ٽريڪٽر جو ڀاڙو"), "local"),
                ],
                "ok": loc("Planted acres and citations come from official tables; today's prices and your own costs must be checked locally.", "رقبہ اور حوالہ سرکاری جدول میں؛ آج کا نرخ اور اپنے اخراجات مقامی طور پر معلوم کریں۔", "ايراضي ۽ حوالو جدول ۾؛ اڄ جو اگهه ۽ پنهنجا خرچ مقامي طور چيڪ ڪريو."),
            },
            "sources": ["mnfsr-cap-2024-25"],
        },
    ])

    # ================= HEALTH & SAFETY (L1-L2, 7 lessons — ALL with helpBox, ZERO dosing/chemical quantities) =================
    add_subject_lessons([
        {
            "id": "health.l1.handwashing.01", "subject": "health", "level": "L1", "order": 1, "prerequisites": [],
            "skills": ["health.handwashing"],
            "title": loc("Handwashing with Soap: Stopping Germs Early", "صابن سے ہاتھ دھونا: جراثیم سے بچاؤ کا آسان طریقہ", "صابڻ سان هٿ ڌوئڻ: جراثيم کان بچاءُ جو سولو طريقو"),
            "objective": loc("Follow WHO/UNICEF handwashing steps (soap + clean running water for 20 seconds) at critical daily times.", "ڈبلیو ایچ او اور یونیسیف کے مطابق اہم اوقات میں صابن اور صاف بہتے پانی سے ۲۰ سیکنڈ ہاتھ دھونا۔", "ڊبليو ايڇ او ۽ يونيسيف موجب اهم وقتن تي صابڻ ۽ صاف وهندڙ پاڻيءَ سان ۲۰ سيڪنڊ هٿ ڌوئڻ."),
            "body": loc("Invisible germs travel on hands from toilets, animals, and soil into food and mouths, causing diarrhoea and respiratory infections. Washing hands with soap and clean running water for at least 20 seconds — scrubbing palms, backs, between fingers, and under nails — is one of the strongest ways to protect children and elders.", "آنکھ سے نظر نہ آنے والے جراثیم بیت الخلا، جانوروں اور مٹی سے ہاتھوں کے ذریعے خوراک میں جا کر اسہال اور انفیکشن پھیلاتے ہیں۔ کم از کم ۲۰ سیکنڈ تک صابن اور صاف بہتے پانی سے ہتھیلیاں، انگلیوں کے درمیان اور ناخن دھونا پورے خاندان کو محفوظ رکھتا ہے۔", "اڻ ڏٺل جراثيم هٿن ذريعي کاڌي ۾ وڃي پيٽ جون بيماريون پکيڙين ٿا. گهٽ ۾ گهٽ ۲۰ سيڪنڊ صابڻ ۽ صاف وهندڙ پاڻيءَ سان هٿ ڌوئڻ سڄي خاندان کي محفوظ رکي ٿو."),
            "visual": "🧼 Wet → Lather Soap (20 sec: palms, backs, fingers, nails) → 💧 Rinse → Clean Towel / Air Dry",
            "caption": loc("Key moments: after toilet, after cleaning a child, after touching animals, and before cooking or eating.", "لازمی اوقات: بیت الخلا کے بعد، بچے کی صفائی کے بعد، جانور چھونے کے بعد، اور کھانا پکانے و کھانے سے پہلے۔", "لازمي وقت: واش روم کان پوءِ، ٻار جي صفائيءَ کان پوءِ، جانور ڇهڻ کان پوءِ ۽ کاڌي کان اڳ."),
            "helpBox": HEALTH_HELP_BOX,
            "worked": {
                "title": loc("Worked Example: Setting Up a Simple Handwashing Corner", "مثال: گھر میں ہاتھ دھونے کا سادہ انتظام", "مثال: گهر ۾ هٿ ڌوئڻ جو سادو انتظام"),
                "steps": [
                    {"prompt": loc("Keep soap right beside the water tap or lota", "نلکے یا لوٹے کے پاس صابن رکھیں", "نلڪي يا لوٽي وٽ صابڻ رکو"), "calculationOrNote": loc("Soap must be easy for children to reach.", "صابن بچوں کی پہنچ میں ہونا چاہیے۔", "صابڻ ٻارن جي پهچ ۾ هجي."), "result": loc("Encourages daily habit", "روزانہ کی عادت بنتی ہے", "روزاني عادت بڻجي ٿي")},
                    {"prompt": loc("Count slowly to 20 while lathering", "جھاگ بناتے ہوئے آہستہ ۲۰ تک گنیں", "گجي ٺاهيندي آهستي ۲۰ تائين ڳڻيو"), "calculationOrNote": loc("Include thumbs and fingertips.", "انگوٹھے اور انگلیوں کے پورے ضرور رگڑیں۔", "آڱوٺا ۽ آڱرين جا ڇيڙا ضرور مهٽيو."), "result": loc("Germs washed away", "جراثیم صاف", "جراثيم صاف")},
                ],
            },
            "questions": [
                (loc("For how long should you scrub your hands with soap according to WHO?", "ڈبلیو ایچ او کے مطابق صابن سے ہاتھ کتنی دیر تک رگڑنے چاہئیں؟", "ڊبليو ايڇ او موجب صابڻ سان هٿ ڪيتري دير مهٽڻ گهرجن؟"), loc("At least 20 seconds", "کم از کم ۲۰ سیکنڈ", "گهٽ ۾ گهٽ ۲۰ سيڪنڊ"), loc("1 second splash", "صرف ۱ سیکنڈ", "رڳو ۱ سيڪنڊ"), loc("Without any soap", "بغیر صابن کے", "بنا صابڻ"), loc("Enough time to wash palms, backs, fingers, and nails.", "ہتھیلیاں، انگلیاں اور ناخن دھونے کا پورا وقت۔", "تريون، آڱريون ۽ ننهن ڌوئڻ جو پورو وقت."), loc("Scrubbing with soap for at least 20 seconds removes germs effectively.", "کم از کم ۲۰ سیکنڈ صابن سے دھونا جراثیم صاف کرتا ہے۔", "گهٽ ۾ گهٽ ۲۰ سيڪنڊ صابڻ سان ڌوئڻ جراثيم صاف ڪري ٿو.")),
                (loc("Why is plain water alone NOT as effective as soap and water?", "صرف سادہ پانی صابن اور پانی جتنا مؤثر کیوں نہیں؟", "رڳو سادو پاڻي صابڻ ۽ پاڻيءَ جيترو اثرائتو ڇو ناهي؟"), loc("Soap breaks down grease and lifts germs off the skin", "صابن چکنائی توڑ کر جراثیم کو جلد سے الگ کر دیتا ہے", "صابڻ چڪنائي ٽوڙي جراثيم کي چمڙيءَ تان لاهي ٿو"), loc("Water is too cold", "پانی ٹھنڈا ہوتا ہے", "پاڻي ٿڌو هوندو آهي"), loc("Soap changes skin colour", "صابن رنگ بدلتا ہے", "صابڻ رنگ بدلائي ٿو"), loc("Germs stick to natural skin oils.", "جراثیم جلد کی چکنائی سے چپکے رہتے ہیں۔", "جراثيم چمڙيءَ جي چڪنائيءَ سان چنبڙيل هوندا آهن."), loc("Soap lifts oil and germs so running water rinses them away.", "صابن چکنائی اور جراثیم کو صاف کرتا ہے۔", "صابڻ چڪنائي ۽ جراثيم صاف ڪري ٿو.")),
                (loc("Which moment is MOST critical for washing hands with soap?", "صابن سے ہاتھ دھونے کا کون سا وقت سب سے اہم ہے؟", "صابڻ سان هٿ ڌوئڻ جو ڪهڙو وقت سڀ کان اهم آهي؟"), loc("After using the toilet and before preparing or eating food", "بیت الخلا کے بعد اور کھانا پکانے یا کھانے سے پہلے", "واش روم کان پوءِ ۽ کاڌو پچائڻ يا کائڻ کان اڳ"), loc("Only on Eid", "صرف عید پر", "رڳو عيد تي"), loc("Only when hands look muddy", "صرف کیچڑ لگنے پر", "رڳو مٽي لڳڻ تي"), loc("Germs are invisible even when hands look clean.", "صاف نظر آنے والے ہاتھوں پر بھی جراثیم ہو سکتے ہیں۔", "صاف نظر ايندڙ هٿن تي به جراثيم هوندا آهن."), loc("Always wash after toilet use and before handling food.", "بیت الخلا کے بعد اور کھانے سے پہلے ہاتھ ضرور دھوئیں۔", "واش روم کان پوءِ ۽ کاڌي کان اڳ هٿ ضرور ڌوئو.")),
                (loc("What should you do after caring for cattle, goats, or poultry?", "مویشیوں یا مرغیوں کی دیکھ بھال کے بعد کیا کرنا چاہیے؟", "مال مويشين يا ڪڪڙين جي سار سنڀال کان پوءِ ڇا ڪجي؟"), loc("Wash hands thoroughly with soap and water before entering the kitchen", "باورچی خانے جانے سے پہلے صابن سے اچھی طرح ہاتھ دھوئیں", "رڌڻي ۾ وڃڻ کان اڳ صابڻ سان چڱيءَ طرح هٿ ڌوئو"), loc("Wipe hands on your shirt", "قمیض سے ہاتھ پونچھ لیں", "قمیص سان هٿ اگهو"), loc("Eat immediately", "فوراً کھانا کھا لیں", "فوري کاڌو کائو"), loc("Animal dung carries diarrhoea-causing germs.", "گوبر اور مٹی میں جراثیم ہوتے ہیں۔", "ڇيڻي ۽ مٽيءَ ۾ جراثيم هوندا آهن."), loc("Washing after animal contact prevents family stomach illness.", "جانوروں کے بعد ہاتھ دھونا پیٹ کی بیماریوں سے بچاتا ہے۔", "جانورن کان پوءِ هٿ ڌوئڻ بيمارين کان بچائي ٿو.")),
                (loc("If a child has repeated watery diarrhoea and becomes weak, what should the family do?", "اگر بچے کو بار بار پتلے دست آئیں اور کمزوری ہو تو خاندان کیا کرے؟", "جيڪڏهن ٻار کي بار بار دست اچن ۽ ڪمزوري ٿئي ته خاندان ڇا ڪري؟"), loc("Take the child promptly to the nearest BHU, RHC, or doctor", "بچے کو فوراً قریبی BHU، RHC یا ڈاکٹر کے پاس لے جائیں", "ٻار کي فوري ويجھي BHU، RHC يا ڊاڪٽر وٽ کڻي وڃو"), loc("Stop giving all fluids", "پانی بالکل بند کر دیں", "پاڻي بلڪل بند ڪريو"), loc("Guess adult tablets", "بڑوں کی گولی اندازے سے دیں", "وڏن جي گوري اندازي سان ڏيو"), loc("Dehydration in children can become serious quickly.", "بچوں میں پانی کی کمی خطرناک ہو سکتی ہے۔", "ٻارن ۾ پاڻيءَ جي گهٽتائي خطرناڪ ٿي سگهي ٿي."), loc("Seek prompt care from a health worker or clinic; never guess medicines.", "فوراً کلینک یا ڈاکٹر سے رجوع کریں۔", "فوري ڪلينڪ يا ڊاڪٽر وٽ وڃو.")),
                (loc("Which parts of the hands are most often missed during quick washing?", "جلدی ہاتھ دھوتے وقت کون سے حصے اکثر رہ جاتے ہیں؟", "جلدي هٿ ڌوئڻ وقت ڪهڙا حصا اڪثر رهجي وڃن ٿا؟"), loc("Between fingers, thumbs, and under fingernails", "انگلیوں کے درمیان، انگوٹھے اور ناخن کے نیچے", "آڱرين جي وچ ۾، آڱوٺا ۽ ننهن هيٺ"), loc("Only the elbows", "صرف کہنیاں", "رڳو ٺونٺيون"), loc("Nothing is ever missed", "کچھ نہیں رہتا", "ڪجهه نٿو رهي"), loc("Pay attention to thumbs and nails.", "انگوٹھوں اور ناخنوں کو ضرور رگڑیں۔", "آڱوٺن ۽ ننهن کي ضرور مهٽيو."), loc("Scrubbing thumbs, fingertips, and between fingers ensures full cleaning.", "انگوٹھے، ناخن اور انگلیوں کے درمیان صاف کرنا ضروری ہے۔", "آڱوٺا ۽ ننهن صاف ڪرڻ ضروري آهي.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Wash Hands With Soap' vs 'Not Enough':", "'صابن سے ہاتھ دھونا' اور 'ناکافی طریقہ' الگ کریں:", "'صابڻ سان هٿ ڌوئڻ' ۽ 'ناڪافي طريقو' الڳ ڪريو:"),
                "b1": ("good", loc("Effective Handwashing", "مؤثر طریقہ", "اثرائتو طريقو")),
                "b2": ("weak", loc("Not Enough", "ناکافی", "ناڪافي")),
                "cards": [
                    ("c1", loc("Soap + running water for 20 sec", "صابن اور بہتے پانی سے ۲۰ سیکنڈ", "صابڻ ۽ وهندڙ پاڻي ۲۰ سيڪنڊ"), "good"),
                    ("c2", loc("Wash after toilet & before cooking", "بیت الخلا کے بعد اور کھانے سے پہلے", "واش روم کان پوءِ ۽ کاڌي کان اڳ"), "good"),
                    ("c3", loc("Quick 2-second rinse without soap", "بغیر صابن ۲ سیکنڈ دھونا", "بنا صابڻ ۲ سيڪنڊ ڌوئڻ"), "weak"),
                    ("c4", loc("Wiping hands on cloth only", "صرف کپڑے سے پونچھنا", "رڳو ڪپڙي سان اگهڻ"), "weak"),
                ],
                "ok": loc("Soap and 20 seconds of running water protect health; quick rinses leave germs behind.", "صابن اور ۲۰ سیکنڈ دھونا محفوظ ہے؛ جلدی دھونے سے جراثیم رہ جاتے ہیں۔", "صابڻ ۽ ۲۰ سيڪنڊ ڌوئڻ محفوظ آهي."),
            },
            "sources": ["WHO Hand Hygiene Guidelines", "UNICEF Pakistan WASH Programme"],
        },
        {
            "id": "health.l1.safewater.02", "subject": "health", "level": "L1", "order": 2, "prerequisites": ["health.l1.handwashing.01"],
            "skills": ["health.safe_water"],
            "title": loc("Safe Drinking Water Awareness (Boiling & Clean Storage)", "محفوظ پینے کے پانی کی آگاہی (ابالنا اور صاف ذخیرہ)", "محفوظ پيئڻ جي پاڻيءَ جي آگاهي (اٻارڻ ۽ صاف ذخيرو)"),
            "objective": loc("Keep household drinking water safe by boiling when water safety is uncertain, using clean covered containers, and consulting local health workers — with NO chemical quantities.", "جب پانی کے محفوظ ہونے پر شک ہو تو ابال کر، صاف ڈھکے برتن میں محفوظ رکھنا اور مقامی ہیلتھ ورکر سے رہنمائی لینا — بغیر کسی کیمیکل مقدار کے۔", "جڏهن پاڻيءَ جي صفائيءَ تي شڪ هجي ته اٻاري صاف ڍڪيل ٿانو ۾ رکڻ ۽ مقامي هيلٿ ورڪر کان مشورو وٺڻ — بنا ڪنهن ڪيميڪل مقدار جي."),
            "body": loc("Clear-looking water from canals, shallow wells, or flood-affected pumps can still carry invisible germs. Bringing drinking water to a rolling boil, letting it cool naturally, and storing it in a clean, narrow-necked or covered container with a tap or long-handled ladle helps keep water safe. Never dip unwashed cups or hands into the water pot. For community water testing or treatment guidance, contact your local Health Department or Lady Health Worker (LHW) — never guess chemical amounts.", "نہر، کم گہرے کنویں یا سیلاب سے متاثرہ نلکے کا صاف دکھنے والا پانی بھی جراثیم والا ہو سکتا ہے۔ پینے کے پانی کو اچھی طرح ابال کر ٹھنڈا کرنا اور صاف ڈھکے ہوئے برتن میں رکھنا محفوظ طریقہ ہے۔ برتن میں ہاتھ یا گندا گلاس نہ ڈبوئیں۔ پانی کی جانچ کے لیے محکمہ صحت یا لیڈی ہیلتھ ورکر سے رہنمائی لیں — کیمیکل کی مقدار ہرگز اندازے سے نہ ڈالیں۔", "ظاهري صاف نظر ايندڙ پاڻيءَ ۾ به جراثيم هوندا آهن. پاڻيءَ کي چڱيءَ طرح اٻاري ٿڌو ڪري صاف ڍڪيل ٿانو ۾ رکڻ محفوظ آهي. ٿانو ۾ گندو گلاس يا هٿ نه وجھو. پاڻيءَ جي جاچ لاءِ صحت کاتي يا ليڊي هيلٿ ورڪر کان مشورو وٺو."),
            "visual": "🔥 Rolling Boil → ❄️ Cool Naturally → 🏺 Clean Covered Container → 🚰 Pour / Long Ladle (No Hands Inside)",
            "caption": loc("Never guess bleach or chemical quantities — rely on boiling, clean covered storage, and local health authority guidance.", "بلیچ یا کسی کیمیکل کی مقدار کا اندازہ ہرگز نہ لگائیں — ابالنا، صاف ڈھکا برتن اور محکمہ صحت کی رہنمائی محفوظ ہیں۔", "ڪنهن به ڪيميڪل جي مقدار جو اندازو نه لڳايو — اٻارڻ ۽ صاف ڍڪيل ٿانو محفوظ آهن."),
            "helpBox": HEALTH_HELP_BOX,
            "worked": {
                "title": loc("Worked Example: Safe Water After Heavy Monsoon Rain", "مثال: تیز بارش کے بعد محفوظ پینے کا پانی", "مثال: تيز مينهن کان پوءِ محفوظ پيئڻ جو پاڻي"),
                "steps": [
                    {"prompt": loc("Settle muddy water through clean cloth first if turbid", "اگر پانی گدلا ہو تو پہلے صاف کپڑے سے چھان لیں", "جيڪڏهن پاڻي گدلو هجي ته پهرين صاف ڪپڙي مان ڇاڻيو"), "calculationOrNote": loc("Cloth removes visible mud but NOT invisible germs.", "کپڑا صرف مٹی روکتا ہے، جراثیم نہیں۔", "ڪپڙو رڳو مٽي روڪي ٿو، جراثيم نه."), "result": loc("Clearer water ready to boil", "ابالنے کے لیے تیار", "اٻارڻ لاءِ تيار")},
                    {"prompt": loc("Bring to a rolling boil, then cool in a clean covered pot", "پانی کو ابال کر صاف ڈھکے برتن میں ٹھنڈا کریں", "پاڻي اٻاري صاف ڍڪيل ٿانو ۾ ٿڌو ڪريو"), "calculationOrNote": loc("Heat inactivates harmful bacteria and viruses.", "ابالنے سے نقصان دہ جراثیم ختم ہو جاتے ہیں۔", "اٻارڻ سان نقصانڪار جراثيم ختم ٿين ٿا."), "result": loc("Safer drinking water", "محفوظ پینے کا پانی", "محفوظ پيئڻ جو پاڻي")},
                ],
            },
            "questions": [
                (loc("Why can crystal-clear canal or hand-pump water still make someone sick?", "صاف نظر آنے والا نہر یا نلکے کا پانی بھی بیماری کیوں پھیلا سکتا ہے؟", "صاف نظر ايندڙ نلڪي يا واهه جو پاڻي به بيماري ڇو پکيڙي سگهي ٿو؟"), loc("Germs are microscopic and invisible to the naked eye", "جراثیم بہت باریک ہوتے ہیں اور آنکھ سے نظر نہیں آتے", "جراثيم تمام باريڪ هوندا آهن ۽ اک سان نظر نٿا اچن"), loc("Clear water has no minerals", "صاف پانی میں نمکیات نہیں", "صاف پاڻيءَ ۾ لوڻ ناهي"), loc("Water is always hot", "پانی ہمیشہ گرم ہوتا ہے", "پاڻي هميشه گرم هوندو آهي"), loc("You cannot see bacteria by eye.", "جراثیم آنکھ سے دکھائی نہیں دیتے۔", "جراثيم اک سان نظر نٿا اچن."), loc("Invisible germs can contaminate clear-looking water.", "بظاہر صاف پانی میں بھی جراثیم ہو سکتے ہیں۔", "ظاهري صاف پاڻيءَ ۾ به جراثيم هوندا آهن.")),
                (loc("What is a reliable household way to make uncertain drinking water safer without chemicals?", "بغیر کیمیکل کے مشکوک پانی کو محفوظ بنانے کا قابلِ اعتماد گھریلو طریقہ کیا ہے؟", "بنا ڪيميڪل جي شڪي پاڻيءَ کي محفوظ بڻائڻ جو قابلِ اعتماد گهريلو طريقو ڇا آهي؟"), loc("Bring water to a rolling boil, cool, and store covered", "پانی کو اچھی طرح ابال کر ٹھنڈا کریں اور ڈھانپ کر رکھیں", "پاڻي چڱيءَ طرح اٻاري ٿڌو ڪري ڍڪي رکو"), loc("Leave it open in the courtyard", "صحن میں کھلا چھوڑ دیں", "اڱڻ ۾ کليل ڇڏيو"), loc("Stir it with a wooden stick", "لکڑی سے ہلائیں", "ڪاٺيءَ سان هلايو"), loc("Boiling inactivates germs reliably.", "ابالنا جراثیم ختم کرنے کا محفوظ طریقہ ہے۔", "اٻارڻ جراثيم ختم ڪرڻ جو محفوظ طريقو آهي."), loc("Boiling and clean covered storage is safe and requires no chemical guesswork.", "ابالنا اور صاف ڈھکا برتن محفوظ طریقہ ہے۔", "اٻارڻ ۽ صاف ڍڪيل ٿانو محفوظ آهي.")),
                (loc("How should you take drinking water out of a large household water pot?", "پانی کے بڑے گھڑے یا کولر سے پانی کیسے نکالنا چاہیے؟", "پاڻيءَ جي وڏي دلي مان پاڻي ڪيئن ڪڍجي؟"), loc("Use a tap or a clean long-handled ladle without touching the water", "ٹونٹی یا لمبے دستے والے صاف چمچ سے تاکہ ہاتھ پانی کو نہ لگیں", "نلڪي يا ڊگهي دستي واري صاف چمچي سان ته هٿ پاڻيءَ کي نه لڳن"), loc("Dip an unwashed cup with fingers inside", "انگلیاں ڈبو کر گلاس بھریں", "آڱريون ٻوڙي گلاس ڀريو"), loc("Leave the lid off all day", "ڈھکن سارا دن کھلا رکھیں", "ڍڪ سڄو ڏينهن کليل رکو"), loc("Dirty fingers re-contaminate boiled water.", "گندے ہاتھوں سے ابلا پانی دوبارہ آلودہ ہو جاتا ہے۔", "گندي هٿن سان اٻريل پاڻي وري گندو ٿي وڃي ٿو."), loc("Taps or long-handled ladles prevent re-contamination.", "ٹونٹی یا لمبا چمچ پانی کو دوبارہ آلودہ ہونے سے بچاتا ہے۔", "نلڪو يا ڊگهو چمچو پاڻي صاف رکي ٿو.")),
                (loc("Does straining water through a cloth alone make contaminated water safe to drink?", "کیا صرف کپڑے سے چھان لینے سے آلودہ پانی پینے کے قابل ہو جاتا ہے؟", "ڇا رڳو ڪپڙي مان ڇاڻڻ سان گندو پاڻي پيئڻ لائق ٿي وڃي ٿو؟"), loc("No — cloth removes mud, but boiling is still needed for germs", "نہیں — کپڑا صرف مٹی روکتا ہے، جراثیم کے لیے ابالنا ضروری ہے", "نه — ڪپڙو رڳو مٽي روڪي ٿو، جراثيم لاءِ اٻارڻ ضروري آهي"), loc("Yes, cloth removes every germ", "ہاں، کپڑا تمام جراثیم روک لیتا ہے", "ها، ڪپڙو سڀ جراثيم روڪي ٿو"), loc("Cloth boils the water", "کپڑا پانی ابال دیتا ہے", "ڪپڙو پاڻي اٻاري ٿو"), loc("Germs are far smaller than cloth threads.", "جراثیم کپڑے کے مساموں سے بہت چھوٹے ہوتے ہیں۔", "جراثيم ڪپڙي جي سوراخن کان تمام ننڍا آهن."), loc("Straining clears sediment; boiling handles microscopic germs.", "کپڑے سے چھاننے کے بعد ابالنا لازمی ہے۔", "ڇاڻڻ کان پوءِ اٻارڻ لازمي آهي.")),
                (loc("If your neighbourhood water smells strange after flooding, whom should you contact?", "سیلاب کے بعد علاقے کے پانی سے بو آئے تو کس سے رابطہ کریں؟", "ٻوڏ کان پوءِ پاڻيءَ مان بوءِ اچي ته ڪنهن سان رابطو ڪجي؟"), loc("Local Health Department / Lady Health Worker / Public Health Engineering", "مقامی محکمہ صحت، لیڈی ہیلتھ ورکر یا پبلک ہیلتھ ڈیپارٹمنٹ", "مقامي صحت کاتو، ليڊي هيلٿ ورڪر يا پبلڪ هيلٿ کاتو"), loc("Guess chemical drops yourself", "خود سے کیمیکل کے قطرے ڈالیں", "پاڻمرادو ڪيميڪل جا قطرا وجھو"), loc("Ignore the smell", "نظر انداز کر دیں", "نظر انداز ڪريو"), loc("Never guess chemical treatment amounts.", "کیمیکل کی مقدار خود سے کبھی تجویز نہ کریں۔", "ڪيميڪل جي مقدار جو اندازو نه لڳايو."), loc("Rely on boiled/verified safe water and report contamination to local health staff.", "ابلا پانی استعمال کریں اور محکمہ صحت کو اطلاع دیں۔", "اٻريل پاڻي استعمال ڪريو ۽ صحت کاتي کي اطلاع ڏيو.")),
                (loc("How should a drinking-water storage container be cared for?", "پینے کے پانی کے برتن کی دیکھ بھال کیسے کرنی چاہیے؟", "پيئڻ جي پاڻيءَ جي ٿانو جي صفائي ڪيئن ڪجي؟"), loc("Wash regularly with soap and clean water, and keep tightly covered", "باقاعدگی سے صابن اور صاف پانی سے دھوئیں اور ڈھانپ کر رکھیں", "باقاعدي صابڻ ۽ صاف پاڻيءَ سان ڌوئي ڍڪي رکو"), loc("Never wash the inside", "اندر سے کبھی نہ دھوئیں", "اندران ڪڏهن نه ڌوئو"), loc("Store right next to animal waste", "گوبر کے بالکل قریب رکھیں", "ڇيڻي جي بلڪل ويجهو رکو"), loc("Clean containers keep safe water safe.", "صاف برتن پانی کو محفوظ رکھتا ہے۔", "صاف ٿانو پاڻي محفوظ رکي ٿو."), loc("Regularly washed, covered containers keep water safe from dust and insects.", "باقاعدہ دھلائی اور ڈھکن پانی کو محفوظ رکھتے ہیں۔", "باقاعدي ڌوئڻ ۽ ڍڪڻ پاڻي محفوظ رکي ٿو.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Safe Water Habit' vs 'Unsafe Water Habit':", "'محفوظ پانی کی عادت' اور 'غیر محفوظ عادت' الگ کریں:", "'محفوظ پاڻيءَ جي عادت' ۽ 'غير محفوظ عادت' الڳ ڪريو:"),
                "b1": ("safe", loc("Safe Habit", "محفوظ عادت", "محفوظ عادت")),
                "b2": ("unsafe", loc("Unsafe Habit", "غیر محفوظ عادت", "غير محفوظ عادت")),
                "cards": [
                    ("c1", loc("Boil uncertain water & cool covered", "مشکوک پانی ابال کر ڈھانپ کر ٹھنڈا کرنا", "شڪي پاڻي اٻاري ڍڪي ٿڌو ڪرڻ"), "safe"),
                    ("c2", loc("Use a tap or long-handled ladle", "ٹونٹی یا لمبا چمچ استعمال کرنا", "نلڪو يا ڊگهو چمچو استعمال ڪرڻ"), "safe"),
                    ("c3", loc("Dipping unwashed hands into pot", "گندے ہاتھ گھڑے میں ڈالنا", "گندا هٿ دلي ۾ وجهڻ"), "unsafe"),
                    ("c4", loc("Guessing bleach amounts yourself", "خود سے بلیچ کی مقدار کا اندازہ", "پاڻمرادو بليچ جي مقدار جو اندازو"), "unsafe"),
                ],
                "ok": loc("Boiling and clean covered storage protect health; dipping hands and guessing chemicals are unsafe.", "ابالنا اور صاف ڈھکا برتن محفوظ ہیں؛ گندے ہاتھ اور اندازے سے کیمیکل خطرناک۔", "اٻارڻ ۽ صاف ڍڪيل ٿانو محفوظ آهن؛ اندازي سان ڪيميڪل خطرناڪ."),
            },
            "sources": ["WHO Household Water Treatment & Safe Storage Guidelines", "UNICEF Pakistan WASH"],
        },
        {
            "id": "health.l1.nutrition.03", "subject": "health", "level": "L1", "order": 3, "prerequisites": ["health.l1.handwashing.01"],
            "skills": ["health.nutrition"],
            "title": loc("Everyday Nutrition Basics for Pakistani Families", "پاکستانی خاندانوں کے لیے متوازن خوراک کی بنیادی باتیں", "پاڪستاني خاندانن لاءِ متوازن خوراڪ جون بنيادي ڳالهيون"),
            "objective": loc("Recognise balanced local food groups (grains, lentils/eggs/milk, seasonal vegetables & fruits) and safe hygiene.", "مقامی متوازن خوراک (اناج، دالیں/انڈے/دودھ، موسمی سبزیاں و پھل) کے گروپ پہچاننا۔", "مقامي متوازن خوراڪ (اناج، داليون/آنا/کير، موسمي ڀاڄيون ۽ ميوا) جا گروپ سڃاڻڻ."),
            "body": loc("Good nutrition does not require expensive packaged snacks. Everyday Pakistani foods provide what growing bodies need: whole grains (roti, rice) give energy; lentils (daal), chickpeas, eggs, milk, and meat build strength; seasonal vegetables (saag, spinach, carrots, tomatoes) and fruits (guava, citrus, mango) provide vitamins that help fight illness.", "متوازن خوراک کے لیے مہنگے پیکٹ والے اسنیکس ضروری نہیں۔ روزمرہ پاکستانی غذائیں مکمل طاقت دیتی ہیں: روٹی اور چاول توانائی دیتے ہیں؛ دالیں، چنے، انڈے، دودھ اور گوشت جسم مضبوط بناتے ہیں؛ موسمی سبزیاں (ساگ، پالک، گاجر) اور پھل (امرود، کینو، آم) بیماریوں سے لڑنے کی قوت دیتے ہیں۔", "سٺي خوراڪ لاءِ مهانگيون پيڪيٽ شيون ضروري ناهن. ماني ۽ چانور توانائي ڏين ٿا؛ داليون، چڻا، آنا ۽ کير طاقت ڏين ٿا؛ موسمي ڀاڄيون ۽ ميوا بيمارين سان وڙهڻ جي طاقت ڏين ٿا."),
            "visual": "🌾 Energy (Roti/Rice) + 🥚 Body-Building (Daal/Eggs/Milk) + 🥬 Protective (Vegetables/Fruits) + 💧 Safe Water",
            "caption": loc("Wash all raw fruits and vegetables with clean water before eating.", "تمام کچے پھل اور سبزیاں کھانے سے پہلے صاف پانی سے دھوئیں۔", "سڀ ڪچا ميوا ۽ ڀاڄيون کائڻ کان اڳ صاف پاڻيءَ سان ڌوئو."),
            "helpBox": HEALTH_HELP_BOX,
            "worked": {
                "title": loc("Worked Example: Building an Affordable Balanced Meal", "مثال: کم خرچ متوازن کھانا", "مثال: گهٽ خرچ متوازن کاڌو"),
                "steps": [
                    {"prompt": loc("Start with staple grain + protein", "اناج اور پروٹین شامل کریں", "اناج ۽ پروٽين شامل ڪريو"), "calculationOrNote": loc("Whole-wheat roti + daal (lentils) gives energy and protein.", "گندم کی روٹی اور دال توانائی اور پروٹین دیتی ہے۔", "ڪڻڪ جي ماني ۽ دال توانائي ۽ پروٽين ڏئي ٿي."), "result": loc("Energy + strength", "توانائی + طاقت", "توانائي + طاقت")},
                    {"prompt": loc("Add seasonal vegetable or fruit", "موسمی سبزی یا پھل شامل کریں", "موسمي ڀاڄي يا ميوو شامل ڪريو"), "calculationOrNote": loc("Spinach/saag, onion-tomato salad, or a seasonal guava adds vitamins.", "پالک، سلاد یا موسمی امرود وٹامن فراہم کرتا ہے۔", "پالڪ، سلاد يا زيتون/امرود وٽامن ڏين ٿا."), "result": loc("Complete balanced plate", "مکمل متوازن تھالی", "مڪمل متوازن کاڌو")},
                ],
            },
            "questions": [
                (loc("Which affordable Pakistani food group is rich in protein for growing children?", "کون سی کم خرچ پاکستانی خوراک بچوں کی نشوونما کے لیے پروٹین سے بھرپور ہے؟", "ڪهڙي سستي پاڪستاني خوراڪ ٻارن جي واڌ لاءِ پروٽين سان ڀرپور آهي؟"), loc("Lentils (daal), chickpeas, eggs, and milk", "دالیں، چنے، انڈے اور دودھ", "داليون، چڻا، آنا ۽ کير"), loc("Sugary fizzy drinks", "میٹھے سوڈے", "مٺا سوڊا"), loc("Plain white sugar", "صرف چینی", "رڳو کنڊ"), loc("Daal and eggs are everyday protein staples.", "دالیں اور انڈے پروٹین کا بہترین ذریعہ ہیں۔", "داليون ۽ آنا پروٽين جو بهترين ذريعو آهن."), loc("Lentils, chickpeas, eggs, and milk build strong muscles and growth.", "دالیں، چنے، انڈے اور دودھ جسم کو مضبوط بناتے ہیں۔", "داليون، چڻا، آنا ۽ کير جسم کي مضبوط بڻائين ٿا.")),
                (loc("Why are dark green leafy vegetables like spinach and saag valuable?", "پالک اور ساگ جیسی گہری سبز سبزیاں کیوں قیمتی ہیں؟", "پالڪ ۽ ساڳ جهڙيون سايون ڀاڄيون ڇو قيمتي آهن؟"), loc("They provide vitamins and iron that help keep blood and immunity healthy", "یہ وٹامن اور آئرن دیتی ہیں جو خون اور قوتِ مدافعت کے لیے مفید ہیں", "اهي وٽامن ۽ آئرن ڏين ٿيون جيڪي رت ۽ قوتِ مدافعت لاءِ مفيد آهن"), loc("They contain only sugar", "ان میں صرف چینی ہوتی ہے", "انهن ۾ رڳو کنڊ آهي"), loc("They replace drinking water", "پانی کی جگہ لیتی ہیں", "پاڻيءَ جي جاءِ وٺن ٿيون"), loc("Leafy greens help prevent anaemia and boost immunity.", "سبز پتے آئرن اور وٹامن کا ذریعہ ہیں۔", "سايون ڀاڄيون آئرن ۽ وٽامن ڏين ٿيون."), loc("Green leafy vegetables supply vital vitamins and iron.", "پالک اور ساگ وٹامن اور آئرن فراہم کرتے ہیں۔", "پالڪ ۽ ساڳ وٽامن ۽ آئرن ڏين ٿا.")),
                (loc("What should you do before eating raw fruits like guava or cucumbers?", "امرود یا کھیرے جیسے کچے پھل کھانے سے پہلے کیا کرنا چاہیے؟", "زيتون يا کيري جهڙا ڪچا ميوا کائڻ کان اڳ ڇا ڪجي؟"), loc("Wash them well with clean water", "انہیں صاف پانی سے اچھی طرح دھوئیں", "انهن کي صاف پاڻيءَ سان چڱيءَ طرح ڌوئو"), loc("Eat them straight from dusty ground", "مٹی سمیت کھا لیں", "مٽيءَ سميت کائو"), loc("Dip in dirty pond water", "گندے جوہڑ میں دھوئیں", "گندي تلاءَ ۾ ڌوئو"), loc("Dust and handling leave germs on skins.", "چھلکے پر دھول اور جراثیم لگے ہو سکتے ہیں۔", "کل تي مٽي ۽ جراثيم لڳل هوندا آهن."), loc("Washing raw produce with clean water removes dirt and germs.", "صاف پانی سے دھونا بیماریوں سے بچاتا ہے۔", "صاف پاڻيءَ سان ڌوئڻ بيمارين کان بچائي ٿو.")),
                (loc("Why should sugary sodas and salty packaged chips be limited for children?", "بچوں کے لیے میٹھے سوڈے اور پیکٹ والے چپس کم کیوں رکھنے چاہئیں؟", "ٻارن لاءِ مٺا سوڊا ۽ پيڪيٽ چپس گهٽ ڇو رکڻ گهرجن؟"), loc("They fill stomachs with sugar/salt without vitamins or protein", "یہ وٹامن اور پروٹین کے بغیر صرف چینی اور نمک سے پیٹ بھرتے ہیں", "اهي وٽامن ۽ پروٽين بنا رڳو کنڊ ۽ لوڻ سان پيٽ ڀرين ٿا"), loc("They are healthier than milk", "دودھ سے زیادہ صحت مند ہیں", "کير کان وڌيڪ صحت مند آهن"), loc("They build strong teeth", "دانت مضبوط بناتے ہیں", "ڏند مضبوط ڪن ٿا"), loc("Real local food gives far more nutrition per rupee.", "مقامی تازہ خوراک کہیں زیادہ غذائیت دیتی ہے۔", "مقامي تازي خوراڪ گهڻي غذائيت ڏئي ٿي."), loc("Fresh fruit, roasted chickpeas, or milk nourish children much better than sugary snacks.", "تازہ پھل، بھنے چنے اور دودھ بچوں کے لیے کہیں بہتر ہیں۔", "تازا ميوا، ڀڳل چڻا ۽ کير ٻارن لاءِ تمام بهتر آهن.")),
                (loc("If a child looks very pale, unusually tired, or is not gaining weight, what should parents do?", "اگر بچہ بہت پیلا، کمزور یا وزن نہ بڑھا رہا ہو تو والدین کیا کریں؟", "جيڪڏهن ٻار تمام پيلو، ڪمزور هجي يا وزن نه وڌائي ته والدين ڇا ڪن؟"), loc("Have the child checked at the nearest BHU, RHC, or by a Lady Health Worker", "قریبی BHU، RHC یا لیڈی ہیلتھ ورکر سے معائنہ کروائیں", "ويجھي BHU، RHC يا ليڊي هيلٿ ورڪر کان معائنو ڪرايو"), loc("Give random vitamin syrups without advice", "بغیر مشورے کوئی بھی شربت پلا دیں", "بنا مشوري ڪو به شربت پياريو"), loc("Ignore it for a year", "ایک سال نظر انداز کریں", "هڪ سال نظر انداز ڪريو"), loc("Health workers can check growth and guide safe nutrition.", "ہیلتھ ورکر بچے کی نشوونما جانچ کر درست رہنمائی کرتے ہیں۔", "هيلٿ ورڪر ٻار جي واڌ چيڪ ڪري صحيح رهنمائي ڪن ٿا."), loc("Always seek qualified health worker guidance for growth concerns.", "نشوونما کے مسائل پر ہیلتھ ورکر یا ڈاکٹر سے مشورہ کریں۔", "واڌ جي مسئلن تي هيلٿ ورڪر يا ڊاڪٽر کان مشورو وٺو.")),
                (loc("Which food group provides the main daily energy for farming and schoolwork?", "کھیتی باڑی اور پڑھائی کے لیے بنیادی توانائی کس خوراک سے ملتی ہے؟", "زراعت ۽ پڙهائيءَ لاءِ بنيادي توانائي ڪهڙي خوراڪ مان ملي ٿي؟"), loc("Whole grains such as wheat roti, rice, and maize", "اناج جیسے گندم کی روٹی، چاول اور مکئی", "اناج جهڙوڪ ڪڻڪ جي ماني، چانور ۽ مڪئي"), loc("Only salt", "صرف نمک", "رڳو لوڻ"), loc("Only tea", "صرف چائے", "رڳو چانهه"), loc("Grains supply steady carbohydrates.", "اناج جسم کو توانائی دیتا ہے۔", "اناج جسم کي توانائي ڏئي ٿو."), loc("Whole grains provide steady energy when paired with protein and vegetables.", "اناج توانائی کا بنیادی ذریعہ ہے۔", "اناج توانائيءَ جو بنيادي ذريعو آهي.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Nourishing Everyday Food' vs 'Limit / Occasional Only':", "'صحت بخش روزمرہ خوراک' اور 'کم استعمال کریں' الگ کریں:", "'صحت بخش روزمره خوراڪ' ۽ 'گهٽ استعمال ڪريو' الڳ ڪريو:"),
                "b1": ("good", loc("Nourishing Food", "صحت بخش خوراک", "صحت بخش خوراڪ")),
                "b2": ("limit", loc("Limit / Occasional", "کم استعمال کریں", "گهٽ استعمال ڪريو")),
                "cards": [
                    ("c1", loc("Roti & Daal", "روٹی اور دال", "ماني ۽ دال"), "good"),
                    ("c2", loc("Spinach & Guava", "پالک اور امرود", "پالڪ ۽ زيتون/امرود"), "good"),
                    ("c3", loc("Sugary fizzy soda", "میٹھا سوڈا", "مٺو سوڊا"), "limit"),
                    ("c4", loc("Packaged salty chips", "پیکٹ والے چپس", "پيڪيٽ چپس"), "limit"),
                ],
                "ok": loc("Roti, daal, greens, and local fruit nourish families; sugary sodas and packaged chips should be limited.", "روٹی، دال، ساگ اور پھل صحت بخش ہیں؛ میٹھے سوڈے اور چپس کم رکھیں۔", "ماني، دال ۽ ميوا صحت بخش آهن؛ مٺا سوڊا ۽ چپس گهٽ رکو."),
            },
            "sources": ["WHO Healthy Diet Guidelines", "UNICEF Pakistan Nutrition Guidance", "MoNHSRC Pakistan"],
        },
        {
            "id": "health.l1.hazards.04", "subject": "health", "level": "L1", "order": 4, "prerequisites": ["health.l1.handwashing.01"],
            "skills": ["health.hazards_safety"],
            "title": loc("Heat, Flood, Road & Fire Safety Basics", "گرمی، سیلاب، سڑک اور آگ سے حفاظت کے اصول", "گرمي، ٻوڏ، روڊ ۽ باهه کان حفاظت جا اصول"),
            "objective": loc("Follow NDMA/Rescue 1122 preparedness actions for heatwaves, floods, rural roads, and kitchen fires.", "این ڈی ایم اے اور ریسکیو 1122 کے مطابق لو، سیلاب، سڑک اور باورچی خانے کی آگ سے بچاؤ کے اصول اپنانا۔", "اين ڊي ايم اي ۽ ريسڪيو 1122 موجب گرمي، ٻوڏ، روڊ ۽ باهه کان بچاءُ جا اصول سکڻ."),
            "body": loc("Preparedness saves lives across Pakistan. In heatwaves: drink water often, rest in shade, cover your head, and check on elders. In floods: move early to higher ground, never walk or drive through fast floodwater, and avoid electric poles. On roads: wear helmets on motorcycles and look both ways. In kitchen fires: keep children away from open stoves and never throw water on burning cooking oil (cover with a metal lid or switch off gas).", "پیشگی احتیاط جانیں بچاتی ہے۔ شدید گرمی میں: بار بار پانی پیئیں، سائے میں آرام کریں اور بزرگوں کا خیال رکھیں۔ سیلاب میں: بروقت اونچی جگہ جائیں اور تیز بہتے پانی میں ہرگز نہ اتریں۔ سڑک پر: موٹر سائیکل پر ہیلمٹ پہنیں۔ باورچی خانے میں: جلتی تیل کی کڑاہی پر پانی نہ ڈالیں بلکہ دھاتی ڈھکن سے ڈھانپ دیں اور گیس بند کریں۔", "اڳواٽ احتياط جانيون بچائي ٿو. سخت گرميءَ ۾ پاڻي وڌيڪ پيئو ۽ ڇانو ۾ رهو. ٻوڏ ۾ مٿانهين جاءِ تي وڃو ۽ تيز وهندڙ پاڻيءَ ۾ نه لهو. روڊ تي هيلمٽ پايو. رڌڻي ۾ ٻرندڙ تيل تي پاڻي نه هاريو پر ڌاتوءَ جو ڍڪ رکي گيس بند ڪريو."),
            "visual": "☀️ Shade & Water · 🌊 Move High (Never Cross Fast Water) · 🪖 Helmet · 🔥 Cover Oil Fire (No Water)",
            "caption": loc("In any life-threatening emergency in Pakistan, call Rescue 1122 immediately.", "پاکستان میں کسی بھی ہنگامی صورتحال میں فوراً ریسکیو 1122 پر کال کریں۔", "پاڪستان ۾ ڪنهن به ايمرجنسيءَ ۾ فوري ريسڪيو 1122 تي ڪال ڪريو."),
            "helpBox": HEALTH_HELP_BOX,
            "worked": {
                "title": loc("Worked Example: Grease Fire in a Cooking Pan", "مثال: کڑاہی میں تیل کو آگ لگ جانا", "مثال: ڪڙاهيءَ ۾ تيل کي باهه لڳڻ"),
                "steps": [
                    {"prompt": loc("Turn off the gas cylinder/stove knob if safely reachable", "اگر محفوظ ہو تو چولہے یا سلنڈر کا والو بند کریں", "جي محفوظ هجي ته چلهي يا سلينڊر جو والو بند ڪريو"), "calculationOrNote": loc("Never pour water — water causes burning oil to explode outward.", "پانی ہرگز نہ ڈالیں ورنہ جلتا تیل اچھل کر پھیل جائے گا۔", "پاڻي هرگز نه هاريو ورنه ٻرندڙ تيل اڇلجي پکڙجي ويندو."), "result": loc("Fuel cut off", "ایندھن بند", "گيس بند")},
                    {"prompt": loc("Slide a flat metal lid over the pan to cut off oxygen", "کڑاہی پر دھاتی ڈھکن رکھ کر آکسیجن روک دیں", "ڪڙاهيءَ تي ڌاتوءَ جو ڍڪ رکي هوا بند ڪريو"), "calculationOrNote": loc("Leave covered until completely cool, or evacuate and call 1122 if fire spreads.", "آگ پھیلے تو باہر نکلیں اور 1122 کو کال کریں۔", "باهه پکڙجي ته ٻاهر نڪري 1122 کي ڪال ڪريو."), "result": loc("Fire smothered safely", "آگ محفوظ طریقے سے بجھ گئی", "باهه محفوظ طريقي سان وسامي وئي")},
                ],
            },
            "questions": [
                (loc("What should you NEVER pour on a burning cooking-oil pan?", "جلتے ہوئے کھانے کے تیل پر کیا چیز ہرگز نہیں ڈالنی چاہیے؟", "ٻرندڙ کائڻ جي تيل تي ڪهڙي شيءِ هرگز نه هارڻ گهرجي؟"), loc("Water", "پانی", "پاڻي"), loc("A flat metal lid", "دھاتی ڈھکن", "ڌاتوءَ جو ڍڪ"), loc("Turning off the stove", "چولہا بند کرنا", "چلهو بند ڪرڻ"), loc("Water turns to steam under hot oil and splashes flames everywhere.", "پانی گرم تیل میں بھاپ بن کر آگ پھیلا دیتا ہے۔", "پاڻي گرم تيل ۾ ٻاڦ بڻجي باهه پکيڙي ٿو."), loc("Never pour water on an oil fire — turn off heat and cover with a metal lid.", "تیل کی آگ پر پانی ہرگز نہ ڈالیں۔", "تيل جي باهه تي پاڻي هرگز نه هاريو.")),
                (loc("During a flood, why should you NEVER walk or drive through fast-moving water?", "سیلاب میں تیز بہتے پانی میں پیدل یا گاڑی لے کر کیوں نہیں اترنا چاہیے؟", "ٻوڏ ۾ تيز وهندڙ پاڻيءَ ۾ پيادل يا گاڏي کڻي ڇو نه لهڻ گهرجي؟"), loc("Even knee-deep moving water can sweep away people and vehicles and hides open drains", "گھٹنوں تک تیز پانی بھی انسان اور گاڑی بہا سکتا ہے اور کھلے گڑھے چھپا دیتا ہے", "گوڏن تائين تيز پاڻي به انسان ۽ گاڏي لوڙهي سگهي ٿو"), loc("Floodwater is always clean", "سیلابی پانی صاف ہوتا ہے", "ٻوڏ جو پاڻي صاف آهي"), loc("Walking makes the flood stop", "چلنے سے سیلاب رک جاتا ہے", "هلڻ سان ٻوڏ رڪجي ٿي"), loc("Moving water carries enormous force.", "بہتے پانی کی طاقت بہت زیادہ ہوتی ہے۔", "وهندڙ پاڻيءَ جي طاقت تمام وڌيڪ هوندي آهي."), loc("Move early to high ground and stay out of moving floodwater.", "بروقت اونچی جگہ جائیں اور بہتے پانی سے دور رہیں۔", "مٿانهين جاءِ تي وڃو ۽ وهندڙ پاڻيءَ کان پري رهو.")),
                (loc("Which two groups need extra checking during extreme summer heatwaves?", "شدید گرمی (ہیٹ ویو) میں کن دو گروہوں کا خاص خیال رکھنا ضروری ہے؟", "سخت گرميءَ (هيٽ ويو) ۾ ڪهڙن ٻن گروپن جو خاص خيال رکڻ ضروري آهي؟"), loc("Elderly family members and young children", "بزرگ افراد اور چھوٹے بچے", "بزرگ ۽ ننڍڙا ٻار"), loc("Rocks and walls", "پتھر اور دیواریں", "پٿر ۽ ڀتيون"), loc("No one is affected by heat", "گرمی کسی پر اثر نہیں کرتی", "گرمي ڪنهن تي اثر نٿي ڪري"), loc("Elders and infants dehydrate fastest.", "بزرگ اور بچے جلد گرمی اور پانی کی کمی کا شکار ہوتے ہیں۔", "بزرگ ۽ ٻار جلدي گرميءَ جو شڪار ٿين ٿا."), loc("Keep elders and young children cool, shaded, and hydrated.", "بزرگوں اور بچوں کو سائے اور پانی کی سہولت دیں۔", "بزرگن ۽ ٻارن کي ڇانو ۽ پاڻي ڏيو.")),
                (loc("What simple gear protects a motorcycle rider's head on rural and city roads?", "موٹر سائیکل سوار کے سر کی حفاظت کے لیے کیا پہننا ضروری ہے؟", "موٽرسائيڪل هلائيندڙ جي مٿي جي حفاظت لاءِ ڇا پائڻ ضروري آهي؟"), loc("A properly fastened helmet", "مضبوط بندھا ہوا ہیلمٹ", "چڱيءَ طرح ٻڌل هيلمٽ"), loc("A loose scarf only", "صرف ڈھیلا دوپٹہ", "رڳو ڍلو رومال"), loc("Nothing is needed", "کچھ ضروری نہیں", "ڪجهه ضروري ناهي"), loc("Head injuries are the leading cause of fatal road crashes.", "سر کی چوٹ حادثات میں سب سے خطرناک ہوتی ہے۔", "مٿي جي ڌڪ حادثن ۾ سڀ کان خطرناڪ آهي."), loc("A fastened helmet dramatically lowers the risk of fatal head injury.", "ہیلمٹ جان بچانے کا مؤثر ذریعہ ہے۔", "هيلمٽ جان بچائڻ جو مؤثر ذريعو آهي.")),
                (loc("If you smell leaking LPG gas in a closed kitchen, what should you do FIRST?", "بند باورچی خانے میں گیس لیک ہونے کی بو آئے تو سب سے پہلے کیا کریں؟", "بند رڌڻي ۾ گيس ليڪ ٿيڻ جي بوءِ اچي ته سڀ کان اڳ ڇا ڪريو؟"), loc("Open doors/windows, turn off the cylinder, and do NOT strike matches or flip electric switches", "دروازے کھڑکیاں کھولیں، سلنڈر بند کریں اور ماچس یا بجلی کا سوئچ ہرگز نہ چلائیں", "در دريون کوليو، سلينڊر بند ڪريو ۽ ماچس يا بجليءَ جو سوئچ هرگز نه هلايو"), loc("Light a match to check where the leak is", "ماچس جلا کر چیک کریں", "ماچس ٻاري چيڪ ڪريو"), loc("Turn on the exhaust fan switch immediately", "فوراً بجلی کا بٹن دبائیں", "فوري بجليءَ جو بٽڻ دٻايو"), loc("Any spark — even a light switch — can ignite gas.", "بجلی کے سوئچ کی چنگاری سے بھی آگ بھڑک سکتی ہے۔", "بجليءَ جي سوئچ جي چڻنگ سان به باهه لڳي سگهي ٿي."), loc("Ventilate immediately, shut off the valve, and avoid any spark.", "ہوا کا گزر بنائیں، سلنڈر بند کریں اور چنگاری سے بچیں۔", "هوا کوليو، سلينڊر بند ڪريو ۽ چڻنگ کان بچو.")),
                (loc("What is the emergency rescue helpline number across Punjab, KP, Sindh, and Balochistan?", "پاکستان کے بیشتر علاقوں میں ہنگامی ریسکیو ہیلپ لائن نمبر کیا ہے؟", "پاڪستان ۾ ايمرجنسي ريسڪيو هيلپ لائين نمبر ڪهڙو آهي؟"), loc("1122", "1122", "1122"), loc("999999", "999999", "999999"), loc("000", "000", "000"), loc("Rescue 1122 handles ambulance and fire emergencies.", "ریسکیو 1122 ایمبولینس اور آگ کی ایمرجنسی میں مدد کرتا ہے۔", "ريسڪيو 1122 ايمبولينس ۽ باهه جي ايمرجنسيءَ ۾ مدد ڪري ٿو."), loc("Call 1122 in medical, fire, road, or flood emergencies.", "ہنگامی صورتحال میں 1122 پر کال کریں۔", "ايمرجنسيءَ ۾ 1122 تي ڪال ڪريو.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Safe Emergency Action' vs 'Dangerous Mistake':", "'محفوظ عمل' اور 'خطرناک غلطی' الگ کریں:", "'محفوظ عمل' ۽ 'خطرناڪ غلطي' الڳ ڪريو:"),
                "b1": ("safe", loc("Safe Action", "محفوظ عمل", "محفوظ عمل")),
                "b2": ("danger", loc("Dangerous Mistake", "خطرناک غلطی", "خطرناڪ غلطي")),
                "cards": [
                    ("c1", loc("Cover pan fire with metal lid", "کڑاہی کی آگ پر دھاتی ڈھکن", "ڪڙاهيءَ تي ڌاتوءَ جو ڍڪ"), "safe"),
                    ("c2", loc("Move to high ground before flood", "سیلاب سے پہلے اونچی جگہ جانا", "ٻوڏ کان اڳ مٿانهين جاءِ تي وڃڻ"), "safe"),
                    ("c3", loc("Pour water on burning oil", "جلتے تیل پر پانی ڈالنا", "ٻرندڙ تيل تي پاڻي هارڻ"), "danger"),
                    ("c4", loc("Flip light switch during gas leak", "گیس لیک میں بجلی سوئچ چلانا", "گيس ليڪ ۾ سوئچ هلائڻ"), "danger"),
                ],
                "ok": loc("Metal lids and moving to high ground save lives; water on oil and sparks near gas cause explosions.", "دھاتی ڈھکن اور اونچی جگہ جان بچاتی ہیں؛ تیل پر پانی اور گیس میں چنگاری خطرناک۔", "ڌاتوءَ جو ڍڪ ۽ مٿانهين جاءِ جانيون بچائن ٿيون."),
            },
            "sources": ["NDMA Pakistan Multi-Hazard Preparedness Guidelines", "Rescue 1122 Public Safety Manual"],
        },
        {
            "id": "health.l2.firstaid.05", "subject": "health", "level": "L2", "order": 5, "prerequisites": ["health.l1.hazards.04"],
            "skills": ["health.first_aid_awareness"],
            "title": loc("First-Aid Awareness: What to Do First & Who to Call", "ابتدائی طبی امداد کی آگاہی: پہلا قدم اور کسے بلائیں", "ابتدائي طبي امداد جي آگاهي: پهريون قدم ۽ ڪنهن کي سڏجي"),
            "objective": loc("Know calm first steps for minor burns, bleeding cuts, fainting, and snakebite while calling professional help — NO medicine dosing.", "معمولی جلنے، خون بہنے، بے ہوشی اور سانپ کے کاٹنے پر محفوظ ابتدائی قدم اور پیشہ ور مدد بلانا — بغیر کسی دوا کی خوراک کے۔", "معمولي سڙڻ، رت وهڻ، بيهوشي ۽ نانگ جي چڪ تي محفوظ ابتدائي قدم ۽ پيشيور مدد سڏڻ."),
            "body": loc("First aid means keeping a person safe and preventing further harm until a doctor or Rescue 1122 arrives. For a minor burn: cool under clean running water for 10–20 minutes (never apply toothpaste, butter, or mud). For a bleeding cut: press firmly with a clean cloth. For a snakebite: keep the person completely calm and still and rush to a hospital with Anti-Snake Venom (never cut the wound or suck venom).", "ابتدائی طبی امداد کا مطلب ڈاکٹر یا 1122 کے پہنچنے تک مریض کو مزید نقصان سے بچانا ہے۔ معمولی جلنے پر ۱۰ سے ۲۰ منٹ صاف ٹھنڈے پانی کے نیچے رکھیں (ٹوتھ پیسٹ، مکھن یا مٹی ہرگز نہ لگائیں)۔ خون بہنے پر صاف کپڑے سے دبائیں۔ سانپ کاٹنے پر مریض کو بالکل پرسکون رکھ کر فوراً اسپتال لے جائیں (زخم پر کٹ نہ لگائیں)۔", "ابتدائي طبي امداد جو مطلب ڊاڪٽر يا 1122 اچڻ تائين مريض کي وڌيڪ نقصان کان بچائڻ آهي. معمولي سڙڻ تي ۱۰ کان ۲۰ منٽ صاف ٿڌو پاڻي هاريو (ٽوٿ پيسٽ يا مٽي نه لڳايو). رت وهڻ تي صاف ڪپڙي سان دٻايو. نانگ جي چڪ تي مريض کي سڪون ڏئي فوري اسپتال کڻي وڃو."),
            "visual": "🔥 Minor Burn → Cool Clean Water  |  🩸 Bleeding → Firm Clean Cloth  |  🐍 Snakebite → Stay Still + Hospital",
            "caption": loc("Never give food, water, or medicine to an unconscious person — call Rescue 1122 immediately.", "بے ہوش شخص کے منہ میں پانی، خوراک یا دوا ہرگز نہ ڈالیں — فوراً 1122 کو کال کریں۔", "بيهوش ماڻهوءَ جي وات ۾ پاڻي، خوراڪ يا دوا هرگز نه وجھو — فوري 1122 کي ڪال ڪريو."),
            "helpBox": HEALTH_HELP_BOX,
            "worked": {
                "title": loc("Worked Example: Hot Tea Spilled on a Child's Hand", "مثال: بچے کے ہاتھ پر گرم چائے گر جانا", "مثال: ٻار جي هٿ تي گرم چانهه ڪرڻ"),
                "steps": [
                    {"prompt": loc("Cool immediately under clean cool (not icy) water", "فوراً صاف ٹھنڈے (برف نہیں) پانی کے نیچے رکھیں", "فوري صاف ٿڌي پاڻيءَ هيٺ رکو"), "calculationOrNote": loc("Hold for 10–20 minutes to stop heat damage. Do NOT apply toothpaste or ghee.", "۱۰ سے ۲۰ منٹ تک رکھیں؛ ٹوتھ پیسٹ یا گھی ہرگز نہ لگائیں۔", "۱۰ کان ۲۰ منٽ رکو؛ ٽوٿ پيسٽ يا گيهه نه لڳايو."), "result": loc("Pain and tissue damage reduced", "جلن اور نقصان میں کمی", "سڙڻ جو نقصان گهٽيو")},
                    {"prompt": loc("Check if blistered, large, or on face/hands", "اگر چھالہ بڑا ہو یا چہرے/ہاتھ پر ہو", "جيڪڏهن ڦوڪڻو وڏو هجي يا چهري/هٿ تي هجي"), "calculationOrNote": loc("Cover loosely with clean cloth and visit a clinic/doctor.", "صاف کپڑے سے ہلکا ڈھانپ کر ڈاکٹر کے پاس لے جائیں۔", "صاف ڪپڙي سان ڍڪي ڊاڪٽر وٽ وٺي وڃو."), "result": loc("Safe medical follow-up", "محفوظ طبی معائنہ", "محفوظ طبي معائنو")},
                ],
            },
            "questions": [
                (loc("What is the right first step for a minor kitchen burn?", "باورچی خانے میں معمولی جلنے پر درست پہلا قدم کیا ہے؟", "رڌڻي ۾ معمولي سڙڻ تي صحيح پهريون قدم ڇا آهي؟"), loc("Cool the burn under clean running water for 10–20 minutes", "۱۰ سے ۲۰ منٹ صاف بہتے ٹھنڈے پانی کے نیچے رکھیں", "۱۰ کان ۲۰ منٽ صاف وهندڙ ٿڌي پاڻيءَ هيٺ رکو"), loc("Rub toothpaste or butter on it", "ٹوتھ پیسٹ یا مکھن لگائیں", "ٽوٿ پيسٽ يا مکڻ لڳايو"), loc("Put mud on the skin", "مٹی لگائیں", "مٽي لڳايو"), loc("Toothpaste traps heat and causes infection.", "ٹوتھ پیسٹ گرمی روک کر انفیکشن پھیلاتا ہے۔", "ٽوٿ پيسٽ گرمي روڪي انفيڪشن پکيڙي ٿو."), loc("Clean cool running water safely removes heat from burned skin.", "صاف ٹھنڈا پانی جلنے کی شدت کم کرتا ہے۔", "صاف ٿڌو پاڻي سڙڻ جو نقصان گهٽائي ٿو.")),
                (loc("How should you respond to a bleeding cut while arranging clinic care?", "کلینک جانے سے پہلے بہتے خون کو کیسے روکیں؟", "ڪلينڪ وڃڻ کان اڳ وهندڙ رت کي ڪيئن روڪجي؟"), loc("Apply firm, steady pressure with a clean cloth or bandage", "صاف کپڑے یا پٹی سے مضبوطی سے دبائے رکھیں", "صاف ڪپڙي يا پٽيءَ سان مضبوطيءَ سان دٻائي رکو"), loc("Pack dirt into the cut", "زخم میں مٹی بھریں", "زخم ۾ مٽي ڀريو"), loc("Ignore heavy bleeding", "بہتے خون کو نظر انداز کریں", "رت وهڻ نظر انداز ڪريو"), loc("Direct pressure slows bleeding safely.", "سیدھا دباؤ خون روکنے میں مدد دیتا ہے۔", "سڌو دٻاءُ رت روڪڻ ۾ مدد ڪري ٿو."), loc("Clean direct pressure controls bleeding until medical care.", "صاف کپڑے کا دباؤ خون روکنے کا محفوظ طریقہ ہے۔", "صاف ڪپڙي جو دٻاءُ محفوظ طريقو آهي.")),
                (loc("If someone is bitten by a snake, what is the SAFEST action?", "اگر کسی کو سانپ کاٹ لے تو محفوظ ترین عمل کیا ہے؟", "جيڪڏهن ڪنهن کي نانگ چڪ هڻي ته محفوظ ترين عمل ڇا آهي؟"), loc("Keep the person calm and still and take them immediately to a hospital with Anti-Snake Venom", "مریض کو پرسکون اور ساکت رکھیں اور فوراً اینٹی وینم والے اسپتال لے جائیں", "مريض کي سڪون سان رکو ۽ فوري اسپتال کڻي وڃو"), loc("Cut the wound with a blade and suck venom", "بلیڈ سے کاٹ کر زہر چوسیں", "بليڊ سان ڪٽي زهر چوسيو"), loc("Make the person run fast", "مریض کو تیز دوڑائیں", "مريض کي تيز ڊوڙايو"), loc("Movement speeds venom spread; cutting causes infection and bleeding.", "حرکت سے زہر تیزی سے پھیلتا ہے۔", "چُرپر سان زهر تيزيءَ سان پکڙجي ٿو."), loc("Immobilise the limb gently and rush to a hospital stocking Anti-Snake Venom.", "پرسکون رکھ کر فوراً اسپتال پہنچنا جان بچاتا ہے۔", "سڪون سان فوري اسپتال پهچڻ جان بچائي ٿو.")),
                (loc("What should you NEVER do if a person is unconscious or having a seizure?", "اگر کوئی شخص بے ہوش ہو یا جھٹکے آ رہے ہوں تو کیا ہرگز نہیں کرنا چاہیے؟", "جيڪڏهن ڪو بيهوش هجي يا جهٽڪا اچي رهيا هجن ته ڇا هرگز نه ڪجي؟"), loc("Never put water, spoons, fingers, or medicine into their mouth", "منہ میں پانی، چمچ، انگلی یا دوا ہرگز نہ ڈالیں", "وات ۾ پاڻي، چمچو، آڱر يا دوا هرگز نه وجھو"), loc("Clear sharp objects away", "نوکیلی چیزیں ہٹائیں", "تيز شيون پري ڪريو"), loc("Call Rescue 1122", "ریسکیو 1122 کو کال کریں", "ريسڪيو 1122 کي ڪال ڪريو"), loc("Anything in the mouth can cause choking.", "منہ میں کچھ ڈالنے سے سانس بند ہو سکتا ہے۔", "وات ۾ ڪجهه وجهڻ سان ساهه بند ٿي سگهي ٿو."), loc("Keep the airway clear, turn onto side if breathing, and call 1122.", "منہ میں کچھ نہ ڈالیں اور فوراً 1122 بلائیں۔", "وات ۾ ڪجهه نه وجھو ۽ فوري 1122 سڏيو.")),
                (loc("What is the main goal of first aid?", "ابتدائی طبی امداد کا اصل مقصد کیا ہے؟", "ابتدائي طبي امداد جو اصل مقصد ڇا آهي؟"), loc("Keep the person safe and prevent worsening until trained medical help arrives", "مستند طبی مدد پہنچنے تک مریض کو محفوظ رکھنا اور حالت بگڑنے سے بچانا", "طبي مدد پهچڻ تائين مريض کي محفوظ رکڻ ۽ حالت بگڙڻ کان بچائڻ"), loc("Replace hospitals completely", "اسپتال کی ضرورت ختم کرنا", "اسپتال جي ضرورت ختم ڪرڻ"), loc("Prescribe strong medicines", "تیز دوائیاں تجویز کرنا", "تيز دوائون تجويز ڪرڻ"), loc("First aid bridges the time until a doctor or ambulance takes over.", "یہ ڈاکٹر کے آنے تک فوری تحفظ ہے۔", "هي ڊاڪٽر اچڻ تائين فوري تحفظ آهي."), loc("First aid stabilises the person safely while professional help is called.", "ابتدائی امداد پیشہ ور مدد آنے تک تحفظ دیتی ہے۔", "ابتدائي امداد پيشيور مدد اچڻ تائين تحفظ ڏئي ٿي.")),
                (loc("Before helping at a road crash or electrical incident, what must you check first?", "سڑک حادثے یا بجلی کے واقعے میں مدد کرنے سے پہلے سب سے پہلے کیا دیکھنا چاہیے؟", "روڊ حادثي يا بجليءَ جي واقعي ۾ مدد کان اڳ سڀ کان پهرين ڇا ڏسجي؟"), loc("Check that the scene is safe (no oncoming traffic or live wires)", "یقینی بنائیں کہ جگہ محفوظ ہے (ٹریفک یا ننگی بجلی تار نہ ہو)", "پڪ ڪريو ته جاءِ محفوظ آهي (ٽريفڪ يا ننگي تار نه هجي)"), loc("Touch fallen wires right away", "گری ہوئی تار فوراً پکڑ لیں", "ڪريل تار فوري پڪڙيو"), loc("Stand in fast traffic", "تیز ٹریفک کے بیچ کھڑے ہوں", "تيز ٽريفڪ ۾ بيهو"), loc("You cannot help if you also become injured.", "اگر آپ خود زخمی ہو گئے تو مدد نہیں کر سکیں گے۔", "جي اوهان پاڻ زخمي ٿيا ته مدد نه ڪري سگهندا."), loc("Scene safety always comes first in first aid.", "سب سے پہلے اپنی اور مریض کی حفاظت یقینی بنائیں۔", "سڀ کان اڳ پنهنجي ۽ مريض جي حفاظت پڪي ڪريو.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Safe First-Aid Step' vs 'Harmful Myth':", "'محفوظ ابتدائی امداد' اور 'نقصان دہ غلط فہمی' الگ کریں:", "'محفوظ ابتدائي امداد' ۽ 'نقصانڪار غلط فهمي' الڳ ڪريو:"),
                "b1": ("safe", loc("Safe First Aid", "محفوظ امداد", "محفوظ امداد")),
                "b2": ("myth", loc("Harmful Myth", "نقصان دہ غلط فہمی", "نقصانڪار غلط فهمي")),
                "cards": [
                    ("c1", loc("Cool minor burn with clean water", "معمولی جلنے پر صاف ٹھنڈا پانی", "معمولي سڙڻ تي صاف ٿڌو پاڻي"), "safe"),
                    ("c2", loc("Firm clean cloth on bleeding cut", "خون پر صاف کپڑے کا دباؤ", "رت تي صاف ڪپڙي جو دٻاءُ"), "safe"),
                    ("c3", loc("Rubbing toothpaste on a burn", "جلے پر ٹوتھ پیسٹ لگانا", "سڙيل تي ٽوٿ پيسٽ لڳائڻ"), "myth"),
                    ("c4", loc("Cutting a snakebite with a blade", "سانپ کے کاٹے پر بلیڈ سے کٹ", "نانگ جي چڪ تي بليڊ هڻڻ"), "myth"),
                ],
                "ok": loc("Clean water for minor burns and firm pressure for bleeding are safe; toothpaste on burns and cutting snakebites cause harm.", "صاف پانی اور دباؤ محفوظ ہیں؛ ٹوتھ پیسٹ اور بلیڈ سے کٹ نقصان دہ۔", "صاف پاڻي ۽ دٻاءُ محفوظ آهن؛ ٽوٿ پيسٽ ۽ بليڊ نقصانڪار."),
            },
            "sources": ["Pakistan Red Crescent Society (PRCS) First Aid Basics", "WHO Snakebite & Burn First Aid Guidance", "Rescue 1122"],
        },
        {
            "id": "health.l2.clinic.06", "subject": "health", "level": "L2", "order": 6, "prerequisites": ["health.l1.handwashing.01"],
            "skills": ["health.when_to_visit_clinic"],
            "title": loc("Recognising Danger Signs: When to Go to a Clinic", "خطرے کی علامات پہچاننا: کلینک یا اسپتال کب جائیں", "خطري جون نشانيون سڃاڻڻ: ڪلينڪ يا اسپتال ڪڏهن وڃجي"),
            "objective": loc("Identify red-flag danger signs in children and adults that require prompt clinic or hospital care.", "بچوں اور بڑوں میں خطرے کی وہ علامات پہچاننا جن پر فوری کلینک یا اسپتال جانا لازمی ہے۔", "ٻارن ۽ وڏن ۾ خطري جون اهي نشانيون سڃاڻڻ جن تي فوري ڪلينڪ يا اسپتال وڃڻ لازمي آهي."),
            "body": loc("Waiting too long when warning signs appear puts lives at risk. Go immediately to a Basic Health Unit (BHU), Rural Health Center (RHC), or DHQ Emergency if you see: fast or struggling breathing, chest pain, very high fever, convulsions/fits, inability to drink or keep fluids down, sunken eyes/dry mouth (severe dehydration), severe bleeding, or confusion/unconsciousness.", "خطرے کی علامات پر تاخیر جان لیوا ہو سکتی ہے۔ ان علامات پر فوراً بنیادی مرکز صحت (BHU)، RHC یا DHQ ایمرجنسی جائیں: سانس میں دشواری یا تیز سانس، سینے میں درد، بہت تیز بخار، جھٹکے، پانی نہ پی سکنا، شدید پانی کی کمی، زیادہ خون بہنا یا بے ہوشی۔", "خطري جي نشانين تي دير جان ليوا ٿي سگهي ٿي. تيز يا ڏکيو ساهه، سيني جو سور، تيز بخار، جهٽڪا، پاڻي نه پي سگهڻ، سخت رت وهڻ يا بيهوشيءَ تي فوري اسپتال وڃو."),
            "visual": "🚨 Red Flags: Trouble Breathing · Chest Pain · Fits · Cannot Drink · Heavy Bleeding → Go to BHU/RHC/1122 NOW",
            "caption": loc("Bring any previous prescription slips or vaccination cards when visiting the clinic.", "کلینک جاتے وقت پرانی پرچیاں یا ویکسینیشن کارڈ ساتھ لے جائیں۔", "ڪلينڪ ويندي پراڻيون پرچيون يا ويڪسينيشن ڪارڊ گڏ کڻي وڃو."),
            "helpBox": HEALTH_HELP_BOX,
            "worked": {
                "title": loc("Worked Example: Child With Fast Breathing and Fever", "مثال: بخار اور تیز سانس والا بچہ", "مثال: بخار ۽ تيز ساهه وارو ٻار"),
                "steps": [
                    {"prompt": loc("Spot the red flag", "خطرے کی علامت پہچانیں", "خطري جي نشاني سڃاڻو"), "calculationOrNote": loc("Fast, difficult breathing with chest indrawing is an urgent danger sign.", "تیز سانس اور پسلیوں کا چلنا فوری خطرے کی علامت ہے۔", "تيز ساهه ۽ پاسرين جو هلڻ فوري خطري جي نشاني آهي."), "result": loc("Needs immediate clinic exam", "فوری طبی معائنہ لازم", "فوري طبي معائنو لازمي")},
                    {"prompt": loc("Action to take", "کیا قدم اٹھائیں", "ڪهڙو قدم کڻجي"), "calculationOrNote": loc("Go straight to the nearest RHC/DHQ hospital — do not wait overnight.", "رات گزرنے کا انتظار نہ کریں، فوراً اسپتال لے جائیں۔", "رات گذرڻ جو انتظار نه ڪريو، فوري اسپتال وٺي وڃو."), "result": loc("Timely life-saving care", "بروقت علاج", "بروقت علاج")},
                ],
            },
            "questions": [
                (loc("Which symptom in a young child is an URGENT reason to go to a clinic immediately?", "چھوٹے بچے میں کون سی علامت فوری اسپتال لے جانے کی وجہ ہے؟", "ننڍڙي ٻار ۾ ڪهڙي نشاني فوري اسپتال کڻي وڃڻ جو سبب آهي؟"), loc("Fast or struggling breathing, inability to drink, or convulsions", "تیز یا مشکل سانس، پانی نہ پی سکنا یا جھٹکے", "تيز يا ڏکيو ساهه، پاڻي نه پي سگهڻ يا جهٽڪا"), loc("Playing happily outdoors", "خوشی سے کھیلنا", "خوشيءَ سان کيڏڻ"), loc("Asking for food", "کھانا مانگنا", "کاڌو گهرڻ"), loc("Difficulty breathing and fits are classic IMCI danger signs.", "سانس کی دشواری اور جھٹکے خطرے کی بڑی علامات ہیں۔", "ساهه جي تڪليف ۽ جهٽڪا خطري جون وڏيون نشانيون آهن."), loc("Seek immediate medical care for breathing trouble, inability to drink, or fits.", "ان علامات پر فوراً اسپتال جائیں۔", "انهن نشانين تي فوري اسپتال وڃو.")),
                (loc("An adult complains of heavy chest pain and sweating. What should you do?", "اگر کسی بڑے کو سینے میں شدید درد اور پسینہ آ رہا ہو تو کیا کریں؟", "جيڪڏهن ڪنهن وڏي کي سيني ۾ سخت سور ۽ پگهر اچي ته ڇا ڪجي؟"), loc("Keep them seated calmly and call Rescue 1122 / go to emergency immediately", "مریض کو پرسکون بٹھائیں اور فوراً 1122 یا ایمرجنسی لے جائیں", "مريض کي ويهاري فوري 1122 يا ايمرجنسي وٺي وڃو"), loc("Ask them to run outside", "باہر دوڑنے کو کہیں", "ٻاهر ڊوڙڻ لاءِ چئو"), loc("Wait two days", "دو دن انتظار کریں", "ٻه ڏينهن انتظار ڪريو"), loc("Chest pain can signal a heart emergency.", "سینے کا درد دل کی ایمرجنسی ہو سکتی ہے۔", "سيني جو سور دل جي ايمرجنسي ٿي سگهي ٿو."), loc("Chest pain requires urgent emergency evaluation.", "سینے کے شدید درد میں فوری ایمرجنسی مدد لیں۔", "سيني جي سخت سور ۾ فوري ايمرجنسي مدد وٺو.")),
                (loc("Why is it unsafe to buy leftover or unprescribed antibiotics from an unqualified seller?", "بغیر ڈاکٹر کے نسخے کے اینٹی بائیوٹک لینا کیوں غیر محفوظ ہے؟", "بنا ڊاڪٽر جي نسخي جي اينٽي بايوٽڪ وٺڻ ڇو غير محفوظ آهي؟"), loc("Wrong medicine or wrong dose can harm the patient and cause antibiotic resistance", "غلط دوا یا غلط مقدار نقصان دہ ہے اور جراثیم کو دوا کے خلاف مضبوط بناتی ہے", "غلط دوا يا مقدار نقصانڪار آهي ۽ مزاحمت پيدا ڪري ٿي"), loc("All medicines cure every illness", "ہر دوا ہر بیماری کا علاج ہے", "هر دوا هر بيماريءَ جو علاج آهي"), loc("Doctors never examine patients", "ڈاکٹر معائنہ نہیں کرتے", "ڊاڪٽر معائنو نٿا ڪن"), loc("Only a qualified clinician can diagnose and prescribe.", "صرف مستند ڈاکٹر ہی تشخیص اور دوا تجویز کر سکتا ہے۔", "رڳو مستند ڊاڪٽر ئي تشخيص ۽ دوا تجويز ڪري سگهي ٿو."), loc("Always visit a qualified doctor or BHU/RHC for diagnosis and prescriptions.", "تشخیص اور دوا کے لیے ہمیشہ مستند ڈاکٹر یا BHU جائیں۔", "تشخيص ۽ دوا لاءِ هميشه مستند ڊاڪٽر وٽ وڃو.")),
                (loc("What helpful items should you bring along to a clinic visit?", "کلینک جاتے وقت کون سی مفید چیزیں ساتھ لے جانی چاہئیں؟", "ڪلينڪ ويندي ڪهڙيون مفيد شيون گڏ کڻي وڃڻ گهرجن؟"), loc("Previous medical slips, vaccination card, and any current medicine packets", "پرانی طبی پرچیاں، ویکسینیشن کارڈ اور موجودہ ادویات کے ڈبے", "پراڻيون پرچيون، ويڪسينيشن ڪارڊ ۽ موجوده دوائن جا دٻا"), loc("Nothing at all", "کچھ نہیں", "ڪجهه نه"), loc("Heavy farm tools", "بھاری زرعی اوزار", "ڳرا زرعي اوزار"), loc("Seeing past records helps doctors treat safely.", "پرانا ریکارڈ ڈاکٹر کو بہتر علاج میں مدد دیتا ہے۔", "پراڻو رڪارڊ ڊاڪٽر کي بهتر علاج ۾ مدد ڏئي ٿو."), loc("Bringing health cards and medicine packets helps clinicians give safer care.", "ریکارڈ ساتھ لے جانے سے علاج بہتر اور محفوظ ہوتا ہے۔", "رڪارڊ گڏ کڻڻ سان علاج محفوظ ٿئي ٿو.")),
                (loc("What does 'BHU' stand for in Pakistan's public health system?", "پاکستان کے صحت کے نظام میں 'BHU' سے کیا مراد ہے؟", "پاڪستان جي صحت واري نظام ۾ 'BHU' مان ڇا مراد آهي؟"), loc("Basic Health Unit", "بنیادی مرکز صحت (Basic Health Unit)", "بنيادي صحت مرڪز (Basic Health Unit)"), loc("Bus Highway Union", "بس ہائی وے یونین", "بس هاءِ وي يونين"), loc("Bank Housing Unit", "بینک ہاؤسنگ یونٹ", "بئنڪ هائوسنگ يونٽ"), loc("BHUs serve union councils across Pakistan.", "ہر یونین کونسل کی سطح پر بنیادی مرکز صحت ہوتا ہے۔", "هر يونين ڪائونسل سطح تي بنيادي صحت مرڪز هوندو آهي."), loc("Basic Health Units provide primary public healthcare in rural union councils.", "بنیادی مرکز صحت دیہی علاقوں میں بنیادی طبی سہولت فراہم کرتا ہے۔", "بنيادي صحت مرڪز ڳوٺاڻن علائقن ۾ بنيادي علاج ڏئي ٿو.")),
                (loc("If a fever lasts more than 2–3 days or comes with shivering, rash, or stiff neck, what should you do?", "اگر بخار ۲ سے ۳ دن سے زیادہ رہے یا کپکپی، دانے یا گردن میں اکڑاؤ ہو تو کیا کریں؟", "جيڪڏهن بخار ۲–۳ ڏينهن کان وڌيڪ رهي يا ڏڪڻي يا داڻا هجن ته ڇا ڪجي؟"), loc("Visit a clinic or doctor promptly for proper testing", "درست جانچ کے لیے فوراً کلینک یا ڈاکٹر سے رجوع کریں", "صحيح جاچ لاءِ فوري ڪلينڪ يا ڊاڪٽر وٽ وڃو"), loc("Ignore it for two weeks", "دو ہفتے نظر انداز کریں", "ٻه هفتا نظر انداز ڪريو"), loc("Hide it from family", "گھر والوں سے چھپائیں", "گهر وارن کان لڪايو"), loc("Malaria, dengue, typhoid, and other fevers require proper testing.", "ملیریا، ڈینگی یا ٹائیفائیڈ کی تشخیص ٹیسٹ سے ہوتی ہے۔", "مليريا، ڊينگي يا ٽائيفائيڊ جي سڃاڻپ ٽيسٽ سان ٿئي ٿي."), loc("Persistent or severe fevers need clinical assessment and testing.", "مسلسل یا تیز بخار میں فوری کلینک سے رجوع کریں۔", "لڳاتار بخار ۾ فوري ڪلينڪ وڃو.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Go to Clinic / 1122 Immediately' vs 'Good Clinic Preparation':", "'فوراً اسپتال / 1122 جائیں' اور 'کلینک کی تیاری' الگ کریں:", "'فوري اسپتال / 1122 وڃو' ۽ 'ڪلينڪ جي تياري' الڳ ڪريو:"),
                "b1": ("urgent", loc("Urgent Red Flag", "فوری خطرہ", "فوري خطرو")),
                "b2": ("prep", loc("Clinic Preparation", "کلینک کی تیاری", "ڪلينڪ جي تياري")),
                "cards": [
                    ("c1", loc("Chest pain or trouble breathing", "سینے میں درد یا سانس رکنا", "سيني جو سور يا ساهه جي تڪليف"), "urgent"),
                    ("c2", loc("Convulsions or cannot drink", "جھٹکے یا پانی نہ پی سکنا", "جهٽڪا يا پاڻي نه پي سگهڻ"), "urgent"),
                    ("c3", loc("Bring child's vaccination card", "بچے کا ویکسینیشن کارڈ ساتھ رکھنا", "ٻار جو ويڪسينيشن ڪارڊ کڻڻ"), "prep"),
                    ("c4", loc("Note when symptoms started", "علامات شروع ہونے کا وقت یاد رکھنا", "نشانين شروع ٿيڻ جو وقت ياد رکڻ"), "prep"),
                ],
                "ok": loc("Red-flag symptoms require immediate care; health cards and symptom notes help the doctor.", "خطرے کی علامات پر فوری علاج لیں؛ کارڈ اور تفصیل ڈاکٹر کی مدد کرتے ہیں۔", "خطري جي نشانين تي فوري علاج وٺو؛ ڪارڊ ڊاڪٽر جي مدد ڪن ٿا."),
            },
            "sources": ["WHO IMCI Danger Signs", "Ministry of National Health Services (MoNHSRC) Pakistan"],
        },
        {
            "id": "health.l2.maternal.07", "subject": "health", "level": "L2", "order": 7, "prerequisites": ["health.l2.clinic.06"],
            "skills": ["health.maternal_child"],
            "title": loc("Mother & Child Health Awareness", "ماں اور بچے کی صحت کی آگاہی", "ماءُ ۽ ٻار جي صحت جي آگاهي"),
            "objective": loc("Understand routine antenatal checkups, skilled birth attendance, early breastfeeding, and EPI routine vaccination awareness.", "حمل کے دوران باقاعدہ معائنے، تربیت یافتہ دائی/ڈاکٹر کے پاس زچگی، ماں کے دودھ اور حفاظتی ٹیکوں (EPI) کی اہمیت سمجھنا۔", "حمل دوران باقاعدي معائني، تربيت يافته عملي وٽ ڄم، ماءُ جي کير ۽ حفاظتي ٽڪن (EPI) جي اهميت سمجهڻ."),
            "body": loc("Healthy mothers build healthy families. During pregnancy, regular antenatal checkups with a doctor, midwife, or Lady Health Worker (LHW) catch risks early, along with good nutrition and rest. Giving birth with a skilled birth attendant at a clinic/hospital reduces danger for mother and baby. After birth, UNICEF and WHO recommend starting breastfeeding early and completing Pakistan's free EPI childhood vaccination schedule at your nearest health center.", "صحت مند ماں صحت مند خاندان کی بنیاد ہے۔ حمل کے دوران ڈاکٹر، مڈوائف یا لیڈی ہیلتھ ورکر سے باقاعدہ معائنہ، متوازن خوراک اور آرام ضروری ہے۔ تربیت یافتہ طبی عملے کی نگرانی میں زچگی ماں اور بچے دونوں کو محفوظ رکھتی ہے۔ پیدائش کے بعد ماں کا دودھ اور قریبی مرکز صحت سے مفت حفاظتی ٹیکوں (EPI) کا کورس مکمل کروانا بچے کو خطرناک بیماریوں سے بچاتا ہے۔", "صحت مند ماءُ صحت مند خاندان جو بنياد آهي. حمل دوران ڊاڪٽر يا ليڊي هيلٿ ورڪر کان باقاعدي معائنو، سٺي خوراڪ ۽ آرام ضروري آهي. تربيت يافته عملي وٽ ڄم ماءُ ۽ ٻار کي محفوظ رکي ٿو. ڄمڻ کان پوءِ ماءُ جو کير ۽ مفت حفاظتي ٽڪا (EPI) ٻار کي بيمارين کان بچائين ٿا."),
            "visual": "🩺 Regular Antenatal Visits → 🏥 Skilled Birth Attendant → 🤱 Early Breastfeeding → 💉 Free EPI Vaccines",
            "caption": loc("Warning signs during pregnancy (bleeding, severe headache, swelling, blurred vision, high fever) require immediate hospital care.", "حمل کے دوران خون بہنا، شدید سر درد، سوجن، دھندلا نظر آنا یا تیز بخار خطرے کی علامات ہیں — فوراً اسپتال جائیں۔", "حمل دوران رت وهڻ، سخت مٿي جو سور، سوڄ يا تيز بخار خطري جون نشانيون آهن — فوري اسپتال وڃو."),
            "helpBox": HEALTH_HELP_BOX,
            "worked": {
                "title": loc("Worked Example: Using the Free EPI Vaccination Card", "مثال: مفت حفاظتی ٹیکوں (EPI) کا کارڈ استعمال کرنا", "مثال: مفت حفاظتي ٽڪن (EPI) جو ڪارڊ استعمال ڪرڻ"),
                "steps": [
                    {"prompt": loc("Keep the child's EPI card in a safe plastic sleeve", "بچے کا حفاظتی ٹیکوں کا کارڈ محفوظ لفافے میں رکھیں", "ٻار جو حفاظتي ٽڪن جو ڪارڊ محفوظ رکو"), "calculationOrNote": loc("Check the next visit date written by the vaccinator or LHW.", "اگلی تاریخ پر قریبی مرکز صحت یا ویکسینیٹر کے پاس جائیں۔", "ايندڙ تاريخ تي ويجھي صحت مرڪز وڃو."), "result": loc("No missed vaccine doses", "کوئی ٹیکہ رہ نہیں جاتا", "ڪو ٽڪو رهجي نٿو وڃي")},
                    {"prompt": loc("Why are EPI vaccines important?", "حفاظتی ٹیکے کیوں ضروری ہیں؟", "حفاظتي ٽڪا ڇو ضروري آهن؟"), "calculationOrNote": loc("They protect children free of cost against polio, measles, tetanus, and other serious diseases.", "یہ پولیو، خسرہ، تشنج اور دیگر خطرناک بیماریوں سے مفت تحفظ دیتے ہیں۔", "اهي پوليو، ارڙي ۽ ٻين خطرناڪ بيمارين کان مفت تحفظ ڏين ٿا."), "result": loc("Stronger childhood protection", "بچے کا مضبوط تحفظ", "ٻار جو مضبوط تحفظ")},
                ],
            },
            "questions": [
                (loc("Why are regular antenatal checkups during pregnancy important?", "حمل کے دوران باقاعدہ طبی معائنہ کیوں ضروری ہے؟", "حمل دوران باقاعدي طبي معائنو ڇو ضروري آهي؟"), loc("They monitor blood pressure, nutrition, and baby's health to catch risks early", "بلڈ پریشر، خوراک اور بچے کی صحت جانچ کر خطرات کا بروقت پتہ چلتا ہے", "بلڊ پريشر، خوراڪ ۽ ٻار جي صحت چيڪ ڪري خطرن جي بروقت خبر پوي ٿي"), loc("They are only needed after birth", "صرف پیدائش کے بعد ضروری ہیں", "رڳو ڄمڻ کان پوءِ ضروري آهن"), loc("Checkups are unnecessary", "معائنہ غیر ضروری ہے", "معائنو غير ضروري آهي"), loc("Early checks prevent serious complications.", "بروقت معائنہ پیچیدگیوں سے بچاتا ہے۔", "بروقت معائنو پيچيدگين کان بچائي ٿو."), loc("Regular antenatal visits protect both mother and baby.", "باقاعدہ معائنہ ماں اور بچے دونوں کی حفاظت کرتا ہے۔", "باقاعدي معائنو ماءُ ۽ ٻار ٻنهي جي حفاظت ڪري ٿو.")),
                (loc("Who should attend a delivery to make childbirth as safe as possible?", "زچگی کو محفوظ بنانے کے لیے کس کی نگرانی ہونی چاہیے؟", "ڄم کي محفوظ بڻائڻ لاءِ ڪنهن جي نگراني هئڻ گهرجي؟"), loc("A skilled birth attendant (doctor, qualified midwife, or LHV) at a clean facility", "تربیت یافتہ طبی عملہ (ڈاکٹر، مڈوائف یا ایل ایچ وی)", "تربيت يافته طبي عملو (ڊاڪٽر، مڊوائيف يا ايل ايڇ وي)"), loc("An untrained person with unwashed tools", "غیر تربیت یافتہ شخص", "غير تربيت يافته ماڻهو"), loc("No one at all", "کوئی نہیں", "ڪو به نه"), loc("Skilled attendants handle emergencies cleanly and safely.", "تربیت یافتہ عملہ صفائی اور ہنگامی حالت سنبھال سکتا ہے۔", "تربيت يافته عملو صفائي ۽ ايمرجنسي سنڀالي سگهي ٿو."), loc("Skilled birth attendance greatly reduces maternal and newborn risk.", "تربیت یافتہ عملے کی نگرانی ماں اور بچے کی جان بچاتی ہے۔", "تربيت يافته عملي جي نگراني جانيون بچائي ٿي.")),
                (loc("Which symptom during pregnancy requires going to a hospital IMMEDIATELY?", "حمل کے دوران کون سی علامت پر فوراً اسپتال جانا لازمی ہے؟", "حمل دوران ڪهڙي نشانيءَ تي فوري اسپتال وڃڻ لازمي آهي؟"), loc("Bleeding, severe headache with blurred vision, high fever, or sudden swelling", "خون بہنا، شدید سر درد اور دھندلا پن، تیز بخار یا اچانک سوجن", "رت وهڻ، سخت مٿي جو سور، تيز بخار يا اوچتي سوڄ"), loc("Taking a short afternoon rest", "دوپہر کو تھوڑا آرام کرنا", "منجهند جو آرام ڪرڻ"), loc("Drinking clean water", "صاف پانی پینا", "صاف پاڻي پيئڻ"), loc("These are pregnancy danger signs.", "یہ حمل کے دوران خطرے کی علامات ہیں۔", "اهي حمل دوران خطري جون نشانيون آهن."), loc("Never wait if pregnancy danger signs appear — go to a hospital right away.", "ان علامات پر فوراً اسپتال جائیں۔", "انهن نشانين تي فوري اسپتال وڃو.")),
                (loc("What does Pakistan's free EPI programme provide for children?", "پاکستان کا مفت ای پی آئی (EPI) پروگرام بچوں کو کیا فراہم کرتا ہے؟", "پاڪستان جو مفت اي پي آءِ (EPI) پروگرام ٻارن کي ڇا فراهم ڪري ٿو؟"), loc("Free routine vaccinations against major preventable childhood diseases", "بچپن کی خطرناک بیماریوں سے بچاؤ کے مفت حفاظتی ٹیکے", "ٻارپڻ جي خطرناڪ بيمارين کان بچاءُ جا مفت حفاظتي ٽڪا"), loc("School textbooks", "اسکول کی کتابیں", "اسڪول جا ڪتاب"), loc("Farm seeds", "زرعی بیج", "زرعي ٻج"), loc("EPI stands for Expanded Programme on Immunization.", "EPI حفاظتی ٹیکوں کا سرکاری پروگرام ہے۔", "EPI حفاظتي ٽڪن جو سرڪاري پروگرام آهي."), loc("EPI provides free life-saving vaccines at public health centers.", "EPI سرکاری مراکز میں مفت حفاظتی ٹیکے لگاتا ہے۔", "EPI سرڪاري مرڪزن ۾ مفت ٽڪا لڳائي ٿو.")),
                (loc("What does WHO/UNICEF recommend for feeding a newborn in the first 6 months?", "ڈبلیو ایچ او اور یونیسیف پہلے ۶ ماہ میں نومولود کی خوراک کے لیے کیا تجویز کرتے ہیں؟", "ڊبليو ايڇ او ۽ يونيسيف پهرين ۶ مهينن ۾ نئين ڄاول ٻار لاءِ ڇا تجويز ڪن ٿا؟"), loc("Exclusive breastfeeding (unless a qualified doctor advises otherwise)", "صرف ماں کا دودھ (سوائے اس کے کہ مستند ڈاکٹر کچھ اور تجویز کرے)", "رڳو ماءُ جو کير (سواءِ ان جي ته مستند ڊاڪٽر ڪجهه ٻيو چوي)"), loc("Sugary tea", "میٹھی چائے", "مٺي چانهه"), loc("Spicy adult food", "مصالحے دار کھانا", "مصالحيدار کاڌو"), loc("Breastmilk provides clean hydration and antibodies.", "ماں کا دودھ بچے کو مکمل غذائیت اور تحفظ دیتا ہے۔", "ماءُ جو کير ٻار کي مڪمل غذائيت ۽ تحفظ ڏئي ٿو."), loc("Exclusive breastfeeding for 6 months protects infants from infection and malnutrition.", "پہلے ۶ ماہ صرف ماں کا دودھ بچے کے لیے بہترین ہے۔", "پهرين ۶ مهينن ۾ رڳو ماءُ جو کير بهترين آهي.")),
                (loc("Who visits rural households in Pakistan to support mothers with health awareness and referrals?", "پاکستان کے دیہی علاقوں میں کون ماؤں کی صحت کی آگاہی اور رہنمائی کے لیے گھروں کا دورہ کرتی ہیں؟", "پاڪستان جي ڳوٺاڻن علائقن ۾ ڪير مائرن جي صحت جي آگاهي لاءِ گهرن جو دورو ڪن ٿيون؟"), loc("Lady Health Workers (LHWs)", "لیڈی ہیلتھ ورکرز (LHWs)", "ليڊي هيلٿ ورڪرز (LHWs)"), loc("Shopkeepers", "دکاندار", "دڪاندار"), loc("Bus drivers", "بس ڈرائیور", "بس ڊرائيور"), loc("LHWs connect families with BHUs and vaccinators.", "لیڈی ہیلتھ ورکرز خاندانوں کو بنیادی مراکز صحت سے جوڑتی ہیں۔", "ليڊي هيلٿ ورڪرز خاندانن کي صحت مرڪزن سان ڳنڍين ٿيون."), loc("Lady Health Workers provide vital home-based health education and clinic referrals.", "لیڈی ہیلتھ ورکرز ماؤں اور بچوں کی صحت میں اہم کردار ادا کرتی ہیں۔", "ليڊي هيلٿ ورڪرز اهم ڪردار ادا ڪن ٿيون.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Healthy Mother & Child Practice' vs 'Needs Immediate Hospital Care':", "'صحت مند عادت' اور 'فوراً اسپتال جائیں' الگ کریں:", "'صحت مند عادت' ۽ 'فوري اسپتال وڃو' الڳ ڪريو:"),
                "b1": ("healthy", loc("Healthy Practice", "صحت مند عادت", "صحت مند عادت")),
                "b2": ("urgent", loc("Immediate Hospital Care", "فوراً اسپتال جائیں", "فوري اسپتال وڃو")),
                "cards": [
                    ("c1", loc("Complete free EPI vaccinations", "مفت حفاظتی ٹیکے مکمل کروانا", "مفت حفاظتي ٽڪا پورا ڪرائڻ"), "healthy"),
                    ("c2", loc("Attend regular antenatal checkups", "باقاعدہ قبل از پیدائش معائنہ", "باقاعدي حمل جو معائنو"), "healthy"),
                    ("c3", loc("Bleeding during pregnancy", "حمل کے دوران خون بہنا", "حمل دوران رت وهڻ"), "urgent"),
                    ("c4", loc("Newborn struggling to breathe", "نومولود کو سانس میں دشواری", "نئين ڄاول ٻار کي ساهه جي تڪليف"), "urgent"),
                ],
                "ok": loc("Routine checkups and EPI vaccines prevent illness; bleeding in pregnancy and newborn breathing trouble need immediate hospital care.", "باقاعدہ معائنہ اور ٹیکے حفاظت کرتے ہیں؛ خون بہنا اور سانس کی دشواری پر فوراً اسپتال جائیں۔", "معائنو ۽ ٽڪا حفاظت ڪن ٿا؛ رت وهڻ ۽ ساهه جي تڪليف تي فوري اسپتال وڃو."),
            },
            "sources": ["UNICEF Pakistan Maternal & Child Health", "WHO Antenatal & Newborn Care Guidelines", "EPI Pakistan / MoNHSRC"],
        },
    ])

    # ================= ENTERPRISE / BUSINESS BASICS (L2-L3, 9 lessons — Part 4.2) =================
    ent_topics = [
        ("ent.l2.needswants.01", "L2", 1, [], "enterprise.needs_wants",
         loc("Needs vs. Wants in Family & Business Spending", "خاندان اور کاروبار میں ضروریات بمقابلہ خواہشات", "خاندان ۽ ڪاروبار ۾ ضرورتون بمقابله خواهشون"),
         loc("Separate essential needs from optional wants before spending household or shop money.", "گھریلو یا دکان کی رقم خرچ کرنے سے پہلے بنیادی ضروریات اور غیر ضروری خواہشات میں فرق کرنا۔", "گهر يا دڪان جا پئسا خرچ ڪرڻ کان اڳ بنيادي ضرورتن ۽ خواهشن ۾ فرق ڪرڻ."),
         loc("A 'need' is essential for health, shelter, school, or keeping your business running (such as clean water, food, clinic fees, or restocking goods). A 'want' is nice to have (extra decorations, costly snacks) and can wait until needs and savings are covered.", "ضرورت وہ چیز ہے جو صحت، خوراک، تعلیم یا کاروبار چلانے کے لیے لازمی ہو۔ خواہش وہ چیز ہے جو اچھی لگتی ہے مگر ضروریات اور بچت کے بعد رکھی جا سکتی ہے۔", "ضرورت اها شيءِ آهي جيڪا صحت، خوراڪ، تعليم يا ڪاروبار هلائڻ لاءِ لازمي هجي. خواهش ضرورتن ۽ بچت کان پوءِ رکي سگهجي ٿي."),
         "Needs First (Food · Health · School · Stock)  →  Savings  →  Wants Later", False, None),
        ("ent.l2.costprice.02", "L2", 2, ["ent.l2.needswants.01"], "enterprise.cost_price",
         loc("Cost vs. Selling Price (Using Your Own Numbers)", "لاگت بمقابلہ فروخت کی قیمت (اپنے اعداد کے ساتھ)", "لاڳت بمقابله وڪري جو اگهه (پنهنجي انگن سان)"),
         loc("Distinguish total unit cost (materials + transport + packaging) from selling price.", "کل لاگت (سامان + کرایہ + پیکنگ) اور فروخت کی قیمت کا فرق سمجھنا۔", "ڪل لاڳت (سامان + ڀاڙو + پيڪنگ) ۽ وڪري جي اگهه جو فرق سمجهڻ."),
         loc("Your cost is everything you pay to buy or make an item — including raw materials, fuel, transport, and bags. Your selling price is what the customer pays. If selling price is lower than total cost, every sale loses money.", "لاگت میں سامان، کرایہ، بجلی اور پیکنگ سب شامل ہیں۔ فروخت کی قیمت وہ ہے جو گاہک ادا کرتا ہے۔ اگر فروخت کی قیمت کل لاگت سے کم ہو تو ہر فروخت پر نقصان ہوتا ہے۔", "لاڳت ۾ سامان، ڀاڙو ۽ پيڪنگ سڀ شامل آهن. جيڪڏهن وڪري جو اگهه ڪل لاڳت کان گهٽ هجي ته هر وڪري تي نقصان ٿئي ٿو."),
         "Total Cost = Materials + Transport + Packaging  |  Selling Price must exceed Total Cost", True, None),
        ("ent.l2.profitloss.03", "L2", 3, ["ent.l2.costprice.02"], "enterprise.profit_loss",
         loc("Profit & Loss Basics", "نفع اور نقصان کے بنیادی اصول", "نفعي ۽ نقصان جا بنيادي اصول"),
         loc("Calculate profit or loss from your own sales revenue and total costs.", "اپنی فروخت اور کل لاگت سے نفع یا نقصان کا درست حساب لگانا۔", "پنهنجي وڪري ۽ ڪل لاڳت مان نفعي يا نقصان جو صحيح حساب لڳائڻ."),
         loc("Profit = Total Sales Revenue − Total Costs. If revenue is greater than cost, you earned a profit. If cost is greater than revenue, you had a loss. Always include transport, spoilage, and your own labour when checking whether an activity is worthwhile.", "نفع = کل فروخت − کل لاگت۔ اگر فروخت لاگت سے زیادہ ہو تو نفع، ورنہ نقصان۔ ہمیشہ کرایہ، خراب ہونے والا مال اور اپنی محنت بھی حساب میں رکھیں۔", "نفعو = ڪل وڪرو − ڪل لاڳت. جيڪڏهن وڪرو لاڳت کان وڌيڪ هجي ته نفعو، ورنه نقصان. هميشه ڀاڙو ۽ پنهنجي محنت به حساب ۾ رکو."),
         "Profit = (Selling Price × Qty) − Total Cost", True, None),
        ("ent.l2.recordbook.04", "L2", 4, ["ent.l2.profitloss.03"], "enterprise.record_book",
         loc("Keeping a Simple Daily Business Record Book", "سادہ روزانہ کاروباری کھاتہ رکھنا", "سادو روزانو ڪاروباري کاتو رکڻ"),
         loc("Separate business cash from household cash and record every daily sale and expense.", "کاروبار کی رقم کو گھریلو خرچ سے الگ رکھنا اور روزانہ کی آمدنی و خرچ درج کرنا۔", "ڪاروبار جا پئسا گهريلو خرچ کان الڳ رکڻ ۽ روزانو آمدني ۽ خرچ لکڻ."),
         loc("The #1 mistake small shops make is mixing shop cash with family spending in one pocket. Keep two separate envelopes or boxes (Shop vs Home) and write every sale, expense, and credit (udhaar) in a simple notebook each evening.", "چھوٹے کاروبار کی سب سے بڑی غلطی دکان اور گھر کی رقم ملا دینا ہے۔ دکان اور گھر کے لیے دو الگ لفافے رکھیں اور روز شام کو فروخت، خرچ اور ادھار کاپی میں لکھیں۔", "ننڍي ڪاروبار جي وڏي غلطي دڪان ۽ گهر جا پئسا ملائڻ آهي. ٻه الڳ لفافا رکو ۽ روز شام جو وڪرو، خرچ ۽ اوڌر ڪاپيءَ ۾ لکو."),
         "Box 1: Business Cash  |  Box 2: Household Cash  |  Notebook: Date · In · Out · Udhaar", True, None),
        ("ent.l2.saving.05", "L2", 5, ["ent.l2.recordbook.04"], "enterprise.saving",
         loc("Regular Saving & Emergency Reserve", "باقاعدہ بچت اور ہنگامی فنڈ", "باقاعدي بچت ۽ ايمرجنسي فنڊ"),
         loc("Set aside a small fixed share of surplus regularly to handle lean months and emergencies without high-interest debt.", "مشکل وقت اور ہنگامی اخراجات کے لیے آمدنی سے تھوڑی سی بچت الگ رکھنے کی عادت بنانا۔", "مشڪل وقت ۽ ايمرجنسي خرچن لاءِ آمدنيءَ مان ٿوري بچت الڳ رکڻ جي عادت ٺاهڻ."),
         loc("Saving even a small steady amount every week builds an emergency cushion so a broken tool, slow week, or clinic visit does not force you into costly borrowing. Decide your savings target right when income arrives — not only from whatever is left over.", "ہر ہفتے تھوڑی سی باقاعدہ بچت ہنگامی فنڈ بناتی ہے تاکہ بیماری یا مشین خراب ہونے پر مہنگا قرض نہ لینا پڑے۔ آمدنی آتے ہی پہلے بچت الگ کریں۔", "هر هفتي ٿوري باقاعدي بچت ايمرجنسي فنڊ ٺاهي ٿي ته جيئن مشڪل وقت ۾ مهانگو قرض نه وٺڻو پوي."),
         "Income → Set Aside Saving First → Pay Essentials → Track Balance", True, None),
        ("ent.l3.breakeven.06", "L3", 6, ["ent.l2.profitloss.03"], "enterprise.breakeven",
         loc("Understanding Break-Even Before You Start", "شروع کرنے سے پہلے بریک ایون (لاگت پوری ہونے) کا حساب", "شروع ڪرڻ کان اڳ بريڪ ايون (لاڳت پوري ٿيڻ) جو حساب"),
         loc("Compute how many units you must sell to cover fixed costs using the break-even formula.", "بریک ایون فارمولے سے معلوم کرنا کہ مقررہ اخراجات پورے کرنے کے لیے کتنی اشیاء بیچنا ضروری ہیں۔", "بريڪ ايون فارمولي سان ڄاڻڻ ته مقرر خرچ پورا ڪرڻ لاءِ ڪيتريون شيون وڪڻڻيون پونديون."),
         loc("Fixed costs (like shop rent or a sewing machine) stay the same even if you sell zero items. Each item you sell contributes (Selling Price − Variable Cost per item) toward paying those fixed costs. Break-Even Units = Fixed Costs ÷ (Selling Price − Variable Cost).", "مقررہ اخراجات (جیسے دکان کا کرایہ) ہر صورت ادا کرنے ہوتے ہیں۔ ہر چیز کی فروخت پر (قیمت فروخت − فی عدد متغیر لاگت) بچتا ہے۔ بریک ایون تعداد = مقررہ اخراجات ÷ (قیمت فروخت − فی عدد لاگت)۔", "مقرر خرچ (جيئن دڪان جو ڀاڙو) هر صورت ڏيڻا پوندا آهن. بريڪ ايون تعداد = مقرر خرچ ÷ (وڪري جو اگهه − في عدد لاڳت)."),
         "Break-Even Units = Fixed Costs ÷ (Selling Price − Variable Cost)", True, None),
        ("ent.l3.localproduct.07", "L3", 7, ["ent.l3.breakeven.06"], "enterprise.local_product",
         loc("Choosing a Practical Product from Local Produce", "مقامی پیداوار سے عملی مصنوعات کا انتخاب", "مقامي پيداوار مان عملي شين جي چونڊ"),
         loc("Inspect your district's official crop/livestock profile to brainstorm value-added ideas — while verifying real local buyers first.", "اپنے ضلع کے مستند فصل اور مویشی اعداد دیکھ کر مقامی کاروباری خیالات پر غور کرنا اور پہلے اصل خریداروں کی تصدیق کرنا۔", "پنهنجي ضلعي جا مستند انگ ڏسي مقامي ڪاروباري خيالن تي غور ڪرڻ ۽ پهرين اصل خريدارن جي تصديق ڪرڻ."),
         loc("Value addition means turning raw local produce into something cleaner, better packed, or easier for buyers to use — such as cleaned/graded lentils, homemade pickles, dairy yogurt, or stitched cloth bags. Always ask 5–10 real local customers what they actually want before spending savings!", "ویلیو ایڈیشن کا مطلب مقامی پیداوار کو صاف، معیاری پیکنگ یا بہتر شکل میں پیش کرنا ہے (جیسے صاف دالیں، اچار، دہی یا کپڑے کے تھیلے)۔ سرمایہ لگانے سے پہلے ۵ سے ۱۰ مقامی گاہکوں سے ان کی ضرورت ضرور پوچھیں۔", "ويليو ايڊيشن جو مطلب مقامي پيداوار کي صاف ۽ بهتر پيڪنگ ۾ پيش ڪرڻ آهي. پئسا لڳائڻ کان اڳ ۵ کان ۱۰ مقامي گراهڪن کان سندن ضرورت ضرور پڇو."),
         "District Produce → Talk to Real Buyers → Test Small Batch → Check Your Own Costs", True,
         ("crops", loc("Official 2024–25 crops grown in your district (context only — not a profit guarantee):", "آپ کے ضلع کی مستند ۲۰۲۴-۲۵ فصلیں (صرف معلومات — منافع کی ضمانت نہیں):", "اوهان جي ضلعي جا مستند ۲۰۲۴-۲۵ فصل (رڳو معلومات — نفعي جي ضمانت ناهي):"))),
        ("ent.l3.market.08", "L3", 8, ["ent.l3.localproduct.07"], "enterprise.local_market",
         loc("Selling Fairly & Clearly at a Local Market", "مقامی بازار میں دیانتداری اور واضح انداز سے فروخت", "مقامي بازار ۾ ايمانداري ۽ صاف طريقي سان وڪرو"),
         loc("Build repeat customers through honest weights, clean display, polite service, and checking real local market rates.", "درست تول، صفائی، خوش اخلاقی اور مقامی منڈی کے حقیقی نرخ جان کر مستقل گاہک بنانا۔", "صحيح تور، صفائي، سٺي اخلاق ۽ مقامي منڊيءَ جا اصل اگهه ڄاڻي مستقل گراهڪ ٺاهڻ."),
         loc("Repeat customers are the backbone of every local business. Honest scales, clean packaging, clear prices, and respectful communication earn community trust. Before setting your selling price, check live local market rates with your market committee or nearby shops.", "مستقل گاہک ہر مقامی کاروبار کی ریڑھ کی ہڈی ہیں۔ درست ترازو، صاف پیکنگ اور خوش اخلاقی اعتماد بناتی ہے۔ قیمت طے کرنے سے پہلے مقامی مارکیٹ کمیٹی یا بازار سے تازہ نرخ ضرور معلوم کریں۔", "مستقل گراهڪ هر مقامي ڪاروبار جو بنياد آهن. صحيح ترازو، صاف پيڪنگ ۽ سٺو اخلاق اعتماد ٺاهين ٿا. اگهه مقرر ڪرڻ کان اڳ مقامي منڊيءَ مان تازا اگهه پڇو."),
         "Honest Weight + Clean Product + Fair Local Rate = Repeat Customers", False, None),
        ("ent.l3.safemoney.09", "L3", 9, ["ent.l2.recordbook.04"], "enterprise.safe_money",
         loc("Safe Handling of Cash, Mobile Wallets & Avoiding Scams", "نقدی، موبائل والٹ کی حفاظت اور فراڈ سے بچاؤ", "پئسن، موبائيل والٽ جي حفاظت ۽ فراڊ کان بچاءُ"),
         loc("Protect cash and mobile wallet accounts (PIN/OTP secrecy, counting change, verifying receipts) against common scams.", "نقدی اور موبائل والٹ کی حفاظت (پن اور او ٹی پی خفیہ رکھنا، رسید چیک کرنا) اور عام فراڈ سے بچنا۔", "پئسن ۽ موبائيل والٽ جي حفاظت (پن ۽ او ٽي پي ڳجهو رکڻ، رسيد چيڪ ڪرڻ) ۽ عام فراڊ کان بچڻ."),
         loc("Never share your mobile wallet PIN, bank password, or SMS OTP code with ANYONE — not even a caller claiming to be from a bank, government programme, or prize draw. Always count cash change carefully and check official SMS confirmation before handing over goods for a mobile transfer.", "اپنا موبائل والٹ پن (PIN)، بینک پاس ورڈ یا ایس ایم ایس کوڈ (OTP) کسی کو ہرگز نہ بتائیں — چاہے فون کرنے والا بینک، انعام یا سرکاری پروگرام کا نام لے۔ موبائل ادائیگی پر سامان دینے سے پہلے اصل تصدیقی پیغام ضرور چیک کریں۔", "پنهنجو موبائيل والٽ پن (PIN) يا ايس ايم ايس ڪوڊ (OTP) ڪنهن کي به هرگز نه ٻڌايو — ڀلي ڪال ڪندڙ بئنڪ يا انعام جو نالو وٺي. موبائيل ادائگيءَ تي اصل تصديقي ميسيج ضرور چيڪ ڪريو."),
         "🔒 Never Share PIN or OTP  |  📱 Verify Official SMS Before Handing Goods  |  💵 Count Change Calmly", False, None),
    ]

    for lid, lvl, order, prereqs, skill, title, obj, body, visual, curr, dfact in ent_topics:
        specs.append({
            "id": lid, "subject": "enterprise", "level": lvl, "order": order, "prerequisites": prereqs,
            "skills": [skill], "title": title, "objective": obj, "body": body, "visual": visual,
            "caption": loc("Always test decisions with your own real numbers — never guess prices.", "ہمیشہ اپنے حقیقی اعداد سے حساب لگائیں — قیمتوں کا اندازہ نہ لگائیں۔", "هميشه پنهنجي حقيقي انگن سان حساب لڳايو."),
            "district_fact": dfact, "uses": ["crops", "livelihoods"] if dfact else ["livelihoods"], "currency": curr,
            "worked": {
                "title": loc("Worked Example: Applying This Business Principle", "مثال: اس کاروباری اصول کا عملی اطلاق", "مثال: هن ڪاروباري اصول جو عملي استعمال"),
                "steps": [
                    {"prompt": loc("Write down your own real numbers first", "پہلے اپنے حقیقی اعداد الگ لکھیں", "پهرين پنهنجا حقيقي انگ الڳ لکو"), "calculationOrNote": loc("Check receipts, transport costs, and local customer demand.", "رسیدیں، کرایہ اور مقامی گاہکوں کی طلب چیک کریں۔", "رسيدون، ڀاڙو ۽ مقامي گراهڪن جي طلب چيڪ ڪريو."), "result": loc("Clear facts, no guesswork", "واضح حقائق، کوئی اندازہ نہیں", "صاف حقيقتون، ڪو اندازو نه")},
                    {"prompt": loc("Verify before spending savings", "بچت خرچ کرنے سے پہلے تصدیق کریں", "بچت خرچ ڪرڻ کان اڳ تصديق ڪريو"), "calculationOrNote": loc("Use the Practice Simulators in /business with your own numbers.", "اپنے اعداد کے ساتھ /business کے مشقی کیلکولیٹر استعمال کریں۔", "پنهنجي انگن سان /business جا مشقي ڪيلڪيوليٽر استعمال ڪريو."), "result": loc("Safer livelihood decision", "محفوظ کاروباری فیصلہ", "محفوظ ڪاروباري فيصلو")},
                ],
            },
            "questions": [
                (loc(f"What is the core takeaway of '{title['en']}'?", f"سبق '{title['ur']}' کا بنیادی اصول کیا ہے؟", f"سبق '{title['sd']}' جو بنيادي اصول ڇا آهي؟"),
                 loc("Plan with your own real numbers, honesty, and written records", "اپنے حقیقی اعداد، دیانتداری اور تحریری ریکارڈ سے منصوبہ بندی کریں", "پنهنجي حقيقي انگن، ايمانداري ۽ لکيل رڪارڊ سان منصوبابندي ڪريو"),
                 loc("Spend all savings without checking costs", "بغیر حساب تمام بچت خرچ کر دیں", "بنا حساب سڄي بچت خرچ ڪريو"),
                 loc("Rely on rumours instead of facts", "حقائق کے بجائے افواہوں پر چلیں", "حقيقتن بدران افواهن تي هلو"),
                 loc("Review the main explanation above.", "اوپر دی گئی وضاحت دیکھیں۔", "مٿين وضاحت ڏسو."),
                 loc("Careful planning with your own real numbers protects your family's income.", "اپنے حقیقی اعداد سے منصوبہ بندی خاندانی آمدنی محفوظ رکھتی ہے۔", "پنهنجي حقيقي انگن سان منصوبابندي آمدني محفوظ رکي ٿي.")),
                (loc("Why should you never mix business cash with household spending?", "کاروبار کی رقم کو گھریلو خرچ کے ساتھ کیوں نہیں ملانا چاہیے؟", "ڪاروبار جا پئسا گهريلو خرچ سان ڇو نه ملائجن؟"),
                 loc("Mixing hides whether the business is truly making a profit or shrinking", "رقم ملانے سے پتہ نہیں چلتا کہ کاروبار منافع میں ہے یا نقصان میں", "پئسا ملائڻ سان خبر نٿي پوي ته ڪاروبار نفعي ۾ آهي يا نقصان ۾"),
                 loc("Mixing doubles your cash", "رقم ملانے سے پیسے دگنے ہو جاتے ہیں", "پئسا ملائڻ سان رقم ٻيڻي ٿئي ٿي"),
                 loc("Notebooks are unnecessary", "کاپی کی ضرورت نہیں", "ڪاپيءَ جي ضرورت ناهي"),
                 loc("Keep two envelopes or boxes.", "دو الگ لفافے رکھیں۔", "ٻه الڳ لفافا رکو."),
                 loc("Separate cash boxes let you see true business performance clearly.", "الگ رقم رکھنے سے کاروبار کی اصل حالت واضح رہتی ہے۔", "الڳ پئسا رکڻ سان ڪاروبار جي اصل حالت صاف رهي ٿي.")),
                (loc("If someone phones claiming you won a prize and asks for your mobile-wallet PIN or SMS OTP, what should you do?", "اگر کوئی فون پر انعام کا کہہ کر موبائل والٹ پن یا او ٹی پی مانگے تو کیا کریں؟", "جيڪڏهن ڪو فون تي انعام جو چئي پن يا او ٽي پي گهري ته ڇا ڪريو؟"),
                 loc("Hang up immediately — never share your PIN or OTP with anyone", "فوراً فون بند کریں — پن یا او ٹی پی کسی کو ہرگز نہ بتائیں", "فوري فون بند ڪريو — پن يا او ٽي پي ڪنهن کي نه ٻڌايو"),
                 loc("Read the code aloud quickly", "فوراً کوڈ بتا دیں", "فوري ڪوڊ ٻڌايو"),
                 loc("Send them cash first", "پہلے پیسے بھیج دیں", "پهرين پئسا موڪليو"),
                 loc("Banks and legitimate services NEVER ask for your PIN or OTP.", "بینک یا اصل ادارے کبھی پن یا او ٹی پی نہیں مانگتے۔", "بئنڪون ڪڏهن به پن يا او ٽي پي نٿيون گهرن."),
                 loc("Refusing to share PINs and OTPs stops mobile-money scams completely.", "پن اور او ٹی پی خفیہ رکھنا فراڈ سے مکمل بچاؤ ہے۔", "پن ۽ او ٽي پي ڳجهو رکڻ فراڊ کان بچائي ٿو.")),
                (loc("Before investing in a new local product, what is the smartest first check?", "نئی مقامی مصنوعات میں سرمایہ لگانے سے پہلے ذہین ترین پہلا قدم کیا ہے؟", "نئين مقامي شيءِ ۾ پئسا لڳائڻ کان اڳ سڀ کان سٺو پهريون قدم ڇا آهي؟"),
                 loc("Talk to 5–10 real local buyers and calculate your own total costs", "۵ سے ۱۰ مقامی گاہکوں سے پوچھیں اور اپنی کل لاگت کا حساب لگائیں", "۵ کان ۱۰ مقامي گراهڪن کان پڇو ۽ پنهنجي ڪل لاڳت جو حساب لڳايو"),
                 loc("Borrow a large high-interest loan immediately", "فوراً بڑا مہنگا قرض لے لیں", "فوري وڏو مهانگو قرض کڻو"),
                 loc("Assume everyone will buy at any price", "فرض کریں ہر کوئی ہر قیمت پر خریدے گا", "فرض ڪريو هر ڪو خريديندو"),
                 loc("Demand and costs must be verified locally.", "مقامی طلب اور لاگت کی تصدیق ضروری ہے۔", "مقامي طلب ۽ لاڳت جي تصديق ضروري آهي."),
                 loc("Testing demand with real local buyers and counting all costs avoids costly mistakes.", "گاہکوں کی طلب اور لاگت جانچنا نقصان سے بچاتا ہے۔", "گراهڪن جي طلب ۽ لاڳت چيڪ ڪرڻ نقصان کان بچائي ٿو.")),
                (loc("Which formula correctly calculates business profit?", "کاروباری نفع کا درست فارمولا کون سا ہے؟", "ڪاروباري نفعي جو صحيح فارمولو ڪهڙو آهي؟"),
                 loc("Profit = Total Sales Revenue − Total Costs", "نفع = کل فروخت − کل لاگت", "نفعو = ڪل وڪرو − ڪل لاڳت"),
                 loc("Profit = Total Costs + Rent", "نفع = کل لاگت + کرایہ", "نفعو = ڪل لاڳت + ڀاڙو"),
                 loc("Profit = Number of items × 0", "نفع = تعداد × صفر", "نفعو = تعداد × صفر"),
                 loc("Subtract all expenses from sales.", "کل فروخت سے کل اخراجات گھٹائیں۔", "ڪل وڪري مان ڪل خرچ ڪٽيو."),
                 loc("Profit is what remains after subtracting ALL costs from sales revenue.", "فروخت سے تمام اخراجات نکال کر نفع بچتا ہے۔", "وڪري مان سڀ خرچ ڪڍي نفعو بچي ٿو.")),
                (loc("Where should you check today's real local commodity prices?", "آج کے حقیقی مقامی منڈی نرخ کہاں سے معلوم کرنے چاہئیں؟", "اڄ جا حقيقي مقامي منڊي اگهه ڪٿان معلوم ڪجن؟"),
                 loc("Your local market committee, mandi, or facilitator", "مقامی مارکیٹ کمیٹی، منڈی یا سہولت کار سے", "مقامي مارڪيٽ ڪميٽي، منڊي يا سهولتڪار کان"),
                 loc("Old guessed numbers from a practice screen", "مشقی اسکرین کے فرضی اعداد سے", "مشقي اسڪرين جي فرضي انگن مان"),
                 loc("Never check prices", "کبھی قیمت نہ پوچھیں", "ڪڏهن اگهه نه پڇو"),
                 loc("Practice screens only use your own typed numbers.", "مشقی ٹول صرف آپ کے دیے اعداد پر حساب لگاتے ہیں۔", "مشقي اوزار رڳو اوهان جي لکيل انگن تي هلن ٿا."),
                 loc("Always verify live prices directly at your local market committee or mandi.", "ہمیشہ مقامی منڈی سے تازہ نرخ معلوم کریں۔", "هميشه مقامي منڊيءَ مان تازا اگهه پڇو.")),
            ],
            "sort": {
                "prompt": loc("Sort into 'Sound Business Habit' vs 'Risky Habit':", "'درست کاروباری عادت' اور 'خطرناک عادت' الگ کریں:", "'صحيح ڪاروباري عادت' ۽ 'خطرناڪ عادت' الڳ ڪريو:"),
                "b1": ("good", loc("Sound Habit", "درست عادت", "صحيح عادت")),
                "b2": ("risky", loc("Risky Habit", "خطرناک عادت", "خطرناڪ عادت")),
                "cards": [
                    ("c1", loc("Record daily sales & expenses", "روزانہ آمدنی اور خرچ لکھنا", "روزانو آمدني ۽ خرچ لکڻ"), "good"),
                    ("c2", loc("Keep PIN & OTP strictly secret", "پن اور او ٹی پی خفیہ رکھنا", "پن ۽ او ٽي پي ڳجهو رکڻ"), "good"),
                    ("c3", loc("Mix shop cash with home pocket", "دکان اور گھر کی رقم ملانا", "دڪان ۽ گهر جا پئسا ملائڻ"), "risky"),
                    ("c4", loc("Skip counting transport costs", "کرائے کا خرچ حساب میں نہ رکھنا", "ڀاڙي جو خرچ نه ڳڻڻ"), "risky"),
                ],
                "ok": loc("Daily records and PIN secrecy protect your business; mixing cash and ignoring costs cause hidden losses.", "روزانہ کھاتہ اور پن کی حفاظت کاروبار بچاتی ہے؛ رقم ملانا نقصان کا سبب بنتا ہے۔", "روزانو کاتو ۽ پن جي حفاظت ڪاروبار بچائي ٿي."),
            },
            "sources": ["ILO Start and Improve Your Business (SIYB) Fundamentals", "SMEDA Small Business Literacy Principles"],
        })

    return specs


def main() -> None:
    specs = build_specs()
    for spec in specs:
        lesson = make_lesson(spec)
        lvl_dir = LESSONS_DIR / lesson["subject"] / lesson["level"].lower()
        lvl_dir.mkdir(parents=True, exist_ok=True)
        out_file = lvl_dir / f"{lesson['id']}.json"
        out_file.write_text(json.dumps(lesson, indent=2, ensure_ascii=False), encoding="utf-8")

    # Build lightweight manifest.json for ALL lessons (lazy-loading index)
    level_rank = {"L0": 0, "L1": 1, "L2": 2, "L3": 3, "L4": 4, "L5": 5}
    summaries = []
    for path in sorted(LESSONS_DIR.rglob("*.json")):
        if path.name == "manifest.json":
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        rel = "./" + path.relative_to(LESSONS_DIR).as_posix()
        summaries.append({
            "id": data["id"],
            "subject": data["subject"],
            "level": data["level"],
            "order": data["order"],
            "prerequisites": data["prerequisites"],
            "skills": data["skills"],
            "title": data["title"],
            "objective": data["objective"],
            "districtContext": {"uses": data.get("districtContext", {}).get("uses", [])},
            "review_status": data["review_status"],
            "path": rel,
        })

    summaries.sort(key=lambda s: (s["subject"], level_rank.get(s["level"], 9), s["order"]))
    manifest_path = LESSONS_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(summaries, indent=2, ensure_ascii=False), encoding="utf-8")
    by_subj: dict[str, int] = {}
    for s in summaries:
        by_subj[s["subject"]] = by_subj.get(s["subject"], 0) + 1
    print(f"Generated {len(specs)} Phase D lessons; manifest.json indexes {len(summaries)} total lessons: {by_subj}")


if __name__ == "__main__":
    main()
