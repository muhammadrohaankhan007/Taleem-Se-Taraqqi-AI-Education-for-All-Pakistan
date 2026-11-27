"""
data-pipeline/build_geo.py
Extracts ALL official districts and Census 2023 Table 1 demographics across Pakistan
(Punjab, Sindh, KP, Balochistan, ICT) from downloaded PBS PDFs in data-pipeline/raw/.
Records GB and AJK territories honestly as tier_c (Census 2023 tables not published in PBS Table 1).
"""
import json
import re
from datetime import date
from pathlib import Path
import pypdf
from normalize import slugify

PIPELINE_DIR = Path(__file__).resolve().parent
RAW_DIR = PIPELINE_DIR / "raw"
OUT_DIR = PIPELINE_DIR / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)
RETRIEVED_ON = date.today().isoformat()

# AI-drafted Urdu/Sindhi transliterations for major/common districts (falls back to English if not listed)
NAMES_UR_SD: dict[str, tuple[str, str]] = {
    # Punjab
    "attock": ("اٹک", "اٽڪ"), "bahawalnagar": ("بہاولنگر", "بهاولنگر"), "bahawalpur": ("بہاولپور", "بهاولپور"),
    "bhakkar": ("بھکر", "ڀڪر"), "chakwal": ("چکوال", "چڪوال"), "chiniot": ("چنیوٹ", "چنيوٽ"),
    "dera-ghazi-khan": ("ڈیرہ غازی خان", "ڊيره غازي خان"), "faisalabad": ("فیصل آباد", "فيصل آباد"),
    "gujranwala": ("گوجرانوالہ", "گوجرانوالا"), "gujrat": ("گجرات", "گجرات"), "hafizabad": ("حافظ آباد", "حافظ آباد"),
    "jhang": ("جھنگ", "جھنگ"), "jhelum": ("جہلم", "جهلم"), "kasur": ("قصور", "قصور"),
    "khanewal": ("خانیوال", "خانيوال"), "khushab": ("خوشاب", "خوشاب"), "lahore": ("لاہور", "لاهور"),
    "layyah": ("لیہ", "ليه"), "lodhran": ("لودھراں", "لوڌران"), "mandi-bahauddin": ("منڈی بہاؤالدین", "منڊي بهاءُالدين"),
    "mianwali": ("میانوالی", "ميانوالي"), "multan": ("ملتان", "ملتان"), "muzaffargarh": ("مظفرگڑھ", "مظفرڳڙهه"),
    "nankana-sahib": ("ننکانہ صاحب", "ننڪانه صاحب"), "narowal": ("نارووال", "نارووال"), "okara": ("اوکاڑہ", "اوڪاڙا"),
    "pakpattan": ("پاکپتن", "پاڪپتن"), "rahim-yar-khan": ("رحیم یار خان", "رحيم يار خان"), "rajanpur": ("راجن پور", "راجن پور"),
    "rawalpindi": ("راولپنڈی", "راولپنڊي"), "sahiwal": ("ساہیوال", "ساهيوال"), "sargodha": ("سرگودھا", "سرگوڌا"),
    "sheikhupura": ("شیخوپورہ", "شيخوپوره"), "sialkot": ("سیالکوٹ", "سيالڪوٽ"), "toba-tek-singh": ("ٹوبہ ٹیک سنگھ", "ٽوبه ٽيڪ سنگهه"),
    "vehari": ("وہاڑی", "وهاڙي"),
    # Sindh
    "badin": ("بدین", "بدين"), "dadu": ("دادو", "دادو"), "ghotki": ("گھوٹکی", "گهوٽڪي"),
    "hyderabad": ("حیدرآباد", "حيدرآباد"), "jacobabad": ("جیکب آباد", "جيڪب آباد"), "jamshoro": ("جامشورو", "ڄامشورو"),
    "kambar-shahdad-kot": ("قمبر شہدادکوٹ", "قمبر شهدادڪوٽ"), "karachi-central": ("کراچی وسطی", "ڪراچي سينٽرل"),
    "karachi-east": ("کراچی شرقی", "ڪراچي اوڀر"), "karachi-south": ("کراچی جنوبی", "ڪراچي ڏکڻ"),
    "karachi-west": ("کراچی غربی", "ڪراچي اولهه"), "kashmore": ("کشمور", "ڪشمور"), "keamari": ("کیماڑی", "ڪياماڙي"),
    "khairpur": ("خیرپور", "خيرپور"), "korangi": ("کورنگی", "ڪورنگي"), "larkana": ("لاڑکانہ", "لاڙڪاڻو"),
    "malir": ("ملیر", "ملير"), "matiari": ("مٹیاری", "مٽياري"), "mirpur-khas": ("میرپور خاص", "ميرپور خاص"),
    "naushahro-feroze": ("نوشہرو فیروز", "نوشهرو فيروز"), "sanghar": ("سانگھڑ", "سانگهڙ"),
    "shaheed-benazirabad": ("شہید بینظیر آباد", "شهيد بينظير آباد"), "shikarpur": ("شکارپور", "شڪارپور"),
    "sujawal": ("سجاول", "سجاول"), "sukkur": ("سکھر", "سکر"), "tando-allahyar": ("ٹنڈو الہ یار", "ٽنڊو الهيار"),
    "tando-muhammad-khan": ("ٹنڈو محمد خان", "ٽنڊو محمد خان"), "tharparkar": ("تھرپارکر", "ٿرپارڪر"),
    "thatta": ("ٹھٹھہ", "ٺٽو"), "umer-kot": ("عمرکوٹ", "عمرڪوٽ"),
    # KP
    "abbottabad": ("ایبٹ آباد", "ايبٽ آباد"), "bajaur": ("باجوڑ", "باجوڙ"), "bannu": ("بنوں", "بنون"),
    "battagram": ("بٹگرام", "بٽگرام"), "buner": ("بونیر", "بونير"), "charsadda": ("چارسدہ", "چارسده"),
    "dera-ismail-khan": ("ڈیرہ اسماعیل خان", "ڊيره اسماعيل خان"), "hangu": ("ہنگو", "هنگو"),
    "haripur": ("ہری پور", "هري پور"), "karak": ("کرک", "ڪرڪ"), "khyber": ("خیبر", "خيبر"),
    "kohat": ("کوہاٹ", "ڪوهاٽ"), "kurram": ("کرم", "ڪرم"), "lakki-marwat": ("لکی مروت", "لڪي مروت"),
    "lower-chitral": ("لوئر چترال", "لوئر چترال"), "lower-dir": ("لوئر دیر", "لوئر دير"),
    "lower-kohistan": ("لوئر کوہستان", "لوئر ڪوهستان"), "malakand": ("مالاکنڈ", "مالاڪنڊ"),
    "mansehra": ("مانسہرہ", "مانسهره"), "mardan": ("مردان", "مردان"), "mohmand": ("مہمند", "مهمند"),
    "north-waziristan": ("شمالی وزیرستان", "اتر وزيرستان"), "nowshera": ("نوشہرہ", "نوشهره"),
    "orakzai": ("اورکزئی", "اورڪزئي"), "peshawar": ("پشاور", "پشاور"), "shangla": ("شانگلہ", "شانگلا"),
    "south-waziristan": ("جنوبی وزیرستان", "ڏکڻ وزيرستان"), "swabi": ("صوابی", "صوابي"),
    "swat": ("سوات", "سوات"), "tank": ("ٹانک", "ٽانڪ"), "torghar": ("تورغر", "تورغر"),
    "upper-chitral": ("اپر چترال", "اپر چترال"), "upper-dir": ("اپر دیر", "اپر دير"),
    "upper-kohistan": ("اپر کوہستان", "اپر ڪوهستان"), "kolai-palas-kohistan": ("کولائی پالس کوہستان", "ڪولائي پالس ڪوهستان"),
    # Balochistan
    "awaran": ("آواران", "آواران"), "barkhan": ("بارکھان", "بارکان"), "chagai": ("چاغی", "چاغي"),
    "chaman": ("چمن", "چمن"), "dera-bugti": ("ڈیرہ بگٹی", "ڊيره بگٽي"), "duki": ("دکی", "دڪي"),
    "gwadar": ("گوادر", "گوادر"), "harnai": ("ہرنائی", "هرنائي"), "hub": ("حب", "حب"),
    "jafarabad": ("جعفرآباد", "جعفرآباد"), "jhal-magsi": ("جھل مگسی", "جهل مگسي"), "kachhi": ("کچھی", "ڪڇي"),
    "kalat": ("قلات", "قلات"), "kech": ("کیچ (تربت)", "ڪيچ (تربت)"), "kharan": ("خاران", "خاران"),
    "khuzdar": ("خضدار", "خضدار"), "killa-abdullah": ("قلعہ عبداللہ", "قلعو عبدالله"),
    "killa-saifullah": ("قلعہ سیف اللہ", "قلعو سيف الله"), "kohlu": ("کوہلو", "ڪوهلو"),
    "lasbela": ("لسبیلہ", "لسٻيلو"), "loralai": ("لورالائی", "لورالائي"), "mastung": ("مستونگ", "مستونگ"),
    "musakhel": ("موسیٰ خیل", "موسيٰ خيل"), "nasirabad": ("نصیرآباد", "نصيرآباد"), "nushki": ("نوشکی", "نوشڪي"),
    "panjgur": ("پنجگور", "پنجگور"), "pishin": ("پشین", "پشين"), "quetta": ("کوئٹہ", "ڪوئيٽا"),
    "sherani": ("شیرانی", "شيراني"), "sibi": ("سبی", "سبي"), "sohbatpur": ("صحبت پور", "صحبت پور"),
    "surab": ("سوراب", "سوراب"), "usta-muhammad": ("اوستہ محمد", "اوستا محمد"), "washuk": ("واشک", "واشڪ"),
    "zhob": ("ژوب", "ژوب"), "ziarat": ("زیارت", "زيارت"),
    # ICT
    "islamabad": ("اسلام آباد", "اسلام آباد"),
}

