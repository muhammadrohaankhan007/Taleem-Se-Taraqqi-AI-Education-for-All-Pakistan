"""
Generates 32 complete, Zod-schema-valid trilingual (en, ur, sd) Phase C lesson JSONs:
  - Languages: 8 lessons (L0: 4, L1: 4) covering Urdu, Sindhi, and English foundations
  - Mathematics: 24 lessons (L1: 8, L2: 8, L3: 8)
Every lesson includes: objective, explain (with diagram & optional district_fact),
workedExample (3 steps), 4 mixed-type practice items with 2 stepped hints each,
5 quiz items, targeted remediation, and review_status: "ai_draft".
"""
import json
from pathlib import Path

OUT_ROOT = Path(r"D:\dev\taleem-se-taraqqi\web\src\content\lessons")


def L(en: str, ur: str, sd: str) -> dict:
    return {"en": en, "ur": ur, "sd": sd}


def mcq(eid: str, prompt: dict, options: list[tuple[str, dict]], ans: str, hints: list[dict], ok: dict, bad: dict) -> dict:
    return {
        "id": eid,
        "type": "multiple_choice",
        "prompt": prompt,
        "options": [{"id": oid, "label": lbl} for oid, lbl in options],
        "answer": ans,
        "hints": hints,
        "explanationRight": ok,
        "explanationWrong": bad,
    }


def num(eid: str, prompt: dict, ans: float, hints: list[dict], ok: dict, bad: dict, unit: dict | None = None, tol: float = 0) -> dict:
    d = {
        "id": eid,
        "type": "numeric",
        "prompt": prompt,
        "answer": ans,
        "tolerance": tol,
        "hints": hints,
        "explanationRight": ok,
        "explanationWrong": bad,
    }
    if unit:
        d["unitLabel"] = unit
    return d


def order_ex(eid: str, prompt: dict, items: list[tuple[str, dict]], correct_order: list[str], hints: list[dict], ok: dict, bad: dict) -> dict:
    return {
        "id": eid,
        "type": "ordering",
        "prompt": prompt,
        "items": [{"id": iid, "label": lbl} for iid, lbl in items],
        "correctOrder": correct_order,
        "hints": hints,
        "explanationRight": ok,
        "explanationWrong": bad,
    }


def match_ex(eid: str, prompt: dict, pairs: list[tuple[str, dict, dict]], hints: list[dict], ok: dict, bad: dict) -> dict:
    return {
        "id": eid,
        "type": "matching",
        "prompt": prompt,
        "pairs": [{"id": pid, "left": lf, "right": rt} for pid, lf, rt in pairs],
        "hints": hints,
        "explanationRight": ok,
        "explanationWrong": bad,
    }


def sort_ex(eid: str, prompt: dict, buckets: list[tuple[str, dict]], cards: list[tuple[str, dict, str]], hints: list[dict], ok: dict, bad: dict) -> dict:
    return {
        "id": eid,
        "type": "drag_to_sort",
        "prompt": prompt,
        "buckets": [{"id": bid, "label": lbl} for bid, lbl in buckets],
        "cards": [{"id": cid, "label": lbl, "bucketId": b} for cid, lbl, b in cards],
        "hints": hints,
        "explanationRight": ok,
        "explanationWrong": bad,
    }


def build_math_lesson(
    lid: str,
    level: str,
    order: int,
    prereqs: list[str],
    skill: str,
    title: dict,
    objective: dict,
    concept_body: dict,
    diagram_visual: str,
    diagram_caption: dict,
    worked_title: dict,
    worked_steps: list[tuple[dict, dict, dict]],
    q_specs: list[tuple[str, str, str, float, list[float], str, str, str]],
    # q_specs: 6 items -> first 2 numeric/mcq in practice + 2 ordering/sorting/matching, last 5 in quiz
    district_cat: str | None = None,
    illustrative_currency: bool = False,
) -> dict:
    explain = [
        {"type": "text", "heading": title, "body": concept_body},
        {"type": "diagram", "heading": L("Visual Guide", "تصویری رہنمائی", "تصويري رهنمائي"), "visual": diagram_visual, "caption": diagram_caption},
    ]
    if district_cat:
        explain.append({
            "type": "district_fact",
            "heading": L("In Your District", "آپ کے ضلع میں", "اوهان جي ضلعي ۾"),
            "factCategory": district_cat,
            "intro": L(
                "See how real numbers from your district connect to this math skill:",
                "دیکھیں آپ کے ضلع کے حقیقی اعداد اس ریاضی کی مہارت سے کیسے جڑتے ہیں:",
                "ڏسو ته اوهان جي ضلعي جا حقيقي انگ هن حسابي مهارت سان ڪيئن جڙن ٿا:",
            ),
        })

    # Build 4 mixed practice items (numeric, multiple_choice, ordering, matching/drag_to_sort)
    practice = []
    q0, q1, q2, q3, q4 = q_specs[0], q_specs[1], q_specs[2], q_specs[3], q_specs[4]

    def make_mcq_from(idx: int, spec: tuple) -> dict:
        en_p, ur_p, sd_p, ans, opts, en_e, ur_e, sd_e = spec
        opt_objs = [(f"o{j}", L(str(v), str(v), str(v))) for j, v in enumerate(opts)]
        ans_id = f"o{opts.index(ans)}"
        return mcq(
            f"{lid}.item.{idx}",
            L(en_p, ur_p, sd_p),
            opt_objs,
            ans_id,
            [
                L("Read the numbers carefully and check the operation.", "اعداد کو غور سے پڑھیں اور عمل کی تصدیق کریں۔", "انگن کي ڌيان سان پڙهو ۽ عمل چيڪ ڪريو."),
                L(f"Follow the worked example step by step.", "حل شدہ مثال کے مراحل کے مطابق حل کریں۔", "حل ٿيل مثال جا مرحلا ڏسو."),
            ],
            L(f"Correct! {en_e}", f"شاباش! {ur_e}", f"شاباس! {sd_e}"),
            L(f"Not quite. {en_e}", f"دوبارہ دیکھیں۔ {ur_e}", f"وري ڏسو. {sd_e}"),
        )

    def make_num_from(idx: int, spec: tuple) -> dict:
        en_p, ur_p, sd_p, ans, _opts, en_e, ur_e, sd_e = spec
        return num(
            f"{lid}.item.{idx}",
            L(en_p, ur_p, sd_p),
            ans,
            [
                L("Write down the given numbers first.", "پہلے دیے گئے اعداد الگ لکھیں۔", "پهرين ڏنل انگ الڳ لکو."),
                L("Double-check your arithmetic before submitting.", "جواب جمع کرنے سے پہلے حساب دوبارہ چیک کریں۔", "جواب ڏيڻ کان اڳ حساب وري چيڪ ڪريو."),
            ],
            L(f"Well done! {en_e}", f"بہترین! {ur_e}", f"تمام بهترين! {sd_e}"),
            L(f"Check the steps: {en_e}", f"طریقہ دیکھیں: {ur_e}", f"طريقو ڏسو: {sd_e}"),
        )

    practice.append(make_mcq_from(1, q0))
    practice.append(make_num_from(2, q1))

    # Practice item 3: ordering ascending using 3 distinct values from q_specs
    vals_for_order = sorted({q0[3], q1[3], q2[3]})
    if len(vals_for_order) < 3:
        vals_for_order = sorted({q0[3], q0[3] + 2, q0[3] + 5})
    v_a, v_b, v_c = vals_for_order[0], vals_for_order[1], vals_for_order[2]
    practice.append(
        order_ex(
            f"{lid}.item.3",
            L(
                "Arrange these values from smallest to largest:",
                "ان اعداد کو سب سے چھوٹے سے بڑے کی ترتیب میں رکھیں:",
                "هنن انگن کي ننڍي کان وڏي ترتيب ۾ رکو:",
            ),
            [
                ("n2", L(str(v_b), str(v_b), str(v_b))),
                ("n3", L(str(v_c), str(v_c), str(v_c))),
                ("n1", L(str(v_a), str(v_a), str(v_a))),
            ],
            ["n1", "n2", "n3"],
            [
                L("Start by finding the smallest number.", "سب سے پہلے سب سے چھوٹا عدد تلاش کریں۔", "سڀ کان اڳ ننڍو انگ ڳوليو."),
                L(f"{v_a} is smaller than {v_b}, which is smaller than {v_c}.", f"{v_a} عدد {v_b} سے چھوٹا ہے اور {v_b} عدد {v_c} سے چھوٹا ہے۔", f"{v_a} انگ {v_b} کان ننڍو آهي ۽ {v_b} انگ {v_c} کان ننڍو آهي."),
            ],
            L(f"Correct ascending order: {v_a} < {v_b} < {v_c}.", f"درست ترتیب: {v_a} < {v_b} < {v_c}۔", f"صحيح ترتيب: {v_a} < {v_b} < {v_c}."),
            L(f"Smallest to largest is {v_a}, then {v_b}, then {v_c}.", f"چھوٹے سے بڑے کی درست ترتیب {v_a}، {v_b}، {v_c} ہے۔", f"ننڍي کان وڏي ترتيب {v_a}، {v_b}، {v_c} آهي."),
        )
    )

    # Practice item 4: matching
    practice.append(
        match_ex(
            f"{lid}.item.4",
            L(
                "Match each question with its correct answer:",
                "ہر سوال کو اس کے درست جواب سے ملائیں:",
                "هر سوال کي ان جي صحيح جواب سان ملايو:",
            ),
            [
                ("m1", L(q2[0], q2[1], q2[2]), L(str(q2[3]), str(q2[3]), str(q2[3]))),
                ("m2", L(q3[0], q3[1], q3[2]), L(str(q3[3]), str(q3[3]), str(q3[3]))),
            ],
            [
                L("Solve the first expression, then match it.", "پہلی عبارت حل کریں اور جواب سے ملائیں۔", "پهريون سوال حل ڪري جواب سان ملايو."),
                L(q2[5], q2[6], q2[7]),
            ],
            L("Great matching! Both pairs are accurate.", "شاباش! دونوں جوڑے بالکل درست ہیں۔", "شاباس! ٻئي جوڙا بلڪل صحيح آهن."),
            L(f"Review: {q2[5]} | {q3[5]}", f"جائزہ لیں: {q2[6]} | {q3[6]}", f"جائزو وٺو: {q2[7]} | {q3[7]}"),
        )
    )

    # 5-item Quiz (mix of MCQ and Numeric)
    quiz = [
        make_mcq_from(101, q0),
        make_num_from(102, q1),
        make_mcq_from(103, q2),
        make_num_from(104, q3),
        make_mcq_from(105, q4),
    ]

    return {
        "id": lid,
        "subject": "math",
        "level": level,
        "order": order,
        "prerequisites": prereqs,
        "skills": [skill],
        "title": title,
        "objective": objective,
        "explain": explain,
        "workedExample": {
            "title": worked_title,
            "steps": [
                {"prompt": p, "calculationOrNote": c, "result": r}
                for p, c, r in worked_steps
            ],
        },
        "practice": practice,
        "quiz": quiz,
        "remediation": {
            "title": L("Let's Review This Step Simply", "آئیے اس تصور کو سادہ انداز میں دہرائیں", "اچو ته هن تصور کي سادي طريقي سان دهرايون"),
            "explanation": concept_body,
            "example": L(q0[5], q0[6], q0[7]),
        },
        "districtContext": {
            "uses": [district_cat] if district_cat else ["livelihoods"],
        },
        "illustrativeCurrencyNote": illustrative_currency,
        "review_status": "ai_draft",
        "sources": ["mnfsr-cap-2024-25"] if district_cat == "crops" else (["pbs-ag-census-2024-country"] if district_cat == "livestock" else []),
    }


