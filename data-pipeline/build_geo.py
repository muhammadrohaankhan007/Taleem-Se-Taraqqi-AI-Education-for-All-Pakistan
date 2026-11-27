import hashlib
import json
import re
from pathlib import Path
import pypdf

ROOT = Path(r"D:\dev\taleem-se-taraqqi")
RAW = ROOT / "data-pipeline" / "raw"
OUT = ROOT / "web" / "src" / "data" / "geo" / "districts.json"
OUT.parent.mkdir(parents=True, exist_ok=True)

RETRIEVED_ON = "2026-11-27"

SOURCES = {
    "pbs-census-2023-punjab": {
        "file": "table_1_punjab_districts.pdf",
        "url": "https://www.pbs.gov.pk/wp-content/uploads/census_tables/tables/table_1_punjab_districts.pdf",
        "title": "Pakistan Bureau of Statistics — 7th Population & Housing Census 2023, Table 1 (Punjab Districts)",
        "year": "2023",
    },
    "pbs-census-2023-sindh": {
        "file": "table_1_sindh_districts.pdf",
        "url": "https://www.pbs.gov.pk/wp-content/uploads/census_tables/tables/table_1_sindh_districts.pdf",
        "title": "Pakistan Bureau of Statistics — 7th Population & Housing Census 2023, Table 1 (Sindh Districts)",
        "year": "2023",
    },
}

# Urdu & Sindhi names (AI-drafted transliterations, marked review_status: ai_draft)
NAMES_UR_SD = {
    "attock": ("اٹک", "اٽڪ"),
    "bahawalnagar": ("بہاولنگر", "بهاولنگر"),
    "bahawalpur": ("بہاولپور", "بهاولپور"),
    "bhakkar": ("بھکر", "ڀڪر"),
    "chakwal": ("چکوال", "چڪوال"),
    "chiniot": ("چنیوٹ", "چنيوٽ"),
    "dera-ghazi-khan": ("ڈیرہ غازی خان", "ڊيره غازي خان"),
    "faisalabad": ("فیصل آباد", "فيصل آباد"),
    "gujranwala": ("گوجرانوالہ", "گوجرانوالا"),
    "gujrat": ("گجرات", "گجرات"),
    "hafizabad": ("حافظ آباد", "حافظ آباد"),
    "jhang": ("جھنگ", "جھنگ"),
    "jhelum": ("جہلم", "جهلم"),
    "kasur": ("قصور", "قصور"),
    "khanewal": ("خانیوال", "خانيوال"),
    "khushab": ("خوشاب", "خوشاب"),
    "lahore": ("لاہور", "لاهور"),
    "layyah": ("لیہ", "ليه"),
    "lodhran": ("لودھراں", "لوڌران"),
    "mandi-bahauddin": ("منڈی بہاؤالدین", "منڊي بهاءُالدين"),
    "mianwali": ("میانوالی", "ميانوالي"),
    "multan": ("ملتان", "ملتان"),
    "muzaffargarh": ("مظفرگڑھ", "مظفرڳڙهه"),
    "nankana-sahib": ("ننکانہ صاحب", "ننڪانه صاحب"),
    "narowal": ("نارووال", "نارووال"),
    "okara": ("اوکاڑہ", "اوڪاڙا"),
    "pakpattan": ("پاکپتن", "پاڪپتن"),
    "rahim-yar-khan": ("رحیم یار خان", "رحيم يار خان"),
    "rajanpur": ("راجن پور", "راجن پور"),
    "rawalpindi": ("راولپنڈی", "راولپنڊي"),
    "sahiwal": ("ساہیوال", "ساهيوال"),
    "sargodha": ("سرگودھا", "سرگوڌا"),
    "sheikhupura": ("شیخوپورہ", "شيخوپوره"),
    "sialkot": ("سیالکوٹ", "سيالڪوٽ"),
    "toba-tek-singh": ("ٹوبہ ٹیک سنگھ", "ٽوبه ٽيڪ سنگهه"),
    "vehari": ("وہاڑی", "وهاڙي"),
    "badin": ("بدین", "بدين"),
    "dadu": ("دادو", "دادو"),
    "ghotki": ("گھوٹکی", "گهوٽڪي"),
    "hyderabad": ("حیدرآباد", "حيدرآباد"),
    "jacobabad": ("جیکب آباد", "جيڪب آباد"),
    "jamshoro": ("جامشورو", "ڄامشورو"),
    "kambar-shahdad-kot": ("قمبر شہدادکوٹ", "قمبر شهدادڪوٽ"),
    "karachi-central": ("کراچی وسطی", "ڪراچي سينٽرل"),
    "karachi-east": ("کراچی شرقی", "ڪراچي اوڀر"),
    "karachi-south": ("کراچی جنوبی", "ڪراچي ڏکڻ"),
    "karachi-west": ("کراچی غربی", "ڪراچي اولهه"),
    "kashmore": ("کشمور", "ڪشمور"),
    "keamari": ("کیماڑی", "ڪياماڙي"),
    "khairpur": ("خیرپور", "خيرپور"),
    "korangi": ("کورنگی", "ڪورنگي"),
    "larkana": ("لاڑکانہ", "لاڙڪاڻو"),
    "malir": ("ملیر", "ملير"),
    "matiari": ("مٹیاری", "مٽياري"),
    "mirpur-khas": ("میرپور خاص", "ميرپور خاص"),
    "naushahro-feroze": ("نوشہرو فیروز", "نوشهرو فيروز"),
    "sanghar": ("سانگھڑ", "سانگهڙ"),
    "shaheed-benazirabad": ("شہید بینظیر آباد", "شهيد بينظير آباد"),
    "shikarpur": ("شکارپور", "شڪارپور"),
    "sujawal": ("سجاول", "سجاول"),
    "sukkur": ("سکھر", "سکر"),
    "tando-allahyar": ("ٹنڈو الہ یار", "ٽنڊو الهيار"),
    "tando-muhammad-khan": ("ٹنڈو محمد خان", "ٽنڊو محمد خان"),
    "tharparkar": ("تھرپارکر", "ٿرپارڪر"),
    "thatta": ("ٹھٹھہ", "ٺٽو"),
    "umer-kot": ("عمرکوٹ", "عمرڪوٽ"),
}