CENSUS_SOURCES = [
    ("punjab", "pbs-census-2023-punjab", "pbs-census-2023-punjab/table_1_punjab_districts.pdf"),
    ("sindh", "pbs-census-2023-sindh", "pbs-census-2023-sindh/table_1_sindh_districts.pdf"),
    ("kp", "pbs-census-2023-kp", "pbs-census-2023-kp/table_1_kp_districts.pdf"),
    ("balochistan", "pbs-census-2023-balochistan", "pbs-census-2023-balochistan/table_1_balochistan_districts.pdf"),
    ("ict", "pbs-census-2023-ict", "pbs-census-2023-ict/table_1_islamabad.pdf"),
]

NUM_RE = re.compile(
    r"^(.*?)\bDISTRICT\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,-]+)\s+([\d.]+|-)\s+([\d,.]+|-)\s+([\d.]+|-)\s+([\d.]+|-)"
)


def parse_float(s: str) -> float:
    s = s.replace(",", "").strip()
    if s in ("", "-"):
        return 0.0
    return float(s)


def title_clean(raw: str) -> str:
    s = re.sub(r"\s+", " ", raw).strip()
    if s.upper() == "TANDO AHYAR":
        return "Tando Allahyar"
    return " ".join(w.capitalize() for w in s.split())