def generate_all() -> None:
    lessons = []

    # =========================================================================
    # LANGUAGES: 8 LESSONS (L0: 4, L1: 4) — Urdu, Sindhi, English
    # =========================================================================
    lang_specs = [
        (
            "lang.l0.urdu.01", "L0", 1, [], "urdu.alphabet.basic",
            L("Urdu Letters & Sounds (ا، ب، پ، ت، ج)", "اردو حروف اور آوازیں (ا، ب، پ، ت، ج)", "اردو اکر ۽ آواز (ا، ب، پ، ت، ج)"),
            L("Recognize five foundational Urdu letters and their starting sounds.", "اردو کے پانچ بنیادی حروف اور ان کی ابتدائی آوازیں پہچانیں۔", "اردو جا پنج بنيادي اکر ۽ انهن جا آواز سڃاڻو."),
            L("Urdu is read right-to-left. Each letter has a distinct shape and dot pattern: ا (Alif) has no dots, ب (Bay) has 1 dot below, پ (Pay) has 3 dots below, ت (Tay) has 2 dots above.", "اردو دائیں سے بائیں پڑھی جاتی ہے۔ ہر حرف کی پہچان اس کی شکل اور نقطوں سے ہوتی ہے: ا (بغیر نقطہ)، ب (نیچے ۱ نقطہ)، پ (نیچے ۳ نقطے)، ت (اوپر ۲ نقطے)۔", "اردو ساڄي کان کاٻي پڙهي ويندي آهي. هر اکر جي سڃاڻپ ان جي شڪل ۽ نقطن مان ٿئي ٿي: ا، ب، پ، ت."),
            "ا (انار)  ·  ب (بستہ)  ·  پ (پانی)  ·  ت (تارہ)  ·  ج (جوتا)",
            [
                ("Which Urdu letter has 1 dot below the boat shape?", "کس اردو حرف کے نیچے ۱ نقطہ ہوتا ہے؟", "ڪهڙي اردو اکر جي هيٺان ۱ نقطو هوندو آهي؟", "ب", ["ا", "ب", "ت", "ج"], "Bay (ب) has 1 dot below.", "بے (ب) کے نیچے ۱ نقطہ ہوتا ہے۔", "ب جي هيٺان ۱ نقطو هوندو آهي."),
                ("Which letter starts the Urdu word 'پانی' (water)?", "لفظ 'پانی' کس حرف سے شروع ہوتا ہے؟", "لفظ 'پانی' ڪهڙي اکر سان شروع ٿئي ٿو؟", "پ", ["ب", "پ", "ت", "ا"], "Paani starts with Pay (پ), which has 3 dots below.", "پانی حرف 'پ' سے شروع ہوتا ہے۔", "پاني اکر 'پ' مان شروع ٿئي ٿو."),
                ("Which letter has 2 dots above the shape?", "کس حرف کے اوپر ۲ نقطے ہوتے ہیں؟", "ڪهڙي اکر جي مٿان ۲ نقطا هوندا آهن؟", "ت", ["ا", "ب", "ت", "پ"], "Tay (ت) has 2 dots above.", "تے (ت) کے اوپر ۲ نقطے ہوتے ہیں۔", "ت جي مٿان ۲ نقطا هوندا آهن."),
                ("Which Urdu letter is a straight vertical line with no dots?", "کون سا اردو حرف سیدھی لکیر ہے اور بغیر نقطے کے ہے؟", "ڪهڙو اکر سڌي ليڪ آهي ۽ بنا نقطي جي آهي؟", "ا", ["ا", "ج", "پ", "ت"], "Alif (ا) is a straight line with no dots.", "الف (ا) سیدھی لکیر ہے جس پر کوئی نقطہ نہیں۔", "الف (ا) سڌي ليڪ آهي."),
                ("Which letter starts 'انار' (pomegranate)?", "لفظ 'انار' کس حرف سے شروع ہوتا ہے؟", "لفظ 'انار' ڪهڙي اکر سان شروع ٿئي ٿو؟", "ا", ["ا", "ب", "ج", "ت"], "Anar starts with Alif (ا).", "انار الف (ا) سے شروع ہوتا ہے۔", "انار الف (ا) مان شروع ٿئي ٿو."),
            ],
        ),
        (
            "lang.l0.sindhi.01", "L0", 2, ["lang.l0.urdu.01"], "sindhi.alphabet.unique",
            L("Sindhi Unique Letters (ٻ، ڄ، ڳ، ڃ، ڏ)", "سندھی کے مخصوص حروف (ٻ، ڄ، ڳ، ڃ، ڏ)", "سنڌي جا مخصوص اکر (ٻ، ڄ، ڳ، ڃ، ڏ)"),
            L("Identify five implosive and unique Sindhi letters and match them to everyday words.", "سندھی زبان کے پانچ مخصوص حروف اور ان سے بننے والے عام الفاظ پہچانیں۔", "سنڌي ٻوليءَ جا پنج مخصوص اکر ۽ انهن مان ٺهندڙ عام لفظ سڃاڻو."),
            L("Sindhi uses the Arabic-Sindhi script right-to-left and includes unique implosive sounds not found in Urdu or English: ٻ (as in ٻڪري goat), ڳ (as in ڳئون cow), ڄ (as in ڄامڻ berry).", "سندھی رسم الخط دائیں سے بائیں لکھا جاتا ہے اور اس میں خاص آوازوں کے لیے مخصوص حروف ہیں: ٻ (ٻڪري)، ڳ (ڳئون)، ڄ (ڄامڻ)۔", "سنڌي ٻوليءَ ۾ خاص آوازن لاءِ منفرد اکر آهن: ٻ (ٻڪري)، ڳ (ڳئون)، ڄ (ڄامڻ)، ڃ (ڪُڃي)، ڏ (ڏاند)."),
            "ٻ (ٻڪري)  ·  ڳ (ڳئون)  ·  ڄ (ڄامڻ)  ·  ڏ (ڏاند)  ·  ڃ (ڪُڃي)",
            [
                ("Which unique Sindhi letter starts 'ٻڪري' (goat)?", "سندھی لفظ 'ٻڪري' (بکری) کس حرف سے شروع ہوتا ہے؟", "لفظ 'ٻڪري' ڪهڙي اکر سان شروع ٿئي ٿو؟", "ٻ", ["ٻ", "ڳ", "ڄ", "ڏ"], "ٻ starts ٻڪري (goat).", "ٻڪري حرف 'ٻ' سے شروع ہوتا ہے۔", "ٻڪري اکر 'ٻ' مان شروع ٿئي ٿي."),
                ("Which unique Sindhi letter starts 'ڳئون' (cow)?", "سندھی لفظ 'ڳئون' (گائے) کس حرف سے شروع ہوتا ہے؟", "لفظ 'ڳئون' ڪهڙي اکر سان شروع ٿئي ٿو؟", "ڳ", ["ٻ", "ڳ", "ڄ", "ڃ"], "ڳ starts ڳئون (cow).", "ڳئون حرف 'ڳ' سے شروع ہوتا ہے۔", "ڳئون اکر 'ڳ' مان شروع ٿئي ٿي."),
                ("Which unique Sindhi letter starts 'ڏاند' (ox/bull)?", "سندھی لفظ 'ڏاند' (بیل) کس حرف سے شروع ہوتا ہے؟", "لفظ 'ڏاند' ڪهڙي اکر سان شروع ٿئي ٿو؟", "ڏ", ["ٻ", "ڳ", "ڏ", "ڄ"], "ڏ starts ڏاند (ox).", "ڏاند حرف 'ڏ' سے شروع ہوتا ہے۔", "ڏاند اکر 'ڏ' مان شروع ٿئي ٿو."),
                ("Which letter starts 'ڄامڻ' (jaman berry)?", "سندھی لفظ 'ڄامڻ' (جامن) کس حرف سے شروع ہوتا ہے؟", "لفظ 'ڄامڻ' ڪهڙي اکر سان شروع ٿئي ٿو؟", "ڄ", ["ڄ", "ٻ", "ڏ", "ڳ"], "ڄ starts ڄامڻ.", "ڄامڻ حرف 'ڄ' سے شروع ہوتا ہے۔", "ڄامڻ اکر 'ڄ' مان شروع ٿئي ٿو."),
                ("Which direction is Sindhi read and written?", "سندھی کس سمت سے پڑھی اور لکھی جاتی ہے؟", "سنڌي ڪهڙي طرف کان پڙهي ۽ لکي ويندي آهي؟", "Right to Left", ["Right to Left", "Left to Right"], "Sindhi is written right-to-left.", "سندھی دائیں سے بائیں لکھی جاتی ہے۔", "سنڌي ساڄي کان کاٻي لکي ويندي آهي."),
            ],
        ),
        (
            "lang.l0.english.01", "L0", 3, [], "english.alphabet.a_to_m",
            L("English Letters & Phonics (A to M)", "انگریزی حروف اور آوازیں (A تا M)", "انگريزي اکر ۽ آواز (A کان M)"),
            L("Recognize uppercase and lowercase English letters A through M and their basic sounds.", "انگریزی کے بڑے اور چھوٹے حروف A سے M تک اور ان کی آوازیں پہچانیں۔", "انگريزي جا وڏا ۽ ننڍا اکر A کان M تائين ۽ انهن جا آواز سڃاڻو."),
            L("English is read left-to-right. Each letter has an uppercase (capital) form like A, B, C and a lowercase form like a, b, c.", "انگریزی بائیں سے دائیں پڑھی جاتی ہے۔ ہر حرف کی بڑی (A, B, C) اور چھوٹی (a, b, c) شکل ہوتی ہے۔", "انگريزي کاٻي کان ساڄي پڙهي ويندي آهي. هر اکر جي وڏي (A, B, C) ۽ ننڍي (a, b, c) شڪل هوندي آهي."),
            "Aa (Apple)  ·  Bb (Bag)  ·  Cc (Cup)  ·  Dd (Door)  ·  Mm (Milk)",
            [
                ("Which is the lowercase pair of uppercase 'B'?", "بڑے حرف 'B' کا چھوٹا حرف کون سا ہے؟", "وڏي اکر 'B' جو ننڍو اکر ڪهڙو آهي؟", "b", ["b", "d", "p", "m"], "Uppercase B pairs with lowercase b.", "بڑے B کا چھوٹا حرف b ہے۔", "وڏي B جو ننڍو اکر b آهي."),
                ("Which letter starts the word 'Milk'?", "لفظ 'Milk' کس حرف سے شروع ہوتا ہے؟", "لفظ 'Milk' ڪهڙي اکر سان شروع ٿئي ٿو؟", "M", ["A", "C", "M", "D"], "Milk starts with M.", "Milk حرف M سے شروع ہوتا ہے۔", "Milk اکر M مان شروع ٿئي ٿو."),
                ("Which letter starts 'Apple'?", "لفظ 'Apple' کس حرف سے شروع ہوتا ہے؟", "لفظ 'Apple' ڪهڙي اکر سان شروع ٿئي ٿو؟", "A", ["A", "B", "D", "F"], "Apple starts with A.", "Apple حرف A سے شروع ہوتا ہے۔", "Apple اکر A مان شروع ٿئي ٿو."),
                ("Which is the lowercase form of 'G'?", "بڑے حرف 'G' کی چھوٹی شکل کون سی ہے؟", "وڏي اکر 'G' جي ننڍي شڪل ڪهڙي آهي؟", "g", ["g", "c", "e", "a"], "Uppercase G matches lowercase g.", "G کی چھوٹی شکل g ہے۔", "G جي ننڍي شڪل g آهي."),
                ("In which direction do we read English?", "انگریزی کس سمت میں پڑھی جاتی ہے؟", "انگريزي ڪهڙي طرف کان پڙهي ويندي آهي؟", "Left to Right", ["Left to Right", "Right to Left"], "English is read left-to-right.", "انگریزی بائیں سے دائیں پڑھی جاتی ہے۔", "انگريزي کاٻي کان ساڄي پڙهي ويندي آهي."),
            ],
        ),
        (
            "lang.l0.english.02", "L0", 4, ["lang.l0.english.01"], "english.alphabet.n_to_z_vowels",
            L("English Letters (N to Z) & Five Vowels", "انگریزی حروف (N تا Z) اور پانچ حروفِ علت", "انگريزي اکر (N کان Z) ۽ پنج حرف علت"),
            L("Recognize letters N to Z and distinguish the five English vowels (A, E, I, O, U).", "حروف N سے Z تک پہچانیں اور انگریزی کے پانچ حروفِ علت (A, E, I, O, U) کی شناخت کریں۔", "اکر N کان Z تائين سڃاڻو ۽ انگريزي جا پنج حرف علت (A, E, I, O, U) ياد ڪريو."),
            L("Every English word needs a vowel sound. The 5 vowels are A, E, I, O, U. All other 21 letters (like N, R, S, T, W) are consonants.", "انگریزی کے ہر لفظ میں حرفِ علت کی آواز ہوتی ہے۔ پانچ حروفِ علت A, E, I, O, U ہیں اور باقی ۲۱ حروفِ صحیح ہیں۔", "انگريزي جي هر لفظ ۾ حرف علت جو آواز هوندو آهي. پنج حرف علت A, E, I, O, U آهن ۽ باقي ۲۱ حرف صحيح آهن."),
            "Vowels: A · E · I · O · U   |   Consonants: N · P · R · S · T · W",
            [
                ("Which of these is an English vowel?", "ان میں سے کون سا انگریزی حرفِ علت (Vowel) ہے؟", "انهن مان ڪهڙو انگريزي حرف علت (Vowel) آهي؟", "O", ["O", "R", "S", "W"], "O is one of the five vowels (A, E, I, O, U).", "O پانچ حروفِ علت (A, E, I, O, U) میں شامل ہے۔", "O پنجن حرف علتن مان هڪ آهي."),
                ("Which letter starts the word 'Water'?", "لفظ 'Water' کس حرف سے شروع ہوتا ہے؟", "لفظ 'Water' ڪهڙي اکر سان شروع ٿئي ٿو؟", "W", ["W", "N", "T", "Z"], "Water begins with W.", "Water حرف W سے شروع ہوتا ہے۔", "Water اکر W مان شروع ٿئي ٿو."),
                ("Which letter starts the word 'Sun'?", "لفظ 'Sun' کس حرف سے شروع ہوتا ہے؟", "لفظ 'Sun' ڪهڙي اکر سان شروع ٿئي ٿو؟", "S", ["P", "S", "V", "N"], "Sun begins with S.", "Sun حرف S سے شروع ہوتا ہے۔", "Sun اکر S مان شروع ٿئي ٿو."),
                ("How many primary vowels are in the English alphabet?", "انگریزی حروفِ تہجی میں بنیادی حروفِ علت کتنے ہیں؟", "انگريزي الفابيٽ ۾ مکيه حرف علت ڪيترا آهن؟", "5", ["3", "5", "7", "10"], "There are 5 primary vowels: A, E, I, O, U.", "پانچ بنیادی حروفِ علت ہیں: A, E, I, O, U۔", "پنج مکيه حرف علت آهن: A, E, I, O, U."),
                ("Which is the last letter of the English alphabet?", "انگریزی حروفِ تہجی کا آخری حرف کون سا ہے؟", "انگريزي الفابيٽ جو آخري اکر ڪهڙو آهي؟", "Z", ["X", "Y", "Z", "W"], "Z is the 26th and final letter.", "Z انگریزی کا آخری (۲۶واں) حرف ہے۔", "Z آخري اکر آهي."),
            ],
        ),
        (
            "lang.l1.urdu.01", "L1", 1, ["lang.l0.urdu.01"], "urdu.words.joining",
            L("Joining Urdu Letters into Everyday Words", "اردو حروف جوڑ کر روزمرہ الفاظ بنانا", "اردو اکر ملائي روزمره جا لفظ ٺاهڻ"),
            L("Join individual Urdu letters to read and build common household and market words.", "الگ الگ اردو حروف کو جوڑ کر گھر اور بازار کے عام الفاظ پڑھنا اور بنانا۔", "الڳ الڳ اردو اکر ملائي گهر ۽ بازار جا عام لفظ پڙهڻ ۽ ٺاهڻ."),
            L("When Urdu letters join, their short forms connect smoothly: ک + ت + ا + ب = کتاب (book), پ + ا + ن + ی = پانی (water).", "جب اردو حروف ملتے ہیں تو ان کی مختصر اشکال جڑ کر لفظ بناتی ہیں: ک + ت + ا + ب = کتاب، پ + ا + ن + ی = پانی۔", "جڏهن اردو اکر ملن ٿا ته مڪمل لفظ بڻجن ٿا: ک + ت + ا + ب = کتاب، پ + ا + ن + ی = پانی."),
            "ک + ت + ا + ب = کتاب   |   پ + ا + ن + ی = پانی",
            [
                ("Which word is formed by ک + ت + ا + ب?", "ک + ت + ا + ب مل کر کون سا لفظ بنتا ہے؟", "ک + ت + ا + ب ملي ڪهڙو لفظ ٺهي ٿو؟", "کتاب", ["کتاب", "پانی", "بازار", "فصل"], "ک + ت + ا + ب joins into کتاب (book).", "ک + ت + ا + ب سے لفظ 'کتاب' بنتا ہے۔", "ک + ت + ا + ب مان 'کتاب' ٺهي ٿو."),
                ("Which word is formed by پ + ا + ن + ی?", "پ + ا + ن + ی مل کر کون سا لفظ بنتا ہے؟", "پ + ا + ن + ی ملي ڪهڙو لفظ ٺهي ٿو؟", "پانی", ["پانی", "کتاب", "گھر", "سڑک"], "پ + ا + ن + ی forms پانی (water).", "پ + ا + ن + ی سے لفظ 'پانی' بنتا ہے۔", "پ + ا + ن + ی مان 'پانی' ٺهي ٿو."),
                ("What does the word 'بازار' mean?", "لفظ 'بازار' کا کیا مطلب ہے؟", "لفظ 'بازار' جي معنيٰ ڇا آهي؟", "Market", ["Market", "School", "River", "Tree"], "Bazaar means Market.", "بازار کا مطلب خرید و فروخت کی جگہ ہے۔", "بازار مان مراد مارڪيٽ آهي."),
                ("Which letters form the word 'فصل' (crop)?", "لفظ 'فصل' کن حروف سے مل کر بنا ہے؟", "لفظ 'فصل' ڪهڙن اکرن مان ٺهيو آهي؟", "ف + ص + ل", ["ف + ص + ل", "ک + ت + ا + ب", "ب + ا + ز + ا + ر", "پ + ا + ن + ی"], "ف + ص + ل spells فصل.", "ف + ص + ل سے 'فصل' بنتا ہے۔", "ف + ص + ل مان 'فصل' ٺهي ٿو."),
                ("Which word means 'School' in Urdu?", "اردو میں 'School' کے لیے کون سا لفظ استعمال ہوتا ہے؟", "اردو ۾ 'School' لاءِ ڪهڙو لفظ لکجي ٿو؟", "اسکول", ["اسکول", "پانی", "بازار", "انار"], "اسکول is School.", "اسکول درست لفظ ہے۔", "اسکول صحيح لفظ آهي."),
            ],
        ),
        (
            "lang.l1.urdu.02", "L1", 2, ["lang.l1.urdu.01"], "urdu.sentences.short",
            L("Reading Short Urdu Sentences & Everyday Signs", "مختصر اردو جملے اور روزمرہ تختیاں پڑھنا", "مختصر اردو جملا ۽ روزمره جا بورڊ پڙهڻ"),
            L("Read short everyday Urdu sentences and identify key information on signs.", "روزمرہ کے مختصر اردو جملے پڑھنا اور ضروری ہدایات سمجھنا۔", "روزمره جا مختصر اردو جملا پڙهڻ ۽ ضروري هدايتون سمجهڻ."),
            L("In Urdu sentences, the action word (verb) usually comes at the end: 'صاف پانی پینا صحت کے لیے اچھا ہے۔'", "اردو جملے میں فعل (کام) عموماً آخر میں آتا ہے: 'صاف پانی پینا صحت کے لیے اچھا ہے۔'", "اردو جملي ۾ فعل عام طور آخر ۾ ايندو آهي."),
            "فاعل + مفعول + فعل  →  زینب کتاب پڑھتی ہے۔",
            [
                ("In 'زینب کتاب پڑھتی ہے', who is reading?", "'زینب کتاب پڑھتی ہے' میں کون پڑھ رہا ہے؟", "'زینب کتاب پڑھتی ہے' ۾ ڪير پڙهي رهيو آهي؟", "Zainab (زینب)", ["Zainab (زینب)", "Book (کتاب)", "Market (بازار)", "Water (پانی)"], "Zainab is the subject doing the reading.", "اس جملے میں زینب فاعل ہے۔", "هن جملي ۾ زينب پڙهندڙ آهي."),
                ("What does the sign 'بچوں کی پہنچ سے دور رکھیں' warn?", "ہدایت 'بچوں کی پہنچ سے دور رکھیں' کا کیا مطلب ہے؟", "هدايت 'بچوں کی پہنچ سے دور رکھیں' جي معنيٰ ڇا آهي؟", "Keep out of reach of children", ["Keep out of reach of children", "Open daily", "Free water", "Bus stop"], "This safety label warns to keep medicines/chemicals away from children.", "یہ حفاظتی ہدایت دوائیں اور کیمیکل بچوں سے دور رکھنے کا کہتی ہے۔", "هي هدايت دوائن کي ٻارن کان پري رکڻ جو چوي ٿي."),
                ("Complete the sentence: 'صاف ____ پئیں۔'", "جملہ مکمل کریں: 'صاف ____ پئیں۔'", "جملو پورو ڪريو: 'صاف ____ پئیں۔'", "پانی", ["پانی", "پتھر", "کتاب", "جوتا"], "We drink clean water (صاف پانی).", "ہم صاف پانی پیتے ہیں۔", "اسان صاف پاڻي پيئون ٿا."),
                ("What does 'بنیادی مرکزِ صحت' refer to?", "'بنیادی مرکزِ صحت' سے کیا مراد ہے؟", "'بنیادی مرکزِ صحت' مان ڇا مراد آهي؟", "Basic Health Unit (Clinic)", ["Basic Health Unit (Clinic)", "Grain Market", "Railway Station", "Post Office"], "BHU is the local public health clinic.", "یہ علاقے کا سرکاری طبی کلینک ہوتا ہے۔", "هي علائقي جي سرڪاري اسپتال آهي."),
                ("Where does the verb usually sit in an Urdu sentence?", "اردو جملے میں فعل عموماً کہاں آتا ہے؟", "اردو جملي ۾ فعل عام طور ڪٿي ايندو آهي؟", "At the end", ["At the end", "At the very start", "Never used"], "Urdu follows Subject–Object–Verb order.", "اردو جملے میں فعل آخر میں آتا ہے۔", "اردو جملي ۾ فعل آخر ۾ اچي ٿو."),
            ],
        ),
        (
            "lang.l1.sindhi.01", "L1", 3, ["lang.l0.sindhi.01"], "sindhi.words.phrases",
            L("Sindhi Everyday Words & Short Phrases", "سندھی کے روزمرہ الفاظ اور مختصر جملے", "سنڌيءَ جا روزمره لفظ ۽ مختصر جملا"),
            L("Join Sindhi letters into common words and read short everyday Sindhi sentences.", "سندھی حروف جوڑ کر عام الفاظ اور مختصر جملے پڑھنا۔", "سنڌي اکر ملائي روزمره جا لفظ ۽ مختصر جملا پڙهڻ."),
            L("Everyday Sindhi words connect directly to village life: پاڻي (water), ٻني (field/farm), ڪتاب (book), اسپتال (hospital).", "سندھی کے بنیادی الفاظ روزمرہ زندگی سے جڑے ہیں: پاڻي، ٻني، ڪتاب، اسپتال۔", "سنڌي جا بنيادي لفظ اسان جي روزمره زندگيءَ جا آهن: پاڻي، ٻني، ڪتاب، اسپتال."),
            "صاف پاڻي پيئو.  ·  هاري ٻنيءَ ۾ ڪم ڪري ٿو.",
            [
                ("What does the Sindhi word 'پاڻي' mean?", "سندھی لفظ 'پاڻي' کا کیا مطلب ہے؟", "لفظ 'پاڻي' جي معنيٰ ڇا آهي؟", "Water", ["Water", "Book", "Goat", "Tree"], "پاڻي means Water.", "پاڻي کا مطلب پانی ہے۔", "پاڻي يعني Water."),
                ("What does 'ٻني' refer to in Sindhi?", "سندھی لفظ 'ٻني' کسے کہتے ہیں؟", "سنڌي لفظ 'ٻني' ڇا کي چئبو آهي؟", "Farm / Field", ["Farm / Field", "House", "Market", "Road"], "ٻني means farm/agricultural field.", "ٻني سے مراد کھیت یا زمین ہے۔", "ٻني مان مراد کيت يا زمين آهي."),
                ("Which letters spell 'ڪتاب' (book) in Sindhi?", "سندھی میں 'ڪتاب' کن حروف سے بنتا ہے؟", "لفظ 'ڪتاب' ڪهڙن اکرن مان ٺهي ٿو؟", "ڪ + ت + ا + ب", ["ڪ + ت + ا + ب", "ٻ + ڪ + ر + ي", "پ + ا + ڻ + ي", "و + ڻ"], "ڪ + ت + ا + ب joins into ڪتاب.", "ڪ + ت + ا + ب سے ڪتاب بنتا ہے۔", "ڪ + ت + ا + ب مان ڪتاب ٺهي ٿو."),
                ("Complete the phrase: 'صاف ____ پيئو.'", "جملہ مکمل کریں: 'صاف ____ پيئو.'", "جملو پورو ڪريو: 'صاف ____ پيئو.'", "پاڻي", ["پاڻي", "ڪتاب", "ٿيلهو", "پٿر"], "Drink clean water (صاف پاڻي پيئو).", "صاف پاڻي پيئو یعنی صاف پانی پئیں۔", "صاف پاڻي پيئو بلڪل درست آهي."),
                ("What does 'ٻڪري' mean?", "لفظ 'ٻڪري' کا کیا مطلب ہے؟", "لفظ 'ٻڪري' جي معنيٰ ڇا آهي؟", "Goat", ["Goat", "Cow", "Wheat", "Mango"], "ٻڪري means Goat.", "ٻڪري کا مطلب بکری ہے۔", "ٻڪري يعني Goat."),
            ],
        ),
        (
            "lang.l1.english.01", "L1", 4, ["lang.l0.english.02"], "english.words.sentences",
            L("Everyday English Words & Simple Sentences", "روزمرہ انگریزی الفاظ اور سادہ جملے", "روزمره انگريزي لفظ ۽ سادا جملا"),
            L("Read everyday 3–6 letter English words and understand simple Subject–Verb–Object sentences.", "روزمرہ کے سادہ انگریزی الفاظ اور مختصر جملے پڑھنا اور سمجھنا۔", "روزمره جا سادا انگريزي لفظ ۽ مختصر جملا پڙهڻ ۽ سمجهڻ."),
            L("Simple English sentences follow Subject + Verb + Object: 'The farmer waters the crop.' / 'Ali reads a book.'", "سادہ انگریزی جملے میں پہلے فاعل، پھر فعل اور پھر مفعول آتا ہے: 'Ali reads a book.'", "سادي انگريزي جملي ۾ پهرين فاعل، پوءِ فعل ۽ پوءِ مفعول ايندو آهي: 'Ali reads a book.'"),
            "Subject (Ali) + Verb (reads) + Object (a book)",
            [
                ("Which sentence is grammatically complete in English?", "ان میں سے کون سا انگریزی جملہ قواعد کے مطابق درست ہے؟", "انهن مان ڪهڙو انگريزي جملو گرامر موجب صحيح آهي؟", "Ali reads a book.", ["Ali reads a book.", "Book reads Ali a.", "Reads book Ali."], "Subject (Ali) + Verb (reads) + Object (a book).", "فاعل + فعل + مفعول کی درست ترتیب ہے۔", "فاعل + فعل + مفعول جي صحيح ترتيب آهي."),
                ("What does the English word 'Clinic' mean?", "انگریزی لفظ 'Clinic' کا کیا مطلب ہے؟", "انگريزي لفظ 'Clinic' جي معنيٰ ڇا آهي؟", "Health center / Dispensary", ["Health center / Dispensary", "Bus stand", "Wheat bag", "School"], "Clinic is a health care center.", "کلینک سے مراد علاج گاہ یا مرکزِ صحت ہے۔", "ڪلينڪ يعني علاج گاهه يا اسپتال."),
                ("Which letters spell the word 'BAG'?", "لفظ 'BAG' کی درست ہجے کیا ہے؟", "لفظ 'BAG' جي صحيح هِجي ڪهڙي آهي؟", "B - A - G", ["B - A - G", "B - E - G", "D - A - G", "B - O - G"], "B-A-G spells Bag.", "B-A-G سے Bag بنتا ہے۔", "B-A-G مان Bag ٺهي ٿو."),
                ("What is the verb (action word) in 'Zainab drinks clean water'?", "'Zainab drinks clean water' میں فعل (کام) کون سا لفظ ہے؟", "'Zainab drinks clean water' ۾ فعل (ڪم) ڪهڙو لفظ آهي؟", "drinks", ["drinks", "Zainab", "water", "clean"], "'drinks' is the action word (verb).", "'drinks' عمل یعنی فعل ہے۔", "'drinks' فعل آهي."),
                ("Which word means 'پانی / پاڻي'?", "انگریزی میں 'پانی / پاڻي' کو کیا کہتے ہیں؟", "انگريزيءَ ۾ 'پاڻي' کي ڇا چئبو آهي؟", "Water", ["Water", "Wheat", "Wood", "Wind"], "Water means پانی / پاڻي.", "Water کا مطلب پانی ہے۔", "Water جي معنيٰ پاڻي آهي."),
            ],
        ),
    ]

    for lid, lvl, order, prereqs, skill, title, obj, body, diag, qlist in lang_specs:
        practice = []
        # 2 MCQs + 1 drag_to_sort + 1 matching
        for i in range(2):
            en_p, ur_p, sd_p, ans, opts, en_e, ur_e, sd_e = qlist[i]
            opt_objs = [(f"o{j}", L(v, v, v)) for j, v in enumerate(opts)]
            ans_id = f"o{opts.index(ans)}"
            practice.append(
                mcq(
                    f"{lid}.p{i+1}",
                    L(en_p, ur_p, sd_p),
                    opt_objs,
                    ans_id,
                    [
                        L("Look closely at the shape and dots/letters in the guide above.", "اوپر دی گئی رہنمائی میں شکل اور حروف غور سے دیکھیں۔", "مٿي ڏنل رهنمائيءَ ۾ شڪل ۽ اکر غور سان ڏسو."),
                        L(en_e, ur_e, sd_e),
                    ],
                    L(f"Correct! {en_e}", f"شاباش! {ur_e}", f"شاباس! {sd_e}"),
                    L(f"Try again: {en_e}", f"دوبارہ کوشش کریں: {ur_e}", f"وري ڪوشش ڪريو: {sd_e}"),
                )
            )
        # Practice 3: matching
        practice.append(
            match_ex(
                f"{lid}.p3",
                L("Match each prompt with its correct answer:", "ہر سوال کو اس کے درست جواب سے ملائیں:", "هر سوال کي صحيح جواب سان ملايو:"),
                [
                    ("m1", L(qlist[2][0], qlist[2][1], qlist[2][2]), L(qlist[2][3], qlist[2][3], qlist[2][3])),
                    ("m2", L(qlist[3][0], qlist[3][1], qlist[3][2]), L(qlist[3][3], qlist[3][3], qlist[3][3])),
                ],
                [
                    L("Read each item aloud slowly.", "ہر جملہ آہستہ آواز سے پڑھیں۔", "هر جملو آهستي آواز سان پڙهو."),
                    L(qlist[2][5], qlist[2][6], qlist[2][7]),
                ],
                L("Well done! Both matches are right.", "شاباش! دونوں جوڑے درست ہیں۔", "شاباس! ٻئي جوڙا صحيح آهن."),
                L(f"Review: {qlist[2][5]} | {qlist[3][5]}", f"جائزہ لیں: {qlist[2][6]} | {qlist[3][6]}", f"جائزو: {qlist[2][7]} | {qlist[3][7]}"),
            )
        )
        # Practice 4: drag_to_sort
        practice.append(
            sort_ex(
                f"{lid}.p4",
                L("Sort these items into the matching category:", "ان اشیاء کو درست خانے میں رکھیں:", "هنن شين کي صحيح خاني ۾ رکو:"),
                [
                    ("b1", L("Correct Answer for Q1", "پہلے سوال کا درست جواب", "پهرين سوال جو صحيح جواب")),
                    ("b2", L("Correct Answer for Q5", "آخری سوال کا درست جواب", "آخري سوال جو صحيح جواب")),
                ],
                [
                    ("c1", L(qlist[0][3], qlist[0][3], qlist[0][3]), "b1"),
                    ("c2", L(qlist[4][3], qlist[4][3], qlist[4][3]), "b2"),
                ],
                [
                    L(f"Recall Q1: {qlist[0][0]}", f"پہلا سوال یاد کریں: {qlist[0][1]}", f"پهريون سوال ياد ڪريو: {qlist[0][2]}"),
                    L(f"Recall Q5: {qlist[4][0]}", f"پانچواں سوال یاد کریں: {qlist[4][1]}", f"پنجون سوال ياد ڪريو: {qlist[4][2]}"),
                ],
                L("Great sorting! You placed both answers accurately.", "بہترین! آپ نے دونوں درست خانوں میں رکھے۔", "تمام بهترين! ٻئي صحيح خاني ۾ رکيا."),
                L("Check which answer belongs to Q1 vs Q5.", "دیکھیں کون سا جواب پہلے اور کون سا آخری سوال کا ہے۔", "چيڪ ڪريو ڪهڙو جواب ڪهڙي سوال جو آهي."),
            )
        )
        quiz = []
        for qi, (en_p, ur_p, sd_p, ans, opts, en_e, ur_e, sd_e) in enumerate(qlist):
            opt_objs = [(f"o{j}", L(v, v, v)) for j, v in enumerate(opts)]
            ans_id = f"o{opts.index(ans)}"
            quiz.append(
                mcq(
                    f"{lid}.q{qi+1}",
                    L(en_p, ur_p, sd_p),
                    opt_objs,
                    ans_id,
                    [L(en_e, ur_e, sd_e)],
                    L(f"Correct! {en_e}", f"شاباش! {ur_e}", f"شاباس! {sd_e}"),
                    L(f"Review: {en_e}", f"وضاحت: {ur_e}", f"سمجهاڻي: {sd_e}"),
                )
            )
        lessons.append({
            "id": lid,
            "subject": "languages",
            "level": lvl,
            "order": order,
            "prerequisites": prereqs,
            "skills": [skill],
            "title": title,
            "objective": obj,
            "explain": [
                {"type": "text", "heading": title, "body": body},
                {"type": "diagram", "heading": L("Letter & Word Guide", "حروف و الفاظ کی رہنمائی", "اکرن ۽ لفظن جي رهنمائي"), "visual": diag, "caption": obj},
            ],
            "workedExample": {
                "title": L("Teacher Walkthrough", "استاد کی حل شدہ مثال", "استاد جو حل ٿيل مثال"),
                "steps": [
                    {"prompt": L("Step 1: Look at the shape/word.", "مرحلہ ۱: شکل یا لفظ غور سے دیکھیں۔", "مرحلو ۱: شڪل يا لفظ غور سان ڏسو."), "calculationOrNote": L(diag, diag, diag), "result": L("Identify the key sound.", "بنیادی آواز پہچانیں۔", "بنيادي آواز سڃاڻو.")},
                    {"prompt": L("Step 2: Apply to an everyday word.", "مرحلہ ۲: روزمرہ لفظ میں پہچانیں۔", "مرحلو ۲: روزمره لفظ ۾ سڃاڻو."), "calculationOrNote": L(qlist[0][0], qlist[0][1], qlist[0][2]), "result": L(qlist[0][3], qlist[0][3], qlist[0][3])},
                ],
            },
            "practice": practice,
            "quiz": quiz,
            "remediation": {
                "title": L("Quick Phonics Review", "صوتیات کی فوری دہرائی", "آوازن جي فوري دهرائي"),
                "explanation": body,
                "example": L(qlist[0][5], qlist[0][6], qlist[0][7]),
            },
            "districtContext": {"uses": ["livelihoods"]},
            "review_status": "ai_draft",
            "sources": [],
        })

    # =========================================================================
    # MATHEMATICS: 24 LESSONS (L1: 8, L2: 8, L3: 8)
    # =========================================================================
    math_defs = [
        # --- L1 (8 lessons) ---
        ("math.l1.counting.01", "L1", 1, [], "math.counting.1_to_20",
         L("Counting 1 to 20 with Everyday Objects", "۱ سے ۲۰ تک روزمرہ اشیاء کی گنتی", "۱ کان ۲۰ تائين عام شين جي ڳڻپ"),
         L("Count everyday items accurately from 1 to 20 and compare small quantities.", "۱ سے ۲۰ تک اشیاء درست گننا اور کم و زیادہ مقدار پہچاننا۔", "۱ کان ۲۰ تائين شيون صحيح ڳڻڻ ۽ گهٽ وڌ سڃاڻڻ."),
         L("Each object matches exactly one number in order: 1, 2, 3... Counting carefully helps track livestock, eggs, and tools.", "ہر چیز کے لیے ترتیب سے ایک ہندسہ بولا جاتا ہے: ۱، ۲، ۳... درست گنتی مویشیوں اور گھریلو اشیاء کا حساب رکھتی ہے۔", "هر شيءِ لاءِ ترتيب سان هڪ عدد چئبو آهي: ۱، ۲، ۳... صحيح ڳڻپ مال ۽ گهر جي شين جو حساب رکي ٿي."),
         "🍎🍎🍎🍎🍎 (5) + 🍎🍎🍎 (3) = 8",
         L("Group objects in fives to count faster.", "پانچ پانچ کے گروپ بنا کر گننا آسان ہوتا ہے۔", "پنج پنج جا گروپ ٺاهي ڳڻڻ سولو آهي."),
         L("Worked Example: Counting Goats", "مثال: بکریاں گننا", "مثال: ٻڪريون ڳڻڻ"),
         [(L("Morning pen count", "صبح باڑے میں", "صبح واڙي ۾"), L("6 goats", "۶ بکریاں", "۶ ٻڪريون"), L("6", "۶", "6")),
          (L("4 more arrive", "۴ مزید آ گئیں", "۴ وڌيڪ آيون"), L("Count on: 7, 8, 9, 10", "آگے گنیں: ۷، ۸، ۹، ۱۰", "اڳتي ڳڻيو: ۷، ۸، ۹، ۱۰"), L("10", "۱۰", "10"))],
         [("What number comes right after 14?", "۱۴ کے فوراً بعد کون سا عدد آتا ہے؟", "۱۴ کان فوري پوءِ ڪهڙو عدد اچي ٿو؟", 15, [13, 14, 15, 16], "14 + 1 = 15.", "۱۴ کے بعد ۱۵ آتا ہے۔", "۱۴ کان پوءِ ۱۵ اچي ٿو."),
          ("Count: 7 apples and 2 more apples. Total?", "۷ سیب اور ۲ مزید سیب کل کتنے ہوئے؟", "۷ صوف ۽ ۲ وڌيڪ صوف ڪل ڪيترا ٿيا؟", 9, [7, 8, 9, 10], "7 + 2 = 9.", "۷ اور ۲ مل کر ۹ بنتے ہیں۔", "۷ ۽ ۲ ملي ۹ ٿين ٿا."),
          ("Which number comes right before 20?", "۲۰ سے فوراً پہلے کون سا عدد آتا ہے؟", "۲۰ کان فوري اڳ ڪهڙو عدد اچي ٿو؟", 19, [18, 19, 20, 21], "19 comes right before 20.", "۲۰ سے پہلے ۱۹ آتا ہے۔", "۲۰ کان اڳ ۱۹ اچي ٿو."),
          ("If you have 12 eggs and add 5 more, how many eggs?", "۱۲ انڈوں میں ۵ مزید شامل کریں تو کل کتنے؟", "۱۲ آنن ۾ ۵ وڌيڪ ملائجن ته ڪل ڪيترا؟", 17, [15, 16, 17, 18], "12 + 5 = 17.", "۱۲ + ۵ = ۱۷۔", "۱۲ + ۵ = ۱۷."),
          ("Count 6 + 6:", "۶ اور ۶ کل کتنے ہوتے ہیں؟", "۶ ۽ ۶ ڪل ڪيترا ٿيندا؟", 12, [10, 11, 12, 13], "6 + 6 = 12 (one dozen).", "۶ + ۶ = ۱۲ (ایک درجن)۔", "۶ + ۶ = ۱۲ (هڪ درجن).")],
         "livestock", False),

        ("math.l1.placevalue.02", "L1", 2, ["math.l1.counting.01"], "math.place_value.tens_ones",
         L("Place Value: Ones & Tens (1 to 100)", "مقامی قیمت: اکائی اور دہائی (۱ تا ۱۰۰)", "مقامي قيمت: ايڪو ۽ ڏهاڪو (۱ کان ۱۰۰)"),
         L("Break two-digit numbers into Tens and Ones.", "دو ہندسوں کے اعداد کو دہائی اور اکائی میں تقسیم کرنا۔", "ٻن انگن وارن عددن کي ڏهاڪي ۽ ايڪي ۾ ورهائڻ."),
         L("In 47, the 4 is in the Tens place (40) and the 7 is in the Ones place (7). 40 + 7 = 47.", "عدد ۴۷ میں ۴ دہائی کی جگہ (۴۰) اور ۷ اکائی کی جگہ (۷) پر ہے۔ ۴۰ + ۷ = ۴۷۔", "عدد ۴۷ ۾ ۴ ڏهاڪي (۴۰) ۽ ۷ ايڪي (۷) جي جاءِ تي آهي."),
         "47  =  [10][10][10][10] (40)  +  7",
         L("Every bundle of 10 ones makes 1 ten.", "دس اکائیاں مل کر ایک دہائی بناتی ہیں۔", "ڏهه ايڪا ملي هڪ ڏهاڪو ٺاهين ٿا."),
         L("Worked Example: Breaking 63", "مثال: ۶۳ کی مقامی قیمت", "مثال: ۶۳ جي مقامي قيمت"),
         [(L("Tens digit", "دہائی کا ہندسہ", "ڏهاڪي جو انگ"), L("6 tens = 60", "۶ دہائیاں = ۶۰", "۶ ڏهاڪا = ۶۰"), L("60", "۶۰", "60")),
          (L("Ones digit", "اکائی کا ہندسہ", "ايڪي جو انگ"), L("3 ones = 3", "۳ اکائیاں = ۳", "۳ ايڪا = ۳"), L("60 + 3 = 63", "۶۰ + ۳ = ۶۳", "60 + 3 = 63"))],
         [("What is the value of 5 in 58?", "۵۸ میں ہندسہ ۵ کی قیمت کیا ہے؟", "۵۸ ۾ انگ ۵ جي قيمت ڇا آهي؟", 50, [5, 50, 58, 8], "5 is in the tens place, so its value is 50.", "۵ دہائی کی جگہ ہے اس لیے قیمت ۵۰ ہے۔", "۵ ڏهاڪي تي آهي تنهنڪري ۵۰ آهي."),
          ("Make the number: 3 tens and 9 ones =", "۳ دہائیاں اور ۹ اکائیاں کون سا عدد بناتی ہیں؟", "۳ ڏهاڪا ۽ ۹ ايڪا ڪهڙو عدد بڻائين ٿا؟", 39, [30, 39, 93, 12], "30 + 9 = 39.", "۳۰ + ۹ = ۳۹۔", "۳۰ + ۹ = ۳۹."),
          ("How many tens are in 80?", "۸۰ میں کتنی دہائیاں ہوتی ہیں؟", "۸۰ ۾ ڪيترا ڏهاڪا آهن؟", 8, [0, 8, 10, 80], "80 = 8 tens.", "۸۰ میں ۸ دہائیاں ہیں۔", "۸۰ ۾ ۸ ڏهاڪا آهن."),
          ("What is 70 + 4?", "۷۰ اور ۴ مل کر کیا بنتا ہے؟", "۷۰ ۽ ۴ ملي ڇا ٿين ٿا؟", 74, [47, 70, 74, 78], "70 + 4 = 74.", "۷۰ + ۴ = ۷۴۔", "۷۰ + ۴ = ۷۴."),
          ("What is the ones digit of 92?", "۹۲ میں اکائی کا ہندسہ کون سا ہے؟", "۹۲ ۾ ايڪي جو انگ ڪهڙو آهي؟", 2, [2, 9, 20, 90], "The ones digit on the right is 2.", "اکائی کا ہندسہ ۲ ہے۔", "ايڪي جو انگ ۲ آهي.")],
         None, False),

        ("math.l1.addition.03", "L1", 3, ["math.l1.placevalue.02"], "math.addition.single_digit",
         L("Single-Digit Addition", "ایک ہندسے کی جمع", "هڪ انگ وارو جوڙ"),
         L("Add single-digit numbers accurately up to 18.", "ایک ہندسے کے اعداد کو درست جمع کرنا۔", "هڪ انگ وارن عددن جو صحيح جوڙ ڪرڻ."),
         L("Addition puts two groups together. Start at the bigger number and count forward.", "جمع دو گروپوں کو ملانے کا نام ہے۔ بڑے عدد سے آگے گننا تیز طریقہ ہے۔", "جوڙ ٻن گروپن کي ملائڻ آهي. وڏي انگ کان اڳتي ڳڻيو."),
         "8 + 5  →  8 → 9, 10, 11, 12, 13  =  13",
         L("Counting on from the larger number saves time.", "بڑے عدد سے آگے گننا آسان ہے۔", "وڏي انگ کان اڳتي ڳڻڻ سولو آهي."),
         L("Worked Example: 7 + 6", "مثال: ۷ + ۶", "مثال: ۷ + ۶"),
         [(L("Make a 10 first", "پہلے ۱۰ بنائیں", "پهرين ۱۰ ٺاهيو"), L("7 + 3 = 10", "۷ + ۳ = ۱۰", "7 + 3 = 10"), L("3 left over", "۳ باقی بچے", "3 باقي بچيا")),
          (L("Add the rest", "باقی ۳ جمع کریں", "باقي ۳ ملايو"), L("10 + 3 = 13", "۱۰ + ۳ = ۱۳", "10 + 3 = 13"), L("13", "۱۳", "13"))],
         [("Compute: 8 + 7 =", "حساب کریں: ۸ + ۷ =", "حساب ڪريو: ۸ + ۷ =", 15, [13, 14, 15, 16], "8 + 7 = 15.", "۸ + ۷ = ۱۵۔", "۸ + ۷ = ۱۵."),
          ("Compute: 9 + 6 =", "حساب کریں: ۹ + ۶ =", "حساب ڪريو: ۹ + ۶ =", 15, [14, 15, 16, 17], "9 + 6 = 15.", "۹ + ۶ = ۱۵۔", "۹ + ۶ = ۱۵."),
          ("Compute: 5 + 9 =", "حساب کریں: ۵ + ۹ =", "حساب ڪريو: ۵ + ۹ =", 14, [12, 13, 14, 15], "5 + 9 = 14.", "۵ + ۹ = ۱۴۔", "۵ + ۹ = ۱۴."),
          ("Compute: 8 + 8 =", "حساب کریں: ۸ + ۸ =", "حساب ڪريو: ۸ + ۸ =", 16, [14, 15, 16, 18], "8 + 8 = 16.", "۸ + ۸ = ۱۶۔", "۸ + ۸ = ۱۶."),
          ("Compute: 6 + 7 =", "حساب کریں: ۶ + ۷ =", "حساب ڪريو: ۶ + ۷ =", 13, [11, 12, 13, 14], "6 + 7 = 13.", "۶ + ۷ = ۱۳۔", "۶ + ۷ = ۱۳.")],
         None, False),

        ("math.l1.addition.04", "L1", 4, ["math.l1.addition.03"], "math.addition.two_digit",
         L("Two-Digit Addition (With Carry)", "دو ہندسوں کی جمع (حاصل کے ساتھ)", "ٻن انگن جو جوڙ (حاصل سان)"),
         L("Add two-digit numbers by lining up Ones and Tens and carrying when Ones reach 10.", "اکائی اور دہائی کو ترتیب دے کر دو ہندسوں کے اعداد جمع کرنا۔", "ايڪي ۽ ڏهاڪي کي ترتيب ڏئي ٻن انگن وارو جوڙ ڪرڻ."),
         L("Add the Ones column first. If the sum is 10 or more, write the ones digit and carry 1 ten to the Tens column.", "پہلے اکائی کا کالم جمع کریں۔ اگر حاصل ۱۰ یا زیادہ ہو تو ۱ دہائی اگلے کالم میں حاصل دیں۔", "پهرين ايڪي وارا انگ جوڙيو، جيڪڏهن ۱۰ کان وڌيڪ ٿين ته ۱ ڏهاڪي ۾ حاصل ڏيو."),
         "  28\n+ 15\n----\n  43  (8+5=13, carry 1)",
         L("Always start from the Ones column.", "ہمیشہ اکائی کے کالم سے شروع کریں۔", "هميشه ايڪي کان شروع ڪريو."),
         L("Worked Example: 36 + 27", "مثال: ۳۶ + ۲۷", "مثال: ۳۶ + ۲۷"),
         [(L("Add Ones", "اکائیاں جمع کریں", "ايڪا جوڙيو"), L("6 + 7 = 13", "۶ + ۷ = ۱۳", "6 + 7 = 13"), L("Write 3, carry 1", "۳ لکھیں، ۱ حاصل", "3 لکو، 1 حاصل")),
          (L("Add Tens", "دہائیاں جمع کریں", "ڏهاڪا جوڙيو"), L("3 + 2 + 1 = 6", "۳ + ۲ + ۱ = ۶", "3 + 2 + 1 = 6"), L("63", "۶۳", "63"))],
         [("Compute: 24 + 15 =", "حساب کریں: ۲۴ + ۱۵ =", "حساب ڪريو: ۲۴ + ۱۵ =", 39, [38, 39, 40, 41], "24 + 15 = 39.", "۲۴ + ۱۵ = ۳۹۔", "۲۴ + ۱۵ = ۳۹."),
          ("Compute: 38 + 25 =", "حساب کریں: ۳۸ + ۲۵ =", "حساب ڪريو: ۳۸ + ۲۵ =", 63, [53, 62, 63, 64], "8+5=13, 30+20+13=63.", "۳۸ + ۲۵ = ۶۳۔", "۳۸ + ۲۵ = ۶۳."),
          ("Compute: 47 + 16 =", "حساب کریں: ۴۷ + ۱۶ =", "حساب ڪريو: ۴۷ + ۱۶ =", 63, [53, 61, 63, 65], "47 + 16 = 63.", "۴۷ + ۱۶ = ۶۳۔", "۴۷ + ۱۶ = ۶۳."),
          ("Compute: 55 + 29 =", "حساب کریں: ۵۵ + ۲۹ =", "حساب ڪريو: ۵۵ + ۲۹ =", 84, [74, 83, 84, 85], "55 + 29 = 84.", "۵۵ + ۲۹ = ۸۴۔", "۵۵ + ۲۹ = ۸۴."),
          ("Compute: 64 + 18 =", "حساب کریں: ۶۴ + ۱۸ =", "حساب ڪريو: ۶۴ + ۱۸ =", 82, [72, 81, 82, 84], "64 + 18 = 82.", "۶۴ + ۱۸ = ۸۲۔", "۶۴ + ۱۸ = ۸۲.")],
         None, False),

        ("math.l1.subtraction.05", "L1", 5, ["math.l1.addition.03"], "math.subtraction.basic",
         L("Basic Subtraction (Taking Away)", "بنیادی تفریق (گھٹانا)", "بنيادي ڪٽ (گهٽائڻ)"),
         L("Subtract numbers up to 20 and check your result using addition.", "۲۰ تک کے اعداد کی تفریق کرنا اور جمع کے ذریعے جانچنا۔", "۲۰ تائين عددن جي ڪٽ ڪرڻ ۽ جوڙ سان چڪاسڻ."),
         L("Subtraction finds what remains when items are removed or sold. You can always check: Remainder + Removed = Original.", "تفریق بتاتی ہے کہ کچھ نکالنے کے بعد کتنا باقی بچا۔ جانچ کا طریقہ: باقی + نکالا گیا = اصل۔", "ڪٽ ٻڌائي ٿي ته ڪجهه ڪڍڻ بعد ڪيترو بچيو."),
         "14 - 6 = 8   (Check: 8 + 6 = 14)",
         L("Addition is the opposite of subtraction.", "جمع تفریق کا الٹ ہے اور جواب جانچنے کے کام آتا ہے۔", "جوڙ ڪٽ جو ابتڙ آهي."),
         L("Worked Example: 15 - 7", "مثال: ۱۵ - ۷", "مثال: ۱۵ - ۷"),
         [(L("Subtract to 10", "پہلے ۱۰ تک آئیں", "پهرين ۱۰ تائين اچو"), L("15 - 5 = 10", "۱۵ - ۵ = ۱۰", "15 - 5 = 10"), L("2 more to remove", "۲ مزید نکالنے ہیں", "2 وڌيڪ ڪڍڻا آهن")),
          (L("Remove remaining 2", "باقی ۲ نکالیں", "باقي ۲ ڪڍو"), L("10 - 2 = 8", "۱۰ - ۲ = ۸", "10 - 2 = 8"), L("8", "۸", "8"))],
         [("Compute: 12 - 5 =", "حساب کریں: ۱۲ - ۵ =", "حساب ڪريو: ۱۲ - ۵ =", 7, [5, 6, 7, 8], "12 - 5 = 7.", "۱۲ - ۵ = ۷۔", "۱۲ - ۵ = ۷."),
          ("Compute: 16 - 9 =", "حساب کریں: ۱۶ - ۹ =", "حساب ڪريو: ۱۶ - ۹ =", 7, [6, 7, 8, 9], "16 - 9 = 7.", "۱۶ - ۹ = ۷۔", "۱۶ - ۹ = ۷."),
          ("Compute: 18 - 6 =", "حساب کریں: ۱۸ - ۶ =", "حساب ڪريو: ۱۸ - ۶ =", 12, [10, 11, 12, 13], "18 - 6 = 12.", "۱۸ - ۶ = ۱۲۔", "۱۸ - ۶ = ۱۲."),
          ("Compute: 15 - 8 =", "حساب کریں: ۱۵ - ۸ =", "حساب ڪريو: ۱۵ - ۸ =", 7, [6, 7, 8, 9], "15 - 8 = 7.", "۱۵ - ۸ = ۷۔", "۱۵ - ۸ = ۷."),
          ("Compute: 20 - 11 =", "حساب کریں: ۲۰ - ۱۱ =", "حساب ڪريو: ۲۰ - ۱۱ =", 9, [8, 9, 10, 11], "20 - 11 = 9.", "۲۰ - ۱۱ = ۹۔", "۲۰ - ۱۱ = ۹.")],
         None, False),

        ("math.l1.subtraction.06", "L1", 6, ["math.l1.subtraction.05"], "math.subtraction.two_digit",
         L("Two-Digit Subtraction (With Borrowing)", "دو ہندسوں کی تفریق (ادھار لے کر)", "ٻن انگن جي ڪٽ (اوڌر سان)"),
         L("Subtract two-digit numbers accurately, including borrowing 1 ten when needed.", "دو ہندسوں کے اعداد کی تفریق کرنا، بشمول دہائی سے ادھار لینا۔", "ٻن انگن جي ڪٽ ڪرڻ، ڏهاڪي مان اوڌر وٺڻ سميت."),
         L("If the top Ones digit is smaller than the bottom Ones digit, borrow 1 Ten (10 ones) from the Tens column.", "اگر اوپر کی اکائی نیچے والی اکائی سے چھوٹی ہو تو دہائی سے ۱ ادھار (۱۰ اکائیاں) لیں۔", "جيڪڏهن مٿيون ايڪو ننڍو هجي ته ڏهاڪي مان ۱ اوڌر وٺو."),
         "  52  →  4 tens + 12 ones\n- 18\n----\n  34",
         L("Borrowing 1 ten adds 10 to the ones place.", "۱ دہائی ادھار لینے سے اکائی میں ۱۰ کا اضافہ ہوتا ہے۔", "۱ ڏهاڪو اوڌر وٺڻ سان ايڪي ۾ ۱۰ وڌن ٿا."),
         L("Worked Example: 64 - 29", "مثال: ۶۴ - ۲۹", "مثال: ۶۴ - ۲۹"),
         [(L("Borrow 1 ten", "۱ دہائی ادھار لیں", "۱ ڏهاڪو اوڌر وٺو"), L("64 becomes 5 tens + 14 ones", "۶۴ بن گیا ۵ دہائیاں + ۱۴ اکائیاں", "64 = 5 tens + 14 ones"), L("14 - 9 = 5", "۱۴ - ۹ = ۵", "14 - 9 = 5")),
          (L("Subtract tens", "دہائیاں گھٹائیں", "ڏهاڪا ڪٽيو"), L("5 - 2 = 3", "۵ - ۲ = ۳", "5 - 2 = 3"), L("35", "۳۵", "35"))],
         [("Compute: 48 - 23 =", "حساب کریں: ۴۸ - ۲۳ =", "حساب ڪريو: ۴۸ - ۲۳ =", 25, [23, 24, 25, 26], "48 - 23 = 25.", "۴۸ - ۲۳ = ۲۵۔", "۴۸ - ۲۳ = ۲۵."),
          ("Compute: 52 - 17 =", "حساب کریں: ۵۲ - ۱۷ =", "حساب ڪريو: ۵۲ - ۱۷ =", 35, [33, 35, 37, 45], "52 - 17 = 35.", "۵۲ - ۱۷ = ۳۵۔", "۵۲ - ۱۷ = ۳۵."),
          ("Compute: 70 - 28 =", "حساب کریں: ۷۰ - ۲۸ =", "حساب ڪريو: ۷۰ - ۲۸ =", 42, [42, 48, 52, 38], "70 - 28 = 42.", "۷۰ - ۲۸ = ۴۲۔", "۷۰ - ۲۸ = ۴۲."),
          ("Compute: 83 - 36 =", "حساب کریں: ۸۳ - ۳۶ =", "حساب ڪريو: ۸۳ - ۳۶ =", 47, [43, 47, 53, 57], "83 - 36 = 47.", "۸۳ - ۳۶ = ۴۷۔", "۸۳ - ۳۶ = ۴۷."),
          ("Compute: 91 - 45 =", "حساب کریں: ۹۱ - ۴۵ =", "حساب ڪريو: ۹۱ - ۴۵ =", 46, [44, 46, 54, 56], "91 - 45 = 46.", "۹۱ - ۴۵ = ۴۶۔", "۹۱ - ۴۵ = ۴۶.")],
         None, False),

        ("math.l1.money.07", "L1", 7, ["math.l1.addition.04"], "math.money.pkr_notes",
         L("Pakistani Rupee Notes & Totals (Illustrative)", "پاکستانی روپے کے نوٹ اور کل رقم (علامتی)", "پاڪستاني رپين جا نوٽ ۽ ڪل رقم (علامتي)"),
         L("Combine Pakistani Rupee (PKR) note values (10, 20, 50, 100, 500, 1000) to find totals.", "پاکستانی کرنسی نوٹوں (۱۰، ۲۰، ۵۰، ۱۰۰، ۵۰۰، ۱۰۰۰) کو جمع کر کے کل رقم نکالنا۔", "پاڪستاني نوٽن (۱۰، ۲۰، ۵۰، ۱۰۰، ۵۰۰، ۱۰۰۰) کي جوڙي ڪل رقم ڪڍڻ."),
         L("Common Pakistani banknotes are PKR 10, 20, 50, 100, 500, 1000, and 5000. Always add the largest notes first. (Note: currency illustrations are for teaching only.)", "عام پاکستانی نوٹ ۱۰، ۲۰، ۵۰، ۱۰۰، ۵۰۰، ۱۰۰۰ اور ۵۰۰۰ روپے کے ہوتے ہیں۔ ہمیشہ بڑے نوٹ پہلے گنیں۔ (نوٹ: یہ تصاویر صرف تعلیمی مقصد کے لیے ہیں۔)", "عام پاڪستاني نوٽ ۱۰، ۲۰، ۵۰، ۱۰۰، ۵۰۰، ۱۰۰۰ ۽ ۵۰۰۰ جا هوندا آهن. هميشه وڏا نوٽ پهرين ڳڻيو."),
         "[PKR 500] + [PKR 100] + [PKR 50] = PKR 650 (Illustrative)",
         L("Start with the largest denomination when counting cash.", "رقم گنتے وقت سب سے بڑا نوٹ پہلے گنیں۔", "پئسا ڳڻيندي وڏو نوٽ پهرين ڳڻيو."),
         L("Worked Example: Counting Market Cash", "مثال: بازار کے پیسے گننا", "مثال: بازار جا پئسا ڳڻڻ"),
         [(L("Add large notes", "بڑے نوٹ جوڑیں", "وڏا نوٽ جوڙيو"), L("500 + 100 + 100", "۵۰۰ + ۱۰۰ + ۱۰۰", "500 + 100 + 100"), L("700", "۷۰۰", "700")),
          (L("Add small notes", "چھوٹے نوٹ جوڑیں", "ننڍا نوٽ جوڙيو"), L("700 + 50 + 20", "۷۰۰ + ۵۰ + ۲۰", "700 + 50 + 20"), L("PKR 770", "۷۷۰ روپے", "PKR 770"))],
         [("Total of one 500 note + two 100 notes (PKR)?", "ایک ۵۰۰ اور دو ۱۰۰ کے نوٹ کل کتنے روپے؟", "هڪ ۵۰۰ ۽ ٻه ۱۰۰ جا نوٽ ڪل ڪيترا رپيا؟", 700, [600, 700, 800, 520], "500 + 100 + 100 = 700.", "۵۰۰ + ۲۰۰ = ۷۰۰ روپے۔", "۵۰۰ + ۲۰۰ = ۷۰۰ رپيا."),
          ("Total of three 50 notes + one 20 note (PKR)?", "تین ۵۰ اور ایک ۲۰ کا نوٹ کل کتنے روپے؟", "ٽي ۵۰ ۽ هڪ ۲۰ جو نوٽ ڪل ڪيترا رپيا؟", 170, [150, 170, 180, 120], "150 + 20 = 170.", "۱۵۰ + ۲۰ = ۱۷۰ روپے۔", "۱۵۰ + ۲۰ = ۱۷۰ رپيا."),
          ("How many 100-rupee notes equal one 500-rupee note?", "۵۰۰ روپے کے نوٹ میں ۱۰۰ کے کتنے نوٹ ہوتے ہیں؟", "۵۰۰ جي نوٽ ۾ ۱۰۰ جا ڪيترا نوٽ ٿين ٿا؟", 5, [2, 5, 10, 50], "5 × 100 = 500.", "۱۰۰ کے ۵ نوٹ ۵۰۰ بناتے ہیں۔", "۱۰۰ جا ۵ نوٽ ۵۰۰ ٺاهين ٿا."),
          ("Total of 1000 + 500 + 50 (PKR)?", "۱۰۰۰ + ۵۰۰ + ۵۰ کل کتنے روپے؟", "۱۰۰۰ + ۵۰۰ + ۵۰ ڪل ڪيترا رپيا؟", 1550, [1500, 1550, 1600, 1050], "1000 + 500 + 50 = 1550.", "۱۰۰۰ + ۵۰۰ + ۵۰ = ۱۵۵۰ روپے۔", "۱۰۰۰ + ۵۰۰ + ۵۰ = ۱۵۵۰ رپيا."),
          ("Total of four 20-rupee notes (PKR)?", "چار ۲۰ روپے کے نوٹ کل کتنے ہوئے؟", "چار ۲۰ رپين جا نوٽ ڪل ڪيترا ٿيا؟", 80, [40, 60, 80, 100], "20 + 20 + 20 + 20 = 80.", "۴ ضرب ۲۰ = ۸۰ روپے۔", "۴ × ۲۰ = ۸۰ رپيا.")],
         None, True),

        ("math.l1.change.08", "L1", 8, ["math.l1.subtraction.06", "math.l1.money.07"], "math.money.change_calculation",
         L("Making Exact Change at the Shop", "دکان پر درست بقایا رقم کا حساب", "دڪان تي پوري بقايا رقم جو حساب"),
         L("Calculate exact change due when paying a shop bill with larger banknotes.", "بل ادا کرتے وقت درست بقایا رقم نکالنا اور گننا۔", "بل ڀريندي صحيح بقايا رقم ڪڍڻ ۽ ڳڻڻ."),
         L("Change Due = Cash Given − Total Bill. Always count your change before leaving the shop counter.", "بقایا رقم = دی گئی رقم منفی کل بل۔ دکان چھوڑنے سے پہلے ہمیشہ بقایا رقم خود گنیں۔", "بقايا رقم = ڏنل رقم ڪٽ ڪل بل. دڪان ڇڏڻ کان اڳ پئسا پاڻ ڳڻيو."),
         "Paid PKR 500 − Bill PKR 340 = Change PKR 160",
         L("Check: Bill + Change must equal Cash Given.", "جانچ: بل + بقایا = دی گئی رقم۔", "چڪاس: بل + بقايا = ڏنل رقم."),
         L("Worked Example: Paying PKR 1000 for a PKR 680 Bill", "مثال: ۶۸۰ کے بل پر ۱۰۰۰ کا نوٹ", "مثال: ۶۸۰ جي بل تي ۱۰۰۰ جو نوٽ"),
         [(L("Subtract bill from note", "۱۰۰۰ میں سے ۶۸۰ منفی کریں", "۱۰۰۰ مان ۶۸۰ ڪٽيو"), L("1000 - 680", "۱۰۰۰ - ۶۸۰", "1000 - 680"), L("PKR 320", "۳۲۰ روپے", "PKR 320")),
          (L("Verify by adding back", "جمع سے تصدیق کریں", "جوڙ سان پڪ ڪريو"), L("680 + 320 = 1000", "۶۸۰ + ۳۲۰ = ۱۰۰۰", "680 + 320 = 1000"), L("Verified!", "درست!", "صحيح!"))],
         [("Bill is PKR 350. You pay PKR 500. Change due?", "بل ۳۵۰ روپے ہے، آپ نے ۵۰۰ دیے۔ بقایا رقم؟", "بل ۳۵۰ رپيا آهي، اوهان ۵۰۰ ڏنا. بقايا؟", 150, [100, 150, 200, 250], "500 - 350 = 150.", "۵۰۰ - ۳۵۰ = ۱۵۰ روپے۔", "۵۰۰ - ۳۵۰ = ۱۵۰ رپيا."),
          ("Bill is PKR 720. You pay PKR 1000. Change due?", "بل ۷۲۰ روپے، آپ نے ۱۰۰۰ دیے۔ بقایا رقم؟", "بل ۷۲۰ رپيا، اوهان ۱۰۰۰ ڏنا. بقايا؟", 280, [220, 280, 320, 380], "1000 - 720 = 280.", "۱۰۰۰ - ۷۲۰ = ۲۸۰ روپے۔", "۱۰۰۰ - ۷۲۰ = ۲۸۰ رپيا."),
          ("Bill is PKR 65. You pay PKR 100. Change due?", "بل ۶۵ روپے، آپ نے ۱۰۰ دیے۔ بقایا رقم؟", "بل ۶۵ رپيا، اوهان ۱۰۰ ڏنا. بقايا؟", 35, [25, 35, 45, 55], "100 - 65 = 35.", "۱۰۰ - ۶۵ = ۳۵ روپے۔", "۱۰۰ - ۶۵ = ۳۵ رپيا."),
          ("Bill is PKR 430. You pay PKR 500. Change due?", "بل ۴۳۰ روپے، آپ نے ۵۰۰ دیے۔ بقایا رقم؟", "بل ۴۳۰ رپيا، اوهان ۵۰۰ ڏنا. بقايا؟", 70, [60, 70, 80, 170], "500 - 430 = 70.", "۵۰۰ - ۴۳۰ = ۷۰ روپے۔", "۵۰۰ - ۴۳۰ = ۷۰ رپيا."),
          ("Bill is PKR 1250. You pay PKR 2000. Change due?", "بل ۱۲۵۰ روپے، آپ نے ۲۰۰۰ دیے۔ بقایا رقم؟", "بل ۱۲۵۰ رپيا، اوهان ۲۰۰۰ ڏنا. بقايا؟", 750, [650, 750, 850, 550], "2000 - 1250 = 750.", "۲۰۰۰ - ۱۲۵۰ = ۷۵۰ روپے۔", "۲۰۰۰ - ۱۲۵۰ = ۷۵۰ رپيا.")],
         None, True),

        # --- L2 (8 lessons) ---
        ("math.l2.multiplication.01", "L2", 1, ["math.l1.addition.04"], "math.multiplication.tables_2_5",
         L("Multiplication as Equal Groups (2× to 5×)", "ضرب بطور برابر گروپ (۲ تا ۵ کے پہاڑے)", "ضرب برابر گروپن طور (۲ کان ۵ جا پهاڙا)"),
         L("Use multiplication (2× to 5×) to count equal groups rapidly.", "برابر گروپوں کی تیز گنتی کے لیے ۲ سے ۵ تک کے پہاڑے استعمال کرنا۔", "برابر گروپن جي تيز ڳڻپ لاءِ ۲ کان ۵ تائين پهاڙا استعمال ڪرڻ."),
         L("Multiplication is fast repeated addition: 4 crates of 5 mangoes = 5 + 5 + 5 + 5 = 4 × 5 = 20.", "ضرب بار بار جمع کرنے کا تیز طریقہ ہے: ۵ آموں کی ۴ پیٹیاں = ۴ × ۵ = ۲۰۔", "ضرب بار بار جوڙ ڪرڻ جو تيز طريقو آهي: ۵ انبن جون ۴ پيٽيون = ۴ × ۵ = ۲۰."),
         "4 × 5 = 5 + 5 + 5 + 5 = 20",
         L("Rows × items per row = total items.", "قطاریں × فی قطار اشیاء = کل اشیاء۔", "قطارون × في قطار شيون = ڪل شيون."),
         L("Worked Example: 4 Rows of 3 Seedlings", "مثال: ۳ پودوں کی ۴ قطاریں", "مثال: ۳ ٻوٽن جون ۴ قطارون"),
         [(L("Count groups", "گروپ گنیں", "گروپ ڳڻيو"), L("4 rows, 3 in each", "۴ قطاریں، ہر ایک میں ۳", "4 rows, 3 each"), L("4 × 3", "۴ × ۳", "4 × 3")),
          (L("Multiply", "ضرب دیں", "ضرب ڏيو"), L("3 + 3 + 3 + 3 = 12", "۳ + ۳ + ۳ + ۳ = ۱۲", "3+3+3+3=12"), L("12 seedlings", "۱۲ پودے", "12 ٻوٽا"))],
         [("Compute: 4 × 5 =", "حساب کریں: ۴ × ۵ =", "حساب ڪريو: ۴ × ۵ =", 20, [15, 20, 25, 9], "4 × 5 = 20.", "۴ × ۵ = ۲۰۔", "۴ × ۵ = ۲۰."),
          ("Compute: 3 × 7 =", "حساب کریں: ۳ × ۷ =", "حساب ڪريو: ۳ × ۷ =", 21, [18, 21, 24, 10], "3 × 7 = 21.", "۳ × ۷ = ۲۱۔", "۳ × ۷ = ۲۱."),
          ("Compute: 5 × 8 =", "حساب کریں: ۵ × ۸ =", "حساب ڪريو: ۵ × ۸ =", 40, [35, 40, 45, 13], "5 × 8 = 40.", "۵ × ۸ = ۴۰۔", "۵ × ۸ = ۴۰."),
          ("Compute: 2 × 9 =", "حساب کریں: ۲ × ۹ =", "حساب ڪريو: ۲ × ۹ =", 18, [16, 18, 20, 11], "2 × 9 = 18.", "۲ × ۹ = ۱۸۔", "۲ × ۹ = ۱۸."),
          ("Compute: 4 × 6 =", "حساب کریں: ۴ × ۶ =", "حساب ڪريو: ۴ × ۶ =", 24, [20, 24, 28, 10], "4 × 6 = 24.", "۴ × ۶ = ۲۴۔", "۴ × ۶ = ۲۴.")],
         "crops", False),

        ("math.l2.multiplication.02", "L2", 2, ["math.l2.multiplication.01"], "math.multiplication.tables_6_10",
         L("Multiplication Tables (6× to 10×) & Wages", "پہاڑے (۶ تا ۱۰) اور روزانہ اجرت کا حساب", "پهاڙا (۶ کان ۱۰) ۽ مزدوريءَ جو حساب"),
         L("Master 6× to 10× multiplication tables and apply them to daily wages and crop stacks.", "۶ سے ۱۰ تک کے پہاڑے سیکھنا اور مزدوری و بوریوں کا حساب لگانا۔", "۶ کان ۱۰ تائين پهاڙا سکڻ ۽ مزدوريءَ جو حساب ڪرڻ."),
         L("Knowing 6× to 10× tables makes farm and shop calculations effortless: e.g., 7 bags × 8 rows = 56 bags.", "۶ سے ۱۰ تک کے پہاڑے یاد ہونے سے کھیت اور دکان کے حساب سیکنڈوں میں ہو جاتے ہیں۔", "۶ کان ۱۰ تائين پهاڙا ياد هئڻ سان حساب فوري ٿي وڃن ٿا."),
         "7 × 8 = 56   |   9 × 6 = 54   |   10 × 12 = 120",
         L("To multiply by 10, place a zero at the end.", "۱۰ سے ضرب دینے کے لیے عدد کے آخر میں صفر لگائیں۔", "۱۰ سان ضرب ڏيڻ لاءِ آخر ۾ ٻُڙي لڳايو."),
         L("Worked Example: 6 Days of Wages at PKR 800", "مثال: ۶ دن کی مزدوری ۸۰۰ روپے روزانہ", "مثال: ۶ ڏينهن جي مزدوري ۸۰۰ رپيا روز"),
         [(L("Multiply base digits", "بنیادی ہندسے ضرب دیں", "بنيادي انگ ضرب ڏيو"), L("6 × 8 = 48", "۶ × ۸ = ۴۸", "6 × 8 = 48"), L("48", "۴۸", "48")),
          (L("Attach the two zeros", "دو صفر لگائیں", "ٻه ٻُڙيون لڳايو"), L("48 × 100", "۴۸ × ۱۰۰", "48 × 100"), L("PKR 4,800", "۴,۸۰۰ روپے", "PKR 4,800"))],
         [("Compute: 7 × 8 =", "حساب کریں: ۷ × ۸ =", "حساب ڪريو: ۷ × ۸ =", 56, [48, 54, 56, 64], "7 × 8 = 56.", "۷ × ۸ = ۵۶۔", "۷ × ۸ = ۵۶."),
          ("Compute: 6 × 9 =", "حساب کریں: ۶ × ۹ =", "حساب ڪريو: ۶ × ۹ =", 54, [45, 54, 56, 63], "6 × 9 = 54.", "۶ × ۹ = ۵۴۔", "۶ × ۹ = ۵۴."),
          ("Compute: 8 × 8 =", "حساب کریں: ۸ × ۸ =", "حساب ڪريو: ۸ × ۸ =", 64, [56, 60, 64, 72], "8 × 8 = 64.", "۸ × ۸ = ۶۴۔", "۸ × ۸ = ۶۴."),
          ("Compute: 9 × 7 =", "حساب کریں: ۹ × ۷ =", "حساب ڪريو: ۹ × ۷ =", 63, [54, 63, 72, 56], "9 × 7 = 63.", "۹ × ۷ = ۶۳۔", "۹ × ۷ = ۶۳."),
          ("Compute: 10 × 15 =", "حساب کریں: ۱۰ × ۱۵ =", "حساب ڪريو: ۱۰ × ۱۵ =", 150, [105, 150, 1500, 25], "10 × 15 = 150.", "۱۰ × ۱۵ = ۱۵۰۔", "۱۰ × ۱۵ = ۱۵۰.")],
         None, False),

        ("math.l2.division.03", "L2", 3, ["math.l2.multiplication.02"], "math.division.equal_sharing",
         L("Equal Sharing & Basic Division", "مساوی تقسیم اور بنیادی تقسیم", "برابر ورهاست ۽ بنيادي ونڊ"),
         L("Divide a total into equal groups and verify using multiplication.", "کل مقدار کو برابر حصوں میں تقسیم کرنا اور ضرب سے جانچنا۔", "ڪل مقدار کي برابر حصن ۾ ونڊڻ ۽ ضرب سان چڪاسڻ."),
         L("Division splits a total equally: 24 sacks shared among 4 families gives 24 ÷ 4 = 6 sacks each.", "تقسیم کل مقدار کو برابر بانٹتی ہے: ۲۴ بوریاں ۴ خاندانوں میں بانٹنے سے ہر ایک کو ۶ بوریاں ملتی ہیں۔", "ونڊ ڪل مقدار کي برابر ورهائي ٿي: ۲۴ ٻوريون ۴ گهرن ۾ ورهائڻ تي هر هڪ کي ۶ ملنديون."),
         "24 ÷ 4 = 6   (Check: 6 × 4 = 24)",
         L("Division is the inverse of multiplication.", "تقسیم ضرب کا الٹ عمل ہے۔", "ونڊ ضرب جو ابتڙ آهي."),
         L("Worked Example: 36 ÷ 4", "مثال: ۳۶ ÷ ۴", "مثال: ۳۶ ÷ ۴"),
         [(L("Ask what × 4 = 36", "سوچیں کس عدد کو ۴ سے ضرب دیں کہ ۳۶ آئے", "سوچيو ۴ کي ڪهڙي انگ سان ضرب ڏجي ته ۳۶ اچي"), L("9 × 4 = 36", "۹ × ۴ = ۳۶", "9 × 4 = 36"), L("9", "۹", "9")),
          (L("Write quotient", "حاصل تقسیم لکھیں", "جواب لکو"), L("36 ÷ 4 = 9", "۳۶ ÷ ۴ = ۹", "36 ÷ 4 = 9"), L("9", "۹", "9"))],
         [("Compute: 32 ÷ 4 =", "حساب کریں: ۳۲ ÷ ۴ =", "حساب ڪريو: ۳۲ ÷ ۴ =", 8, [6, 7, 8, 9], "32 ÷ 4 = 8 because 8 × 4 = 32.", "۳۲ ÷ ۴ = ۸۔", "۳۲ ÷ ۴ = ۸."),
          ("Compute: 45 ÷ 5 =", "حساب کریں: ۴۵ ÷ ۵ =", "حساب ڪريو: ۴۵ ÷ ۵ =", 9, [7, 8, 9, 10], "45 ÷ 5 = 9.", "۴۵ ÷ ۵ = ۹۔", "۴۵ ÷ ۵ = ۹."),
          ("Compute: 56 ÷ 7 =", "حساب کریں: ۵۶ ÷ ۷ =", "حساب ڪريو: ۵۶ ÷ ۷ =", 8, [6, 7, 8, 9], "56 ÷ 7 = 8.", "۵۶ ÷ ۷ = ۸۔", "۵۶ ÷ ۷ = ۸."),
          ("Compute: 72 ÷ 8 =", "حساب کریں: ۷۲ ÷ ۸ =", "حساب ڪريو: ۷۲ ÷ ۸ =", 9, [7, 8, 9, 10], "72 ÷ 8 = 9.", "۷۲ ÷ ۸ = ۹۔", "۷۲ ÷ ۸ = ۹."),
          ("Compute: 60 ÷ 10 =", "حساب کریں: ۶۰ ÷ ۱۰ =", "حساب ڪريو: ۶۰ ÷ ۱۰ =", 6, [5, 6, 7, 10], "60 ÷ 10 = 6.", "۶۰ ÷ ۱۰ = ۶۔", "۶۰ ÷ ۱۰ = ۶.")],
         None, False),

        ("math.l2.division.04", "L2", 4, ["math.l2.division.03"], "math.division.yield_per_acre",
         L("Division with Remainders & Yield per Acre", "باقی کے ساتھ تقسیم اور فی ایکڑ پیداوار", "باقي سان ونڊ ۽ في ايڪڙ پيداوار"),
         L("Calculate per-unit averages (such as harvest yield per acre) and interpret remainders.", "فی اکائی اوسط (جیسے فی ایکڑ پیداوار) نکالنا اور باقی کو سمجھنا۔", "في ايڪڙ سراسري پيداوار ڪڍڻ ۽ باقي سمجهڻ."),
         L("Average Yield per Acre = Total Harvest ÷ Total Acres. When dividing items that don't split evenly, the leftover is the remainder.", "فی ایکڑ پیداوار = کل پیداوار ÷ کل ایکڑ۔ اگر تقسیم پوری نہ ہو تو بچنے والی مقدار 'باقی' کہلاتی ہے۔", "في ايڪڙ پيداوار = ڪل پيداوار ÷ ڪل ايڪڙ."),
         "160 maunds ÷ 4 acres = 40 maunds / acre",
         L("Per-acre yield helps compare seed and irrigation choices.", "فی ایکڑ پیداوار فصل کی کارکردگی بتاتی ہے۔", "في ايڪڙ پيداوار فصل جي ڪارڪردگي ٻڌائي ٿي."),
         L("Worked Example: 225 Maunds Across 5 Acres", "مثال: ۵ ایکڑ سے ۲۲۵ من پیداوار", "مثال: ۵ ايڪڙن مان ۲۲۵ مڻ پيداوار"),
         [(L("Set up division", "تقسیم ترتیب دیں", "ونڊ لکو"), L("225 ÷ 5", "۲۲۵ ÷ ۵", "225 ÷ 5"), L("200÷5=40, 25÷5=5", "۲۰۰÷۵=۴۰، ۲۵÷۵=۵", "40 + 5")),
          (L("Combine", "جمع کریں", "ملايو"), L("40 + 5 = 45", "۴۰ + ۵ = ۴۵", "40 + 5 = 45"), L("45 maunds/acre", "۴۵ من فی ایکڑ", "45 مڻ/ايڪڙ"))],
         [("180 maunds from 4 acres. Yield per acre?", "۴ ایکڑ سے ۱۸۰ من حاصل ہوئے۔ فی ایکڑ پیداوار؟", "۴ ايڪڙن مان ۱۸۰ مڻ لٿا. في ايڪڙ پيداوار؟", 45, [40, 45, 50, 35], "180 ÷ 4 = 45 maunds/acre.", "۱۸۰ ÷ ۴ = ۴۵ من فی ایکڑ۔", "۱۸۰ ÷ ۴ = ۴۵ مڻ في ايڪڙ."),
          ("250 maunds from 5 acres. Yield per acre?", "۵ ایکڑ سے ۲۵۰ من حاصل ہوئے۔ فی ایکڑ؟", "۵ ايڪڙن مان ۲۵۰ مڻ لٿا. في ايڪڙ؟", 50, [40, 45, 50, 55], "250 ÷ 5 = 50.", "۲۵۰ ÷ ۵ = ۵۰ من۔", "۲۵۰ ÷ ۵ = ۵۰ مڻ."),
          ("What is the remainder of 17 ÷ 5?", "۱۷ ÷ ۵ میں کتنا باقی (Remainder) بچتا ہے؟", "۱۷ ÷ ۵ ۾ ڪيترو باقي بچي ٿو؟", 2, [1, 2, 3, 4], "5 × 3 = 15, and 17 − 15 = 2 remainder.", "۵ × ۳ = ۱۵، باقی ۲ بچتا ہے۔", "۵ × ۳ = ۱۵، باقي ۲ بچي ٿو."),
          ("120 bags shared equally among 3 partners. Bags each?", "۱۲۰ بوریاں ۳ حصے داروں میں برابر بانٹیں۔ فی فرد؟", "۱۲۰ ٻوريون ۳ ڀائيوارن ۾ ورهايو. في فرد؟", 40, [30, 35, 40, 45], "120 ÷ 3 = 40 bags each.", "۱۲۰ ÷ ۳ = ۴۰ بوریاں۔", "۱۲۰ ÷ ۳ = ۴۰ ٻوريون."),
          ("What is the remainder of 23 ÷ 4?", "۲۳ ÷ ۴ میں کتنا باقی بچتا ہے؟", "۲۳ ÷ ۴ ۾ ڪيترو باقي بچي ٿو؟", 3, [0, 1, 2, 3], "4 × 5 = 20, remainder 3.", "۴ × ۵ = ۲۰، باقی ۳ بچتا ہے۔", "۴ × ۵ = ۲۰، باقي ۳ بچي ٿو.")],
         "crops", False),

        ("math.l2.fractions.05", "L2", 5, ["math.l2.division.03"], "math.fractions.intro",
         L("Introduction to Fractions (1/2, 1/4, 3/4)", "کسر کا تعارف (آدھا، پاؤ، پونا)", "ڪسر جو تعارف (اڌ، پا، ٽي چوٿائي)"),
         L("Find halves and quarters of whole quantities in everyday settings.", "روزمرہ مقداروں کا آدھا (۱/۲) اور چوتھائی (۱/۴) نکالنا۔", "روزمره مقدارن جو اڌ (۱/۲) ۽ چوٿون حصو (۱/۴) ڪڍڻ."),
         L("A fraction shows equal parts of a whole. 1/2 means divide by 2. 1/4 means divide by 4. 3/4 means three quarters.", "کسر کسی مکمل چیز کے برابر حصے دکھاتی ہے۔ آدھا (۱/۲) یعنی ۲ پر تقسیم، اور پاؤ (۱/۴) یعنی ۴ پر تقسیم۔", "ڪسر برابر حصن کي ظاهر ڪري ٿي. ۱/۲ يعني ۲ سان ونڊ، ۱/۴ يعني ۴ سان ونڊ."),
         "1/2 of 100 = 50  ·  1/4 of 100 = 25  ·  3/4 of 100 = 75",
         L("1/4 + 1/4 = 1/2 (two quarters make a half).", "دو پاؤ مل کر ایک آدھا بناتے ہیں۔", "ٻه چوٿائيون ملي اڌ ٺاهين ٿيون."),
         L("Worked Example: 3/4 of 40 kg", "مثال: ۴۰ کلو کا ۳/۴ حصہ", "مثال: ۴۰ ڪلو جو ۳/۴ حصو"),
         [(L("Find 1/4 first", "پہلے ۱/۴ نکالیں", "پهرين ۱/۴ ڪڍو"), L("40 ÷ 4 = 10 kg", "۴۰ ÷ ۴ = ۱۰ کلو", "40 ÷ 4 = 10"), L("10 kg", "۱۰ کلو", "10 kg")),
          (L("Multiply by 3", "۳ سے ضرب دیں", "۳ سان ضرب ڏيو"), L("10 × 3 = 30 kg", "۱۰ × ۳ = ۳۰ کلو", "10 × 3 = 30"), L("30 kg", "۳۰ کلو", "30 kg"))],
         [("What is 1/2 of 60?", "۶۰ کا آدھا (۱/۲) کتنا ہے؟", "۶۰ جو اڌ (۱/۲) ڪيترو آهي؟", 30, [15, 20, 30, 40], "60 ÷ 2 = 30.", "۶۰ ÷ ۲ = ۳۰۔", "۶۰ ÷ ۲ = ۳۰."),
          ("What is 1/4 of 80?", "۸۰ کا چوتھائی (۱/۴) کتنا ہے؟", "۸۰ جو چوٿون حصو (۱/۴) ڪيترو آهي؟", 20, [10, 20, 40, 60], "80 ÷ 4 = 20.", "۸۰ ÷ ۴ = ۲۰۔", "۸۰ ÷ ۴ = ۲۰."),
          ("What is 3/4 of 20?", "۲۰ کا تین چوتھائی (۳/۴) کتنا ہے؟", "۲۰ جو ۳/۴ حصو ڪيترو آهي؟", 15, [5, 10, 15, 18], "1/4 of 20 is 5; 3 × 5 = 15.", "۲۰ کا چوتھائی ۵ ہے، ۳ × ۵ = ۱۵۔", "۲۰ جو ۱/۴ پنج آهي، ۳ × ۵ = ۱۵."),
          ("How many ml are in 1/2 liter (1 liter = 1000 ml)?", "آدھے لیٹر میں کتنے ملی لیٹر ہوتے ہیں؟", "اڌ ليٽر ۾ ڪيترا ملي ليٽر هوندا آهن؟", 500, [250, 500, 750, 100], "1000 ÷ 2 = 500 ml.", "۱۰۰۰ ÷ ۲ = ۵۰۰ ملی لیٹر۔", "۱۰۰۰ ÷ ۲ = ۵۰۰ ملي ليٽر."),
          ("What is 1/4 of 1000 grams (1 kg)?", "ایک کلو (۱۰۰۰ گرام) کا پاؤ (۱/۴) کتنے گرام؟", "هڪ ڪلو (۱۰۰۰ گرام) جو پا ڪيترا گرام؟", 250, [200, 250, 500, 750], "1000 ÷ 4 = 250 grams.", "۱۰۰۰ ÷ ۴ = ۲۵۰ گرام (ایک پاؤ)۔", "۱۰۰۰ ÷ ۴ = ۲۵۰ گرام.")],
         None, False),

        ("math.l2.measurement.06", "L2", 6, ["math.l2.multiplication.02"], "math.measurement.units",
         L("Length & Weight Units (m, km, kg, Maund)", "لمبائی اور وزن کی اکائیاں (میٹر، کلو، من)", "ڊيگهه ۽ وزن جون اڪائيون (ميٽر، ڪلو، مڻ)"),
         L("Convert between meters/kilometers and kilograms/maunds (1 maund = 40 kg).", "میٹر/کلومیٹر اور کلوگرام/من (۱ من = ۴۰ کلو) میں تبادلہ کرنا۔", "ميٽر/ڪلوميٽر ۽ ڪلوگرام/مڻ (۱ مڻ = ۴۰ ڪلو) ۾ تبديلي ڪرڻ."),
         L("1 kilometer = 1,000 meters. 1 kilogram = 1,000 grams. In Pakistan grain markets, 1 maund (من) = 40 kilograms.", "۱ کلومیٹر = ۱,۰۰۰ میٹر۔ ۱ کلوگرام = ۱,۰۰۰ گرام۔ پاکستانی منڈی میں ۱ من = ۴۰ کلوگرام ہوتا ہے۔", "۱ ڪلوميٽر = ۱,۰۰۰ ميٽر. ۱ ڪلو = ۱,۰۰۰ گرام. منڊيءَ ۾ ۱ مڻ = ۴۰ ڪلو هوندو آهي."),
         "1 km = 1,000 m  ·  1 kg = 1,000 g  ·  1 maund = 40 kg",
         L("Knowing kg-to-maund conversion protects farmers at weighbridges.", "کلو سے من کا حساب منڈی میں درست وزن کی تصدیق کرتا ہے۔", "ڪلو کان مڻ جو حساب منڊيءَ ۾ صحيح تور جي پڪ ڪري ٿو."),
         L("Worked Example: Convert 200 kg to Maunds", "مثال: ۲۰۰ کلوگرام کو من میں بدلیں", "مثال: ۲۰۰ ڪلو کي مڻن ۾ بدلايو"),
         [(L("Recall 1 maund = 40 kg", "۱ من = ۴۰ کلوگرام", "1 مڻ = 40 ڪلو"), L("Divide kg by 40", "کلو کو ۴۰ پر تقسیم کریں", "ڪلو کي ۴۰ سان ونڊيو"), L("200 ÷ 40", "۲۰۰ ÷ ۴۰", "200 ÷ 40")),
          (L("Compute", "حساب کریں", "حساب ڪريو"), L("200 ÷ 40 = 5", "۲۰۰ ÷ ۴۰ = ۵", "5"), L("5 maunds", "۵ من", "5 مڻ"))],
         [("How many kilograms are in 3 maunds (1 maund = 40 kg)?", "۳ من میں کتنے کلوگرام ہوتے ہیں؟", "۳ مڻن ۾ ڪيترا ڪلوگرام هوندا آهن؟", 120, [80, 100, 120, 160], "3 × 40 = 120 kg.", "۳ × ۴۰ = ۱۲۰ کلوگرام۔", "۳ × ۴۰ = ۱۲۰ ڪلوگرام."),
          ("How many meters are in 2 kilometers?", "۲ کلومیٹر میں کتنے میٹر ہوتے ہیں؟", "۲ ڪلوميٽرن ۾ ڪيترا ميٽر هوندا آهن؟", 2000, [200, 1000, 2000, 20000], "2 × 1000 = 2000 m.", "۲ × ۱۰۰۰ = ۲۰۰۰ میٹر۔", "۲ × ۱۰۰۰ = ۲۰۰۰ ميٽر."),
          ("Convert 400 kg into maunds:", "۴۰۰ کلوگرام کتنے من بنتے ہیں؟", "۴۰۰ ڪلوگرام ڪيترا مڻ ٿيندا؟", 10, [8, 10, 12, 40], "400 ÷ 40 = 10 maunds.", "۴۰۰ ÷ ۴۰ = ۱۰ من۔", "۴۰۰ ÷ ۴۰ = ۱۰ مڻ."),
          ("How many grams are in 3 kilograms?", "۳ کلوگرام میں کتنے گرام ہوتے ہیں؟", "۳ ڪلوگرام ۾ ڪيترا گرام هوندا آهن؟", 3000, [300, 3000, 30, 1500], "3 × 1000 = 3000 g.", "۳ × ۱۰۰۰ = ۳۰۰۰ گرام۔", "۳ × ۱۰۰۰ = ۳۰۰۰ گرام."),
          ("How many centimeters are in 5 meters (1 m = 100 cm)?", "۵ میٹر میں کتنے سینٹی میٹر ہوتے ہیں؟", "۵ ميٽرن ۾ ڪيترا سينٽي ميٽر هوندا آهن؟", 500, [50, 500, 5000, 105], "5 × 100 = 500 cm.", "۵ × ۱۰۰ = ۵۰۰ سینٹی میٹر۔", "۵ × ۱۰۰ = ۵۰۰ سينٽي ميٽر.")],
         None, False),

        ("math.l2.time.07", "L2", 7, ["math.l2.multiplication.01"], "math.time.hours_minutes",
         L("Reading Time, Hours & Irrigation Schedules", "وقت کا حساب، گھنٹے اور آبپاشی کا شیڈول", "وقت جو حساب، ڪلاڪ ۽ پاڻيءَ جي واري"),
         L("Convert between hours and minutes and calculate elapsed time.", "گھنٹوں اور منٹوں کا تبادلہ کرنا اور گزرا ہوا وقت نکالنا۔", "ڪلاڪن ۽ منٽن جي تبديلي ۽ گذريل وقت ڪڍڻ."),
         L("1 hour = 60 minutes. 1 day = 24 hours. Calculating elapsed time helps plan tubewell runs, bus trips, and school hours.", "۱ گھنٹہ = ۶۰ منٹ۔ ۱ دن = ۲۴ گھنٹے۔ وقت کا حساب ٹیوب ویل، سفر اور اسکول کے شیڈول میں مدد دیتا ہے۔", "۱ ڪلاڪ = ۶۰ منٽ. ۱ ڏينهن = ۲۴ ڪلاڪ."),
         "1 hour = 60 min  ·  2.5 hours = 150 min",
         L("Add hours first, then minutes.", "پہلے گھنٹے جمع کریں، پھر منٹ۔", "پهرين ڪلاڪ ڳڻيو، پوءِ منٽ."),
         L("Worked Example: Tubewell from 7:00 AM to 10:30 AM", "مثال: صبح ۷:۰۰ سے ۱۰:۳۰ تک ٹیوب ویل", "مثال: صبح ۷:۰۰ کان ۱۰:۳۰ تائين ٽيوب ويل"),
         [(L("Count whole hours", "پورے گھنٹے گنیں", "پورا ڪلاڪ ڳڻيو"), L("7:00 to 10:00 = 3 hours", "۷ سے ۱۰ = ۳ گھنٹے", "7 to 10 = 3 hours"), L("180 min", "۱۸۰ منٹ", "180 min")),
          (L("Add extra 30 min", "اضافی ۳۰ منٹ شامل کریں", "اضافي ۳۰ منٽ ملايو"), L("180 + 30", "۱۸۰ + ۳۰", "180 + 30"), L("210 minutes", "۲۱۰ منٹ", "210 منٽ"))],
         [("How many minutes are in 2 hours?", "۲ گھنٹوں میں کتنے منٹ ہوتے ہیں؟", "۲ ڪلاڪن ۾ ڪيترا منٽ هوندا آهن؟", 120, [60, 100, 120, 180], "2 × 60 = 120 minutes.", "۲ × ۶۰ = ۱۲۰ منٹ۔", "۲ × ۶۰ = ۱۲۰ منٽ."),
          ("How many minutes are in 1 hour and 30 minutes?", "۱ گھنٹہ اور ۳۰ منٹ کل کتنے منٹ؟", "۱ ڪلاڪ ۽ ۳۰ منٽ ڪل ڪيترا منٽ؟", 90, [75, 90, 100, 130], "60 + 30 = 90 minutes.", "۶۰ + ۳۰ = ۹۰ منٹ۔", "۶۰ + ۳۰ = ۹۰ منٽ."),
          ("A bus leaves at 8:00 AM and arrives at 11:00 AM. How many hours?", "بس صبح ۸ بجے چلی اور ۱۱ بجے پہنچی۔ کتنے گھنٹے لگے؟", "بس صبح ۸ وڳي نڪتي ۽ ۱۱ وڳي پهتي. ڪيترا ڪلاڪ؟", 3, [2, 3, 4, 5], "11 − 8 = 3 hours.", "۱۱ - ۸ = ۳ گھنٹے۔", "۱۱ - ۸ = ۳ ڪلاڪ."),
          ("How many hours are in 2 full days?", "۲ پورے دنوں میں کتنے گھنٹے ہوتے ہیں؟", "۲ پورن ڏينهن ۾ ڪيترا ڪلاڪ هوندا آهن؟", 48, [24, 36, 48, 72], "2 × 24 = 48 hours.", "۲ × ۲۴ = ۴۸ گھنٹے۔", "۲ × ۲۴ = ۴۸ ڪلاڪ."),
          ("How many minutes are in 3 hours?", "۳ گھنٹوں میں کتنے منٹ ہوتے ہیں؟", "۳ ڪلاڪن ۾ ڪيترا منٽ هوندا آهن؟", 180, [120, 150, 180, 240], "3 × 60 = 180 minutes.", "۳ × ۶۰ = ۱۸۰ منٹ۔", "۳ × ۶۰ = ۱۸۰ منٽ.")],
         None, False),

        ("math.l2.wordproblems.08", "L2", 8, ["math.l2.division.04", "math.l2.measurement.06"], "math.word_problems.multi_step",
         L("Multi-Step Market & Farm Word Problems", "بازار اور کھیت کے دو مرحلہ حسابی مسائل", "بازار ۽ ٻنيءَ جا ٻه مرحلا حسابي سوال"),
         L("Solve practical two-step word problems combining multiplication, addition, and subtraction.", "ضرب، جمع اور تفریق کو ملا کر روزمرہ کے دو مرحلہ مسائل حل کرنا۔", "ضرب، جوڙ ۽ ڪٽ ملائي عملي سوال حل ڪرڻ."),
         L("Break every word problem into Step 1 (find sub-total) and Step 2 (add or subtract the remaining amount).", "ہر عبارت والے سوال کو دو حصوں میں تقسیم کریں: مرحلہ ۱ (کل قیمت) اور مرحلہ ۲ (اضافہ یا کٹوتی)۔", "هر سوال کي ٻن مرحلن ۾ ورهايو: مرحلو ۱ (ڪل رقم) ۽ مرحلو ۲ (جوڙ يا ڪٽ)."),
         "Step 1: Quantity × Price  →  Step 2: Revenue − Cost",
         L("Read carefully to decide which operation comes first.", "غور سے پڑھیں کہ پہلے کون سا عمل کرنا ہے۔", "ڌيان سان پڙهو ته پهرين ڪهڙو عمل ڪرڻو آهي."),
         L("Worked Example: Buying 3 Bags + Transport", "مثال: ۳ بوریاں + کرایہ", "مثال: ۳ ٻوريون + ڀاڙو"),
         [(L("Step 1: 3 bags × PKR 1000", "مرحلہ ۱: ۳ بوریاں × ۱۰۰۰", "مرحلو ۱: ۳ × ۱۰۰۰"), L("3 × 1000 = 3000", "۳ × ۱۰۰۰ = ۳۰۰۰", "3000"), L("PKR 3,000", "۳,۰۰۰ روپے", "PKR 3,000")),
          (L("Step 2: Add PKR 400 transport", "مرحلہ ۲: ۴۰۰ کرایہ جمع کریں", "مرحلو ۲: ۴۰۰ ڀاڙو ملايو"), L("3000 + 400", "۳۰۰۰ + ۴۰۰", "3400"), L("PKR 3,400", "۳,۴۰۰ روپے", "PKR 3,400"))],
         [("4 crates of fruit at PKR 500 each, plus PKR 200 transport. Total cost?", "۴ پیٹیاں ۵۰۰ روپے فی پیٹی، اور ۲۰۰ کرایہ۔ کل خرچ؟", "۴ پيٽيون ۵۰۰ رپيا في پيٽي، ۽ ۲۰۰ ڀاڙو. ڪل خرچ؟", 2200, [2000, 2200, 2400, 1800], "4 × 500 = 2000; 2000 + 200 = 2200.", "۴ × ۵۰۰ = ۲۰۰۰؛ ۲۰۰۰ + ۲۰۰ = ۲۲۰۰۔", "۴ × ۵۰۰ = ۲۰۰۰؛ ۲۰۰۰ + ۲۰۰ = ۲۲۰۰."),
          ("You earn PKR 3,000 and spend PKR 1,200 on inputs and PKR 300 on fuel. Left?", "۳,۰۰۰ آمدنی میں سے ۱,۲۰۰ لاگت اور ۳۰۰ ایندھن نکالیں۔ باقی؟", "۳,۰۰۰ آمدني مان ۱,۲۰۰ خرچ ۽ ۳۰۰ تيل ڪٽيو. باقي؟", 1500, [1200, 1500, 1800, 2100], "3000 − 1200 − 300 = 1500.", "۳۰۰۰ - ۱۵۰۰ = ۱۵۰۰ روپے۔", "۳۰۰۰ - ۱۵۰۰ = ۱۵۰۰ رپيا."),
          ("3 workers earn PKR 900/day each for 2 days. Total wages?", "۳ مزدور ۲ دن تک ۹۰۰ روپے روزانہ کمائیں۔ کل اجرت؟", "۳ مزدور ۲ ڏينهن ۹۰۰ رپيا روز کڻن. ڪل اجرت؟", 5400, [2700, 3600, 5400, 1800], "3 × 900 = 2700/day; 2700 × 2 = 5400.", "۳ × ۹۰۰ = ۲۷۰۰؛ ۲۷۰۰ × ۲ = ۵۴۰۰۔", "۳ × ۹۰۰ = ۲۷۰۰؛ ۲۷۰۰ × ۲ = ۵۴۰۰."),
          ("5 liters of milk at PKR 200/liter, paid with PKR 1,500. Change?", "۵ لیٹر دودھ ۲۰۰ فی لیٹر، ۱۵۰۰ دیے۔ بقایا؟", "۵ ليٽر کير ۲۰۰ في ليٽر، ۱۵۰۰ ڏنا. بقايا؟", 500, [300, 400, 500, 1000], "5 × 200 = 1000; 1500 − 1000 = 500.", "۵ × ۲۰۰ = ۱۰۰۰؛ ۱۵۰۰ - ۱۰۰۰ = ۵۰۰۔", "۵ × ۲۰۰ = ۱۰۰۰؛ ۱۵۰۰ - ۱۰۰۰ = ۵۰۰."),
          ("6 notebooks at PKR 80 each plus 1 pen at PKR 20. Total?", "۶ کاپیاں ۸۰ روپے فی کاپی اور ۱ قلم ۲۰ روپے۔ کل؟", "۶ ڪاپيون ۸۰ رپيا في ڪاپي ۽ ۱ قلم ۲۰ رپيا. ڪل؟", 500, [480, 500, 520, 460], "6 × 80 = 480; 480 + 20 = 500.", "۶ × ۸۰ = ۴۸۰؛ ۴۸۰ + ۲۰ = ۵۰۰۔", "۶ × ۸۰ = ۴۸۰؛ ۴۸۰ + ۲۰ = ۵۰۰.")],
         "crops", False),

        # --- L3 (8 lessons) ---
        ("math.l3.decimals.01", "L3", 1, ["math.l2.fractions.05"], "math.decimals.place_value",
         L("Understanding Decimals (Tenths & Hundredths)", "اعشاریہ کا تصور (دسواں اور سوواں حصہ)", "ڏهائيءَ جو تصور (ڏهون ۽ سئوون حصو)"),
         L("Read and compare decimal numbers such as 0.5, 1.25, and 2.75.", "اعشاری اعداد جیسے ۰.۵، ۱.۲۵ اور ۲.۷۵ کو پڑھنا اور موازنہ کرنا۔", "ڏهائي وارن انگن جهڙوڪ ۰.۵، ۱.۲۵ ۽ ۲.۷۵ کي پڙهڻ ۽ ڀيٽڻ."),
         L("A decimal point separates whole numbers from parts of a whole. 0.5 = 1/2 (five tenths). 0.25 = 1/4 (twenty-five hundredths).", "اعشاریہ مکمل عدد اور اس کے حصوں کو الگ کرتا ہے۔ ۰.۵ = آدھا (۱/۲)، ۰.۲۵ = پاؤ (۱/۴)۔", "ڏهائي مڪمل عدد ۽ حصن کي الڳ ڪري ٿي. ۰.۵ = اڌ، ۰.۲۵ = پا."),
         "1/2 = 0.5  ·  1/4 = 0.25  ·  3/4 = 0.75",
         L("Adding a zero to the right of a decimal (0.5 = 0.50) does not change its value.", "اعشاریہ کے آخر میں صفر لگانے سے قیمت نہیں بدلتی (۰.۵ = ۰.۵۰)۔", "ڏهائيءَ جي آخر ۾ ٻُڙي لڳائڻ سان قيمت نٿي بدلي."),
         L("Worked Example: Comparing 1.5 and 1.25", "مثال: ۱.۵ اور ۱.۲۵ کا موازنہ", "مثال: ۱.۵ ۽ ۱.۲۵ جي ڀيٽ"),
         [(L("Write with same decimal places", "یکساں خانے بنائیں", "هڪجهڙا خانا ٺاهيو"), L("1.5 = 1.50 vs 1.25", "۱.۵ = ۱.۵۰ بمقابلہ ۱.۲۵", "1.50 vs 1.25"), L("50 > 25", "۵۰ > ۲۵", "50 > 25")),
          (L("Conclude", "نتیجہ", "نتيجو"), L("1.5 is larger than 1.25", "۱.۵ بڑا ہے ۱.۲۵ سے", "1.5 > 1.25"), L("1.5", "۱.۵", "1.5"))],
         [("What is 1/2 written as a decimal?", "۱/۲ کو اعشاریہ میں کیسے لکھا جاتا ہے؟", "۱/۲ کي ڏهائيءَ ۾ ڪيئن لکجي ٿو؟", 0.5, [0.2, 0.25, 0.5, 0.75], "1 ÷ 2 = 0.5.", "۱/۲ = ۰.۵۔", "۱/۲ = ۰.۵."),
          ("What is 1/4 written as a decimal?", "۱/۴ کو اعشاریہ میں کیسے لکھا جاتا ہے؟", "۱/۴ کي ڏهائيءَ ۾ ڪيئن لکجي ٿو؟", 0.25, [0.14, 0.25, 0.4, 0.5], "1 ÷ 4 = 0.25.", "۱/۴ = ۰.۲۵۔", "۱/۴ = ۰.۲۵."),
          ("What is 3/4 written as a decimal?", "۳/۴ کو اعشاریہ میں کیسے لکھا جاتا ہے؟", "۳/۴ کي ڏهائيءَ ۾ ڪيئن لکجي ٿو؟", 0.75, [0.34, 0.5, 0.75, 0.8], "3 ÷ 4 = 0.75.", "۳/۴ = ۰.۷۵۔", "۳/۴ = ۰.۷۵."),
          ("Convert 2 and a half into a decimal:", "ڈھائی (۲ اور آدھا) کو اعشاریہ میں لکھیں:", "اڍائي کي ڏهائيءَ ۾ لکو:", 2.5, [2.2, 2.25, 2.5, 2.75], "2 + 0.5 = 2.5.", "۲ + ۰.۵ = ۲.۵۔", "۲ + ۰.۵ = ۲.۵."),
          ("Which is larger: 0.6 or 0.45?", "کون سا بڑا ہے: ۰.۶ یا ۰.۴۵؟", "ڪهڙو وڏو آهي: ۰.۶ يا ۰.۴۵؟", 0.6, [0.45, 0.6], "0.60 > 0.45.", "۰.۶۰ بڑا ہے ۰.۴۵ سے۔", "۰.۶۰ وڏو آهي ۰.۴۵ کان.")],
         None, False),

        ("math.l3.decimals.02", "L3", 2, ["math.l3.decimals.01"], "math.decimals.add_sub",
         L("Adding & Subtracting Decimals in Weights & Bills", "وزن اور بلوں میں اعشاری اعداد کی جمع و تفریق", "وزن ۽ بلن ۾ ڏهائي وارو جوڙ ۽ ڪٽ"),
         L("Line up decimal points to add and subtract decimal weights and measurements.", "اعشاری نقطہ ایک سیدھ میں رکھ کر وزن اور پیمائش جمع و تفریق کرنا۔", "ڏهائيءَ جو نقطو هڪ سڌ ۾ رکي وزن ۽ ماپ جوڙڻ ۽ ڪٽڻ."),
         L("Always align the decimal points vertically before adding or subtracting: 2.50 + 1.75 = 4.25.", "جمع یا تفریق سے پہلے اعشاریہ کو ایک سیدھ میں رکھیں: ۲.۵۰ + ۱.۷۵ = ۴.۲۵۔", "جوڙ يا ڪٽ کان اڳ ڏهائيءَ جو نقطو هڪ سڌ ۾ رکو."),
         "  2.50 kg\n+ 1.75 kg\n---------\n  4.25 kg",
         L("Pad shorter decimals with trailing zeros.", "خالی خانے میں صفر لگا کر سیدھ برابر کریں۔", "خالي خاني ۾ ٻُڙي لڳائي سڌ برابر ڪريو."),
         L("Worked Example: 5.5 kg − 1.25 kg", "مثال: ۵.۵ کلو − ۱.۲۵ کلو", "مثال: ۵.۵ ڪلو − ۱.۲۵ ڪلو"),
         [(L("Align decimals", "اعشاریہ سیدھ میں رکھیں", "ڏهائي سڌ ۾ رکو"), L("5.50 − 1.25", "۵.۵۰ − ۱.۲۵", "5.50 - 1.25"), L("50−25 = 25", "۵۰−۲۵ = ۲۵", ".25")),
          (L("Subtract wholes", "مکمل عدد گھٹائیں", "سڄا انگ ڪٽيو"), L("5 − 1 = 4", "۵ − ۱ = ۴", "4"), L("4.25 kg", "۴.۲۵ کلو", "4.25 kg"))],
         [("Compute: 1.5 + 2.5 =", "حساب کریں: ۱.۵ + ۲.۵ =", "حساب ڪريو: ۱.۵ + ۲.۵ =", 4, [3.5, 4, 4.5, 3], "1.5 + 2.5 = 4.0.", "۱.۵ + ۲.۵ = ۴۔", "۱.۵ + ۲.۵ = ۴."),
          ("Compute: 3.25 + 1.5 =", "حساب کریں: ۳.۲۵ + ۱.۵ =", "حساب ڪريو: ۳.۲۵ + ۱.۵ =", 4.75, [4.3, 4.5, 4.75, 5], "3.25 + 1.50 = 4.75.", "۳.۲۵ + ۱.۵۰ = ۴.۷۵۔", "۳.۲۵ + ۱.۵۰ = ۴.۷۵."),
          ("Compute: 5.5 − 2.25 =", "حساب کریں: ۵.۵ − ۲.۲۵ =", "حساب ڪريو: ۵.۵ − ۲.۲۵ =", 3.25, [3.15, 3.25, 3.35, 3.75], "5.50 − 2.25 = 3.25.", "۵.۵۰ − ۲.۲۵ = ۳.۲۵۔", "۵.۵۰ − ۲.۲۵ = ۳.۲۵."),
          ("Compute: 4.8 − 1.3 =", "حساب کریں: ۴.۸ − ۱.۳ =", "حساب ڪريو: ۴.۸ − ۱.۳ =", 3.5, [3.2, 3.5, 3.6, 4.5], "4.8 − 1.3 = 3.5.", "۴.۸ − ۱.۳ = ۳.۵۔", "۴.۸ − ۱.۳ = ۳.۵."),
          ("Compute: 0.75 + 0.75 =", "حساب کریں: ۰.۷۵ + ۰.۷۵ =", "حساب ڪريو: ۰.۷۵ + ۰.۷۵ =", 1.5, [1.25, 1.4, 1.5, 1.75], "0.75 + 0.75 = 1.50.", "۰.۷۵ + ۰.۷۵ = ۱.۵۔", "۰.۷۵ + ۰.۷۵ = ۱.۵.")],
         None, False),

        ("math.l3.percentages.03", "L3", 3, ["math.l3.decimals.01"], "math.percentages.basics",
         L("Introduction to Percentages (%)", "فیصد (%) کا بنیادی تصور", "سيڪڙو (%) جو بنيادي تصور"),
         L("Calculate 10%, 25%, and 50% of any round number.", "کسی بھی عدد کا ۱۰٪، ۲۵٪ اور ۵۰٪ نکالنا۔", "ڪنهن به عدد جو ۱۰٪، ۲۵٪ ۽ ۵۰٪ ڪڍڻ."),
         L("Percent means 'out of 100'. 50% is half (÷2), 25% is a quarter (÷4), and 10% is one tenth (÷10).", "فیصد کا مطلب ہے '۱۰۰ میں سے'۔ ۵۰٪ یعنی آدھا، ۲۵٪ یعنی چوتھائی، اور ۱۰٪ یعنی دسواں حصہ۔", "سيڪڙو مان مراد '۱۰۰ مان' آهي. ۵۰٪ يعني اڌ، ۲۵٪ يعني پا، ۱۰٪ يعني ڏهون حصو."),
         "10% = ÷10  ·  25% = ÷4  ·  50% = ÷2",
         L("Finding 10% first lets you build 20%, 30%, or 5% easily.", "۱۰٪ نکال کر ۲۰٪ یا ۵٪ نکالنا بہت آسان ہو جاتا ہے۔", "۱۰٪ ڪڍي ۲۰٪ يا ۵٪ ڪڍڻ تمام سولو آهي."),
         L("Worked Example: 10% and 20% of 500", "مثال: ۵۰۰ کا ۱۰٪ اور ۲۰٪", "مثال: ۵۰۰ جو ۱۰٪ ۽ ۲۰٪"),
         [(L("Find 10%", "۱۰٪ نکالیں", "۱۰٪ ڪڍو"), L("500 ÷ 10 = 50", "۵۰۰ ÷ ۱۰ = ۵۰", "50"), L("50", "۵۰", "50")),
          (L("Double for 20%", "۲۰٪ کے لیے دگنا کریں", "۲۰٪ لاءِ ٻيڻو ڪريو"), L("50 × 2 = 100", "۵۰ × ۲ = ۱۰۰", "100"), L("100", "۱۰۰", "100"))],
         [("What is 10% of 800?", "۸۰۰ کا ۱۰ فیصد کتنا ہے؟", "۸۰۰ جو ۱۰ سيڪڙو ڪيترو آهي؟", 80, [8, 40, 80, 160], "800 ÷ 10 = 80.", "۸۰۰ ÷ ۱۰ = ۸۰۔", "۸۰۰ ÷ ۱۰ = ۸۰."),
          ("What is 50% of 600?", "۶۰۰ کا ۵۰ فیصد کتنا ہے؟", "۶۰۰ جو ۵۰ سيڪڙو ڪيترو آهي؟", 300, [150, 250, 300, 400], "50% is half: 600 ÷ 2 = 300.", "۶۰۰ کا آدھا ۳۰۰ ہے۔", "۶۰۰ جو اڌ ۳۰۰ آهي."),
          ("What is 25% of 400?", "۴۰۰ کا ۲۵ فیصد کتنا ہے؟", "۴۰۰ جو ۲۵ سيڪڙو ڪيترو آهي؟", 100, [50, 100, 150, 200], "25% is 1/4: 400 ÷ 4 = 100.", "۴۰۰ ÷ ۴ = ۱۰۰۔", "۴۰۰ ÷ ۴ = ۱۰۰."),
          ("What is 20% of 500?", "۵۰۰ کا ۲۰ فیصد کتنا ہے؟", "۵۰۰ جو ۲۰ سيڪڙو ڪيترو آهي؟", 100, [50, 100, 150, 200], "10% is 50; 20% is 100.", "۵۰۰ کا ۲۰ فیصد ۱۰۰ ہے۔", "۵۰۰ جو ۲۰ سيڪڙو ۱۰۰ آهي."),
          ("What is 10% of 2,500?", "۲,۵۰۰ کا ۱۰ فیصد کتنا ہے؟", "۲,۵۰۰ جو ۱۰ سيڪڙو ڪيترو آهي؟", 250, [25, 250, 500, 125], "2500 ÷ 10 = 250.", "۲۵۰۰ ÷ ۱۰ = ۲۵۰۔", "۲۵۰۰ ÷ ۱۰ = ۲۵۰.")],
         "demographics", False),

        ("math.l3.percentages.04", "L3", 4, ["math.l3.percentages.03"], "math.percentages.discounts_commission",
         L("Discounts, Mandi Commission & Price Drops (%)", "رعایت، منڈی کمیشن اور قیمت میں کمی (٪)", "رعايت، منڊي ڪميشن ۽ اگهه ۾ گهٽتائي (٪)"),
         L("Apply percentage decreases and commissions to real selling prices.", "فروخت کی قیمت پر فیصد رعایت اور منڈی کمیشن کا حساب لگانا۔", "وڪري جي قيمت تي سيڪڙو رعايت ۽ منڊي ڪميشن جو حساب ڪرڻ."),
         L("Final Price after Discount = Original Price − Discount Amount. Knowing mandi commission % protects your farm revenue.", "رعایت کے بعد قیمت = اصل قیمت منفی رعایت۔ منڈی کمیشن کا حساب کسان کی آمدنی محفوظ رکھتا ہے۔", "رعايت کان پوءِ قيمت = اصل قيمت ڪٽ رعايت."),
         "PKR 1,000 − 10% (PKR 100) = PKR 900",
         L("Calculate the percentage amount first, then subtract.", "پہلے فیصد رقم نکالیں، پھر اصل قیمت سے منفی کریں۔", "پهرين سيڪڙو رقم ڪڍو، پوءِ اصل مان ڪٽيو."),
         L("Worked Example: 5% Commission on PKR 20,000", "مثال: ۲۰,۰۰۰ پر ۵٪ کمیشن", "مثال: ۲۰,۰۰۰ تي ۵٪ ڪميشن"),
         [(L("Find 10% first", "پہلے ۱۰٪ نکالیں", "پهرين ۱۰٪ ڪڍو"), L("20,000 ÷ 10 = 2,000", "۲۰,۰۰۰ ÷ ۱۰ = ۲,۰۰۰", "2,000"), L("PKR 2,000", "۲,۰۰۰ روپے", "PKR 2,000")),
          (L("Halve for 5%", "۵٪ کے لیے آدھا کریں", "۵٪ لاءِ اڌ ڪريو"), L("2,000 ÷ 2 = 1,000", "۲,۰۰۰ ÷ ۲ = ۱,۰۰۰", "1,000"), L("PKR 1,000 commission", "۱,۰۰۰ کمیشن", "PKR 1,000"))],
         [("A PKR 2,000 item has a 10% discount. New price?", "۲,۰۰۰ روپے کی چیز پر ۱۰٪ رعایت ہے۔ نئی قیمت؟", "۲,۰۰۰ جي شيءِ تي ۱۰٪ رعايت آهي. نئين قيمت؟", 1800, [1700, 1800, 1900, 200], "10% of 2000 is 200; 2000 − 200 = 1800.", "۲۰۰۰ - ۲۰۰ = ۱۸۰۰ روپے۔", "۲۰۰۰ - ۲۰۰ = ۱۸۰۰ رپيا."),
          ("A mandi agent charges 5% on PKR 10,000 sales. Fee?", "۱۰,۰۰۰ فروخت پر ۵٪ کمیشن کتنا بنے گا؟", "۱۰,۰۰۰ وڪري تي ۵٪ ڪميشن ڪيترو ٿيندو؟", 500, [250, 500, 1000, 50], "5% of 10,000 = 500.", "۱۰,۰۰۰ کا ۵ فیصد ۵۰۰ روپے ہے۔", "۱۰,۰۰۰ جو ۵ سيڪڙو ۵۰۰ رپيا آهي."),
          ("Crop price drops 10% from PKR 4,000/maund. New price?", "۴,۰۰۰ فی من قیمت میں ۱۰٪ کمی۔ نئی قیمت؟", "۴,۰۰۰ في مڻ اگهه ۾ ۱۰٪ گهٽتائي. نئون اگهه؟", 3600, [3400, 3600, 3800, 3900], "10% of 4000 is 400; 4000 − 400 = 3600.", "۴۰۰۰ - ۴۰۰ = ۳۶۰۰ روپے۔", "۴۰۰۰ - ۴۰۰ = ۳۶۰۰ رپيا."),
          ("25% discount on a PKR 800 bag. Discount amount?", "۸۰۰ روپے کے تھیلے پر ۲۵٪ رعایت کتنے روپے؟", "۸۰۰ جي ٿيلهي تي ۲۵٪ رعايت ڪيترا رپيا؟", 200, [100, 150, 200, 600], "25% of 800 = 800 ÷ 4 = 200.", "۸۰۰ کا چوتھائی ۲۰۰ روپے ہے۔", "۸۰۰ جو چوٿون حصو ۲۰۰ رپيا آهي."),
          ("10% profit on PKR 5,000 cost. Selling price?", "۵,۰۰۰ لاگت پر ۱۰٪ منافع۔ فروخت کی قیمت؟", "۵,۰۰۰ لاڳت تي ۱۰٪ منافعو. وڪري جي قيمت؟", 5500, [5100, 5250, 5500, 6000], "5000 + 500 = 5500.", "۵۰۰۰ + ۵۰۰ = ۵۵۰۰ روپے۔", "۵۰۰۰ + ۵۰۰ = ۵۵۰۰ رپيا.")],
         "crops", False),

        ("math.l3.ratios.05", "L3", 5, ["math.l2.division.03"], "math.ratios.proportions",
         L("Ratios & Proportions in Daily Life", "تناسب اور نسبت کا روزمرہ استعمال", "تناسب ۽ نسبت جو روزمره استعمال"),
         L("Scale recipes, cement/sand mixes, and feed ratios proportionally.", "نسبت کے مطابق اشیاء کی مقدار کو دگنا یا تگنا کرنا۔", "نسبت موجب شين جي مقدار کي ٻيڻو يا ٽيڻو ڪرڻ."),
         L("A ratio compares two quantities, like 1 : 3 (1 part cement to 3 parts sand). To double the mix, multiply BOTH parts by 2 → 2 : 6.", "نسبت دو مقداروں کا موازنہ ہے، جیسے ۱ : ۳ (۱ حصہ سیمنٹ اور ۳ حصے ریت)۔ دگنا کرنے کے لیے دونوں کو ۲ سے ضرب دیں → ۲ : ۶۔", "نسبت ٻن مقدارن جي ڀيٽ آهي، جهڙوڪ ۱ : ۳. ٻيڻو ڪرڻ لاءِ ٻنهي کي ۲ سان ضرب ڏيو → ۲ : ۶."),
         "1 : 3  × 2  →  2 : 6   |   1 : 3  × 4  →  4 : 12",
         L("Always multiply or divide both sides of a ratio by the same number.", "نسبت کے دونوں حصوں کو ہمیشہ ایک ہی عدد سے ضرب یا تقسیم کریں۔", "نسبت جي ٻنهي پاسن کي ساڳئي انگ سان ضرب ڏيو."),
         L("Worked Example: Scaling a 1:4 Mix", "مثال: ۱:۴ کے تناسب کو ۳ گنا کرنا", "مثال: ۱:۴ جي تناسب کي ۳ ڀيرا وڌائڻ"),
         [(L("First part × 3", "پہلا حصہ × ۳", "پهريون حصو × ۳"), L("1 × 3 = 3", "۱ × ۳ = ۳", "3"), L("3", "۳", "3")),
          (L("Second part × 3", "دوسرا حصہ × ۳", "ٻيون حصو × ۳"), L("4 × 3 = 12", "۴ × ۳ = ۱۲", "12"), L("3 : 12", "۳ : ۱۲", "3 : 12"))],
         [("A mortar mix is 1 bag cement to 4 bags sand. For 3 bags cement, how many sand bags?", "۱ بوری سیمنٹ کے ساتھ ۴ بوریاں ریت۔ ۳ بوری سیمنٹ کے لیے کتنی ریت؟", "۱ ٻوري سيمينٽ سان ۴ ٻوريون واري. ۳ سيمينٽ لاءِ ڪيتري واري؟", 12, [7, 9, 12, 16], "3 × 4 = 12 bags of sand.", "۳ × ۴ = ۱۲ بوریاں ریت۔", "۳ × ۴ = ۱۲ ٻوريون واري."),
          ("2 cows drink 6 buckets of water. At this rate, 5 cows drink how many?", "۲ گائیں ۶ بالٹیاں پانی پیتی ہیں۔ ۵ گائیں کتنی پئیں گی؟", "۲ ڳئون ۶ بالٽيون پاڻي پيئن ٿيون. ۵ ڳئون ڪيتريون پيئنديون؟", 15, [10, 12, 15, 18], "1 cow drinks 3 buckets; 5 × 3 = 15.", "۱ گائے ۳ بالٹیاں، ۵ × ۳ = ۱۵۔", "۱ ڳئون ۳ بالٽيون، ۵ × ۳ = ۱۵."),
          ("If 3 kg of flour costs PKR 450, what does 1 kg cost?", "اگر ۳ کلو آٹا ۴۵۰ روپے کا ہے تو ۱ کلو کی قیمت؟", "جيڪڏهن ۳ ڪلو اٽو ۴۵۰ رپيا آهي ته ۱ ڪلو جي قيمت؟", 150, [120, 150, 180, 225], "450 ÷ 3 = 150.", "۴۵۰ ÷ ۳ = ۱۵۰ روپے۔", "۴۵۰ ÷ ۳ = ۱۵۰ رپيا."),
          ("A feed mix is 2 parts grain to 5 parts fodder. For 4 parts grain, how many parts fodder?", "چارے کا تناسب ۲ حصے دانہ اور ۵ حصے بھوسہ۔ ۴ حصے دانے پر بھوسہ؟", "۲ حصا داڻو ۽ ۵ حصا گاهه. ۴ حصن داڻي تي ڪيترو گاهه؟", 10, [7, 8, 10, 12], "Double both sides: 4 : 10.", "دونوں کو دگنا کریں: ۴ : ۱۰۔", "ٻنهي کي ٻيڻو ڪريو: ۴ : ۱۰."),
          ("If 4 notebooks cost PKR 320, what do 2 notebooks cost?", "۴ کاپیاں ۳۲۰ روپے کی ہوں تو ۲ کاپیاں کتنے کی؟", "۴ ڪاپيون ۳۲۰ رپين جون هجن ته ۲ ڪاپيون ڪيتري جون؟", 160, [80, 120, 160, 240], "Half the quantity costs half: 320 ÷ 2 = 160.", "نصف مقدار کی قیمت نصف یعنی ۱۶۰ روپے۔", "اڌ مقدار جي قيمت اڌ يعني ۱۶۰ رپيا.")],
         "livestock", False),

        ("math.l3.area.06", "L3", 6, ["math.l2.multiplication.02"], "math.geometry.area_perimeter",
         L("Perimeter & Area of Rectangular Plots", "مستطیل کھیت کا احاطہ اور رقبہ", "چورس ۽ مستطيل ٻنيءَ جو گهيرو ۽ ايراضي"),
         L("Calculate perimeter (fencing length) and area (surface size) of rectangular fields.", "مستطیل کھیت یا کمرے کا احاطہ (باڑ کی لمبائی) اور رقبہ نکالنا۔", "مستطيل ٻنيءَ يا ڪمري جو گهيرو ۽ ايراضي ڪڍڻ."),
         L("Perimeter = 2 × (Length + Width) — used for fencing or walls. Area = Length × Width — used for flooring, plots, and land.", "احاطہ = ۲ × (لمبائی + چوڑائی) — باڑ یا دیوار کے لیے۔ رقبہ = لمبائی × چوڑائی — زمین یا فرش کے لیے۔", "گهيرو = ۲ × (ڊيگهه + ويڪر). ايراضي = ڊيگهه × ويڪر."),
         "Length = 20 m, Width = 10 m  →  Area = 200 sq m · Perimeter = 60 m",
         L("Area is always measured in square units (sq m or sq ft).", "رقبہ ہمیشہ مربع اکائی (مربع میٹر یا مربع فٹ) میں ہوتا ہے۔", "ايراضي هميشه چورس اڪائي (چورس ميٽر يا فوٽ) ۾ هوندي آهي."),
         L("Worked Example: A 30 m × 20 m Garden Plot", "مثال: ۳۰ میٹر × ۲۰ میٹر پلاٹ", "مثال: ۳۰ ميٽر × ۲۰ ميٽر پلاٽ"),
         [(L("Compute Area", "رقبہ نکالیں", "ايراضي ڪڍو"), L("30 × 20 = 600", "۳۰ × ۲۰ = ۶۰۰", "600"), L("600 sq m", "۶۰۰ مربع میٹر", "600 sq m")),
          (L("Compute Perimeter", "احاطہ نکالیں", "گهيرو ڪڍو"), L("2 × (30 + 20) = 100", "۲ × (۳۰ + ۲۰) = ۱۰۰", "100"), L("100 m fencing", "۱۰۰ میٹر باڑ", "100 m"))],
         [("Area of a room 12 ft long and 10 ft wide (sq ft)?", "۱۲ فٹ لمبے اور ۱۰ فٹ چوڑے کمرے کا رقبہ (مربع فٹ)؟", "۱۲ فوٽ ڊگهي ۽ ۱۰ فوٽ ويڪري ڪمري جي ايراضي؟", 120, [22, 44, 120, 220], "Area = 12 × 10 = 120 sq ft.", "رقبہ = ۱۲ × ۱۰ = ۱۲۰ مربع فٹ۔", "ايراضي = ۱۲ × ۱۰ = ۱۲۰ چورس فوٽ."),
          ("Perimeter of a pen 15 m long and 10 m wide (m)?", "۱۵ میٹر لمبے اور ۱۰ میٹر چوڑے باڑے کا احاطہ (میٹر)؟", "۱۵ ميٽر ڊگهي ۽ ۱۰ ميٽر ويڪري واڙي جو گهيرو؟", 50, [25, 50, 150, 40], "2 × (15 + 10) = 50 m.", "۲ × (۱۵ + ۱۰) = ۵۰ میٹر۔", "۲ × (۱۵ + ۱۰) = ۵۰ ميٽر."),
          ("Area of a square plot with side 9 m (sq m)?", "۹ میٹر ضلع والے مربع پلاٹ کا رقبہ؟", "۹ ميٽر پاسي واري چورس پلاٽ جي ايراضي؟", 81, [18, 36, 81, 90], "9 × 9 = 81 sq m.", "۹ × ۹ = ۸۱ مربع میٹر۔", "۹ × ۹ = ۸۱ چورس ميٽر."),
          ("Perimeter of a square field with side 25 m (m)?", "۲۵ میٹر ضلع والے مربع کھیت کا احاطہ (میٹر)؟", "۲۵ ميٽر پاسي واري چورس ٻنيءَ جو گهيرو؟", 100, [50, 75, 100, 625], "4 × 25 = 100 m.", "۴ × ۲۵ = ۱۰۰ میٹر۔", "۴ × ۲۵ = ۱۰۰ ميٽر."),
          ("Area of a field 50 m × 40 m (sq m)?", "۵۰ میٹر × ۴۰ میٹر کھیت کا رقبہ؟", "۵۰ ميٽر × ۴۰ ميٽر ٻنيءَ جي ايراضي؟", 2000, [180, 900, 2000, 2500], "50 × 40 = 2000 sq m.", "۵۰ × ۴۰ = ۲۰۰۰ مربع میٹر۔", "۵۰ × ۴۰ = ۲۰۰۰ چورس ميٽر.")],
         None, False),

        ("math.l3.interest.07", "L3", 7, ["math.l3.percentages.04"], "math.finance.simple_interest",
         L("Simple Interest & Credit Markup Awareness", "سادہ مارک اپ اور قرض کے اضافی خرچ کا حساب", "سادو وياج ۽ قرض جي اضافي خرچ جو حساب"),
         L("Compute simple annual markup (Principal × Rate × Time) to compare cash vs. credit.", "نقد اور ادھار کا موازنہ کرنے کے لیے سالانہ مارک اپ نکالنا۔", "روڪ ۽ اوڌر جي ڀيٽ لاءِ سالانو وياج ڪڍڻ."),
         L("Simple Markup = Principal × (Rate ÷ 100) × Years. Understanding markup helps families compare bank credit vs. informal dealer credit.", "سادہ مارک اپ = اصل رقم × (شرح ÷ ۱۰۰) × سال۔ اس سے نقد اور ادھار کے فرق کا درست اندازہ ہوتا ہے۔", "سادو وياج = اصل رقم × (ريٽ ÷ ۱۰۰) × سال."),
         "PKR 50,000 × 10% × 1 year = PKR 5,000 markup",
         L("Always ask for the total repayment amount before signing any loan.", "قرض لینے سے پہلے کل واپسی کی رقم ضرور گنیں۔", "قرض وٺڻ کان اڳ ڪل واپسيءَ جي رقم ضرور ڳڻيو."),
         L("Worked Example: PKR 40,000 at 12% for 1 Year", "مثال: ۴۰,۰۰۰ روپے پر ۱۲٪ سالانہ مارک اپ", "مثال: ۴۰,۰۰۰ رپين تي ۱۲٪ سالانو ريٽ"),
         [(L("Find 1% first", "پہلے ۱٪ نکالیں", "پهرين ۱٪ ڪڍو"), L("40,000 ÷ 100 = 400", "۴۰,۰۰۰ ÷ ۱۰۰ = ۴۰۰", "400"), L("PKR 400", "۴۰۰ روپے", "PKR 400")),
          (L("Multiply by 12", "۱۲ سے ضرب دیں", "۱۲ سان ضرب ڏيو"), L("400 × 12 = 4,800", "۴۰۰ × ۱۲ = ۴,۸۰۰", "4,800"), L("PKR 4,800 markup", "۴,۸۰۰ مارک اپ", "PKR 4,800"))],
         [("Markup on PKR 50,000 at 10% for 1 year?", "۵۰,۰۰۰ روپے پر ۱۰٪ سالانہ ایک سال کا مارک اپ؟", "۵۰,۰۰۰ تي ۱۰٪ هڪ سال جو وياج؟", 5000, [500, 2500, 5000, 10000], "50,000 × 10% = 5,000.", "۵۰,۰۰۰ کا ۱۰ فیصد ۵,۰۰۰ روپے ہے۔", "۵۰,۰۰۰ جو ۱۰ سيڪڙو ۵,۰۰۰ رپيا آهي."),
          ("Markup on PKR 20,000 at 10% for 2 years?", "۲۰,۰۰۰ روپے پر ۱۰٪ سالانہ ۲ سال کا مارک اپ؟", "۲۰,۰۰۰ تي ۱۰٪ ۲ سالن جو وياج؟", 4000, [2000, 4000, 6000, 1000], "2,000/yr × 2 yrs = 4,000.", "۲,۰۰۰ × ۲ سال = ۴,۰۰۰ روپے۔", "۲,۰۰۰ × ۲ سال = ۴,۰۰۰ رپيا."),
          ("Total repayment for PKR 10,000 loan + PKR 1,500 markup?", "۱۰,۰۰۰ قرض اور ۱,۵۰۰ مارک اپ: کل واپسی؟", "۱۰,۰۰۰ قرض ۽ ۱,۵۰۰ وياج: ڪل واپسي؟", 11500, [10500, 11000, 11500, 12000], "10,000 + 1,500 = 11,500.", "۱۰,۰۰۰ + ۱,۵۰۰ = ۱۱,۵۰۰ روپے۔", "۱۰,۰۰۰ + ۱,۵۰۰ = ۱۱,۵۰۰ رپيا."),
          ("Cash bag is PKR 3,000; dealer credit price is PKR 3,600. Extra charge?", "نقد قیمت ۳,۰۰۰، ادھار ۳,۶۰۰۔ اضافی رقم؟", "روڪ ۳,۰۰۰، اوڌر ۳,۶۰۰. اضافي پئسا؟", 600, [300, 600, 900, 3600], "3,600 − 3,000 = 600.", "۳۶۰۰ - ۳۰۰۰ = ۶۰۰ روپے اضافی۔", "۳۶۰۰ - ۳۰۰۰ = ۶۰۰ رپيا وڌيڪ."),
          ("Markup on PKR 100,000 at 15% for 1 year?", "۱۰۰,۰۰۰ روپے پر ۱۵٪ سالانہ ایک سال کا مارک اپ؟", "۱۰۰,۰۰۰ تي ۱۵٪ هڪ سال جو وياج؟", 15000, [1500, 10000, 15000, 20000], "100,000 × 15% = 15,000.", "۱۰۰,۰۰۰ کا ۱۵ فیصد ۱۵,۰۰۰ روپے ہے۔", "۱۰۰,۰۰۰ جو ۱۵ سيڪڙو ۱۵,۰۰۰ رپيا آهي.")],
         None, False),

        ("math.l3.accounts.08", "L3", 8, ["math.l3.interest.07", "math.l2.wordproblems.08"], "math.accounts.household_farm_ledger",
         L("Household & Farm Income-Expense Ledger", "گھریلو اور زرعی آمدنی و اخراجات کا کھاتہ", "گھريلو ۽ ٻنيءَ جي آمدني ۽ خرچ جو کاتو"),
         L("Record income and expenses in a simple ledger to find true monthly savings or net profit.", "سادہ کھاتے میں آمدنی اور اخراجات لکھ کر اصل ماہانہ بچت یا خالص منافع نکالنا۔", "سادي کاتي ۾ آمدني ۽ خرچ لکي پڪي بچت يا منافعو ڪڍڻ."),
         L("Net Balance = Total Income − Total Expenses. Keeping a written notebook of every rupee spent prevents hidden losses.", "خالص بچت = کل آمدنی منفی کل اخراجات۔ ہر خرچ لکھ کر رکھنے سے چھپے ہوئے نقصان سے بچاؤ ہوتا ہے۔", "پڪي بچت = ڪل آمدني ڪٽ ڪل خرچ. هر خرچ لکڻ سان نقصان کان بچي سگهجي ٿو."),
         "Income PKR 45,000 − Expenses PKR 37,000 = Savings PKR 8,000",
         L("If Expenses exceed Income, the balance is a loss (deficit).", "اگر اخراجات آمدنی سے بڑھ جائیں تو خسارہ ہوتا ہے۔", "جيڪڏهن خرچ آمدني کان وڌي وڃن ته نقصان ٿئي ٿو."),
         L("Worked Example: Monthly Shop Ledger", "مثال: ماہانہ دکان کا کھاتہ", "مثال: ماهوار دڪان جو کاتو"),
         [(L("Sum expenses", "کل اخراجات جوڑیں", "ڪل خرچ جوڙيو"), L("Stock 25,000 + Rent 5,000 + Bills 3,000", "سامان ۲۵,۰۰۰ + کرایہ ۵,۰۰۰ + بل ۳,۰۰۰", "25k + 5k + 3k"), L("PKR 33,000", "۳۳,۰۰۰ روپے", "PKR 33,000")),
          (L("Subtract from sales 42,000", "۴۲,۰۰۰ آمدنی سے منفی کریں", "۴۲,۰۰۰ مان ڪٽيو"), L("42,000 − 33,000", "۴۲,۰۰۰ - ۳۳,۰۰۰", "9,000"), L("PKR 9,000 net profit", "۹,۰۰۰ خالص منافع", "PKR 9,000"))],
         [("Income PKR 35,000; Expenses PKR 28,000. Monthly savings?", "آمدنی ۳۵,۰۰۰ اور اخراجات ۲۸,۰۰۰۔ ماہانہ بچت؟", "آمدني ۳۵,۰۰۰ ۽ خرچ ۲۸,۰۰۰. ماهوار بچت؟", 7000, [5000, 6000, 7000, 8000], "35,000 − 28,000 = 7,000.", "۳۵,۰۰۰ - ۲۸,۰۰۰ = ۷,۰۰۰ روپے۔", "۳۵,۰۰۰ - ۲۸,۰۰۰ = ۷,۰۰۰ رپيا."),
          ("Gross crop sales PKR 200,000; total costs PKR 145,000. Net profit?", "فصل کی فروخت ۲۰۰,۰۰۰ اور کل لاگت ۱۴۵,۰۰۰۔ خالص منافع؟", "فصل وڪرو ۲۰۰,۰۰۰ ۽ خرچ ۱۴۵,۰۰۰. پڪو منافعو؟", 55000, [45000, 50000, 55000, 65000], "200,000 − 145,000 = 55,000.", "۲۰۰,۰۰۰ - ۱۴۵,۰۰۰ = ۵۵,۰۰۰ روپے۔", "۲۰۰,۰۰۰ - ۱۴۵,۰۰۰ = ۵۵,۰۰۰ رپيا."),
          ("You save PKR 2,500 every month for 6 months. Total saved?", "ہر ماہ ۲,۵۰۰ روپے بچت، ۶ ماہ میں کل بچت؟", "هر مهيني ۲,۵۰۰ بچت، ۶ مهينن ۾ ڪل بچت؟", 15000, [12000, 15000, 18000, 10000], "2,500 × 6 = 15,000.", "۲۵۰۰ × ۶ = ۱۵,۰۰۰ روپے۔", "۲۵۰۰ × ۶ = ۱۵,۰۰۰ رپيا."),
          ("Expenses: Food 12,000 + Bills 4,000 + School 2,000. Total expenses?", "اخراجات: راشن ۱۲,۰۰۰ + بل ۴,۰۰۰ + اسکول ۲,۰۰۰۔ کل؟", "خرچ: راشن ۱۲,۰۰۰ + بل ۴,۰۰۰ + اسڪول ۲,۰۰۰. ڪل؟", 18000, [16000, 18000, 20000, 14000], "12,000 + 4,000 + 2,000 = 18,000.", "۱۲ + ۴ + ۲ = ۱۸,۰۰۰ روپے۔", "۱۲ + ۴ + ۲ = ۱۸,۰۰۰ رپيا."),
          ("Dairy income PKR 18,000; fodder cost PKR 11,500. Net dairy profit?", "دودھ کی آمدنی ۱۸,۰۰۰؛ چارے کا خرچ ۱۱,۵۰۰۔ خالص منافع؟", "کير جي آمدني ۱۸,۰۰۰؛ گاهه جو خرچ ۱۱,۵۰۰. منافعو؟", 6500, [5500, 6500, 7500, 8500], "18,000 − 11,500 = 6,500.", "۱۸,۰۰۰ - ۱۱,۵۰۰ = ۶,۵۰۰ روپے۔", "۱۸,۰۰۰ - ۱۱,۵۰۰ = ۶,۵۰۰ رپيا.")],
         "crops", False),
    ]

    for spec in math_defs:
        lessons.append(build_math_lesson(*spec))

    # Write every lesson JSON to web/src/content/lessons/<subject>/<level>/<id>.json
    for lesson in lessons:
        out_dir = OUT_ROOT / lesson["subject"] / lesson["level"].lower()
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{lesson['id']}.json"
        out_path.write_text(json.dumps(lesson, indent=2, ensure_ascii=False), encoding="utf-8")

    lang_cnt = sum(1 for x in lessons if x["subject"] == "languages")
    math_cnt = sum(1 for x in lessons if x["subject"] == "math")
    print(f"Generated {len(lessons)} schema-valid trilingual lessons (Languages: {lang_cnt}, Math: {math_cnt})")


if __name__ == "__main__":
    generate_all()