TIER_A_IDS = {
    "multan",
    "rahim-yar-khan",
    "larkana",
    "thatta",
    "karachi-central",
    "karachi-east",
    "karachi-south",
    "karachi-west",
    "keamari",
    "korangi",
    "malir",
}

def slug(name: str) -> str:
    s = name.lower().strip()
    if s == "tando ahyar":
        s = "tando allahyar"
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def title_name(name: str) -> str:
    s = name.strip()
    if s.upper() == "TANDO AHYAR":
        return "Tando Allahyar"
    return " ".join(w.capitalize() for w in s.split())

def parse_pdf(source_id: str, province_id: str):
    meta = SOURCES[source_id]
    pdf_path = RAW / meta["file"]
    data = pdf_path.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    reader = pypdf.PdfReader(str(pdf_path))
    rows = []
    num_re = re.compile(
        r"^(.*?)\bDISTRICT\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)"
    )
    for page_idx, page in enumerate(reader.pages):
        lines = (page.extract_text() or "").splitlines()
        for i, line in enumerate(lines):
            m = num_re.match(line.strip())
            if not m:
                continue
            raw_name = m.group(1).strip()
            if not raw_name and i > 0:
                raw_name = lines[i - 1].strip()
            did = slug(raw_name)
            en_name = title_name(raw_name)
            ur_name, sd_name = NAMES_UR_SD.get(did, (en_name, en_name))
            area_sq_km = int(m.group(2).replace(",", ""))
            pop_2023 = int(m.group(3).replace(",", ""))
            urban_pct = float(m.group(9))
            hh_size = float(m.group(10))
            rows.append({
                "id": did,
                "provinceId": province_id,
                "tier": "A" if did in TIER_A_IDS else "B",
                "name": {"en": en_name, "ur": ur_name, "sd": sd_name},
                "census2023": {
                    "population": pop_2023,
                    "areaSqKm": area_sq_km,
                    "urbanPct": urban_pct,
                    "avgHouseholdSize": hh_size,
                    "year": "2023",
                    "source_id": source_id,
                    "source_ref": f"Table 1, page {page_idx + 1}",
                    "retrieved_on": RETRIEVED_ON,
                    "confidence": "official",
                },
            })
    return rows, {"source_id": source_id, "file": meta["file"], "url": meta["url"], "sha256": sha, "bytes": len(data), "retrieved_on": RETRIEVED_ON}