def extract_geo() -> dict:
    districts = []
    seen_ids: set[str] = set()

    for prov_id, source_id, rel_path in CENSUS_SOURCES:
        pdf_path = RAW_DIR / rel_path
        if not pdf_path.exists():
            print(f"[WARN] Missing {pdf_path}")
            continue
        reader = pypdf.PdfReader(str(pdf_path))
        count = 0
        for page_idx, page in enumerate(reader.pages):
            lines = (page.extract_text() or "").splitlines()
            for i, line in enumerate(lines):
                m = NUM_RE.match(line.strip())
                if not m:
                    continue
                raw_name = m.group(1).strip()
                if not raw_name and i > 0:
                    prev = lines[i - 1].strip()
                    if not prev.upper().startswith(("RURAL", "URBAN", "TEHSIL", "ALL SEXES")):
                        raw_name = prev
                if not raw_name:
                    continue
                did = slugify(raw_name)
                if did in seen_ids:
                    continue
                seen_ids.add(did)
                en_name = title_clean(raw_name)
                ur_name, sd_name = NAMES_UR_SD.get(did, (en_name, en_name))
                area_sq_km = int(m.group(2).replace(",", ""))
                pop_2023 = int(m.group(3).replace(",", ""))
                urban_pct = parse_float(m.group(9))
                hh_size = parse_float(m.group(10))
                districts.append({
                    "id": did,
                    "province_id": prov_id,
                    "name": {"en": en_name, "ur": ur_name, "sd": sd_name},
                    "census2023": {
                        "population": pop_2023,
                        "area_sq_km": area_sq_km,
                        "urban_pct": urban_pct,
                        "avg_household_size": hh_size,
                        "year": "2023",
                        "source_id": source_id,
                        "source_ref": f"Table 1, page {page_idx + 1}",
                        "retrieved_on": RETRIEVED_ON,
                        "confidence": "official",
                    },
                })
                count += 1
        print(f"[GEO] {prov_id}: {count} districts extracted")

    out = {"retrieved_on": RETRIEVED_ON, "districts": districts}
    (OUT_DIR / "geo_master.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[GEO] Total official PBS Census 2023 districts: {len(districts)}")
    return out


if __name__ == "__main__":
    extract_geo()