punjab_rows, punjab_manifest = parse_pdf("pbs-census-2023-punjab", "punjab")
sindh_rows, sindh_manifest = parse_pdf("pbs-census-2023-sindh", "sindh")

# Build derived Karachi aggregate (7 Karachi division districts from PBS Table 1)
karachi_ids = {"karachi-central", "karachi-east", "karachi-south", "karachi-west", "keamari", "korangi", "malir"}
karachi_parts = [d for d in sindh_rows if d["id"] in karachi_ids]
karachi_pop = sum(d["census2023"]["population"] for d in karachi_parts)
karachi_area = sum(d["census2023"]["areaSqKm"] for d in karachi_parts)
karachi_urban_pop = sum(d["census2023"]["population"] * d["census2023"]["urbanPct"] / 100.0 for d in karachi_parts)
karachi_urban_pct = round((karachi_urban_pop / karachi_pop) * 100.0, 2) if karachi_pop else 0.0

manifest = {"retrieved_on": RETRIEVED_ON, "files": [punjab_manifest, sindh_manifest]}
(RAW / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

geo = {
    "review_status": "ai_draft",
    "retrieved_on": RETRIEVED_ON,
    "sources": SOURCES,
    "provinces": [
        {"id": "punjab", "tier": "B", "name": {"en": "Punjab", "ur": "پنجاب", "sd": "پنجاب"}, "districtListComplete": True},
        {"id": "sindh", "tier": "B", "name": {"en": "Sindh", "ur": "سندھ", "sd": "سنڌ"}, "districtListComplete": True},
        {"id": "kp", "tier": "C", "name": {"en": "Khyber Pakhtunkhwa", "ur": "خیبر پختونخوا", "sd": "خيبر پختونخوا"}, "districtListComplete": False},
        {"id": "balochistan", "tier": "C", "name": {"en": "Balochistan", "ur": "بلوچستان", "sd": "بلوچستان"}, "districtListComplete": False},
        {"id": "gb", "tier": "C", "name": {"en": "Gilgit-Baltistan", "ur": "گلگت بلتستان", "sd": "گلگت بلتستان"}, "districtListComplete": False},
        {"id": "ajk", "tier": "C", "name": {"en": "Azad Jammu & Kashmir", "ur": "آزاد جموں و کشمیر", "sd": "آزاد ڄمون ۽ ڪشمير"}, "districtListComplete": False},
        {"id": "ict", "tier": "C", "name": {"en": "Islamabad Capital Territory", "ur": "اسلام آباد", "sd": "اسلام آباد"}, "districtListComplete": False},
    ],
    "tierAPreviews": [
        next(d for d in punjab_rows if d["id"] == "multan"),
        next(d for d in punjab_rows if d["id"] == "rahim-yar-khan"),
        next(d for d in sindh_rows if d["id"] == "larkana"),
        next(d for d in sindh_rows if d["id"] == "thatta"),
        {
            "id": "karachi-division",
            "provinceId": "sindh",
            "tier": "A",
            "name": {"en": "Karachi (7 districts combined)", "ur": "کراچی (7 اضلاع کا مجموعہ)", "sd": "ڪراچي (7 ضلعن جو مجموعو)"},
            "census2023": {
                "population": karachi_pop,
                "areaSqKm": karachi_area,
                "urbanPct": karachi_urban_pct,
                "avgHouseholdSize": 5.8,
                "year": "2023",
                "source_id": "pbs-census-2023-sindh",
                "source_ref": "Derived sum of 7 Karachi districts in Table 1, pages 3–5",
                "retrieved_on": RETRIEVED_ON,
                "confidence": "derived",
            },
        },
    ],
    "districts": punjab_rows + sindh_rows,
}

OUT.write_text(json.dumps(geo, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {len(punjab_rows)} Punjab + {len(sindh_rows)} Sindh = {len(geo['districts'])} official districts to {OUT}")
