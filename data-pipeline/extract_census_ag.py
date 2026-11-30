"""
data-pipeline/extract_census_ag.py
Extracts official 2024-25 livestock population by district and province from
PBS 7th Integrated Agricultural Census 2024-25 (Table 7.1) PDFs.
Preserves exact PDF page & Table 7.1 citations.
"""
import json
import re
from datetime import date
from pathlib import Path
import pypdf
from normalize import resolve_district_id

PIPELINE_DIR = Path(__file__).resolve().parent
RAW_DIR = PIPELINE_DIR / "raw"
OUT_DIR = PIPELINE_DIR / "out"
RETRIEVED_ON = date.today().isoformat()

PROVINCE_REPORTS = [
    ("punjab", "pbs-ag-census-2024-punjab", "pbs-ag-census-2024-punjab/IAC-Punjab-Report-2026.pdf", 145, 158),
    ("sindh", "pbs-ag-census-2024-sindh", "pbs-ag-census-2024-sindh/IAC-Sindh-Report-2026.pdf", 134, 146),
    ("kp", "pbs-ag-census-2024-kp", "pbs-ag-census-2024-kp/IAC-KP-Report-2026.pdf", 147, 160),
    ("balochistan", "pbs-ag-census-2024-balochistan", "pbs-ag-census-2024-balochistan/IAC-Balochistan-Report-2026.pdf", 145, 160),
]

SPECIES = [
    ("cattle", {"en": "Cattle population", "ur": "گائے بیل کی تعداد", "sd": "ڳئون ۽ ڍڳن جو انگ"}),
    ("buffaloes", {"en": "Buffalo population", "ur": "بھینسوں کی تعداد", "sd": "مينهن جو انگ"}),
    ("sheep", {"en": "Sheep population", "ur": "بھیڑوں کی تعداد", "sd": "رڍن جو انگ"}),
    ("goats", {"en": "Goat population", "ur": "بکریوں کی تعداد", "sd": "ٻڪرين جو انگ"}),
    ("camels", {"en": "Camel population", "ur": "اونٹوں کی تعداد", "sd": "اٺن جو انگ"}),
]

ROW_RE = re.compile(
    r"^([A-Z][A-Z\s.\-/()]+?)\s+(\d+|-)\s+(\d+|-)\s+(\d+|-)\s+(\d+|-)\s+(\d+|-)\s+(\d+|-)\s+(\d+|-)\s+(\d+|-)"
)


def to_int(tok: str) -> int:
    tok = tok.strip()
    return 0 if tok == "-" else int(tok)


def extract_livestock() -> dict:
    geo = json.loads((OUT_DIR / "geo_master.json").read_text(encoding="utf-8"))
    valid_ids = {d["id"] for d in geo["districts"]}

    district_livestock: dict[str, list[dict]] = {}
    province_livestock: dict[str, list[dict]] = {}

    # 1. Country report Table 7.1 (p115): Pakistan + 4 Provinces + ICT
    country_pdf = RAW_DIR / "pbs-ag-census-2024-country/IAC-Country-Report-2026.pdf"
    if country_pdf.exists():
        r = pypdf.PdfReader(str(country_pdf))
        txt = r.pages[114].extract_text() or ""
        lines = [l.strip() for l in txt.splitlines() if l.strip()]
        prov_map = {
            "PUNJAB": "punjab",
            "SINDH": "sindh",
            "KHYBER PAKHTUNKHWA": "kp",
            "BALOCHISTAN": "balochistan",
            "ISLAMABAD CAPITAL": "ict",
        }
        for i, line in enumerate(lines):
            # Handle wrapped 'ISLAMABAD CAPITAL / TERRITORY / numbers'
            if line.upper().startswith("ISLAMABAD CAPITAL"):
                # find next line with numbers
                for j in range(i + 1, min(i + 4, len(lines))):
                    nums = re.findall(r"\d+|-", lines[j])
                    if len(nums) >= 5 and nums[0].isdigit():
                        vals = [to_int(nums[k]) for k in range(5)]
                        for idx, (sp_key, sp_label) in enumerate(SPECIES):
                            fact = {
                                "id": f"ict.islamabad.livestock.{sp_key}",
                                "category": "livestock",
                                "label": sp_label,
                                "value": vals[idx],
                                "unit": "head",
                                "original_value": vals[idx],
                                "original_unit": "head",
                                "season": "annual",
                                "year": "2024-25",
                                "source_id": "pbs-ag-census-2024-country",
                                "source_ref": "Table 7.1, page 115",
                                "retrieved_on": RETRIEVED_ON,
                                "confidence": "official",
                                "notes": "",
                            }
                            district_livestock.setdefault("islamabad", []).append(fact)
                            province_livestock.setdefault("ict", []).append({**fact, "id": f"ict.livestock.{sp_key}"})
                        break
                continue
            m = ROW_RE.match(line)
            if not m:
                continue
            name_up = m.group(1).strip().upper()
            if name_up in prov_map:
                pid = prov_map[name_up]
                vals = [to_int(m.group(k)) for k in range(2, 7)]
                for idx, (sp_key, sp_label) in enumerate(SPECIES):
                    province_livestock.setdefault(pid, []).append({
                        "id": f"{pid}.livestock.{sp_key}",
                        "category": "livestock",
                        "label": sp_label,
                        "value": vals[idx],
                        "unit": "head",
                        "original_value": vals[idx],
                        "original_unit": "head",
                        "season": "annual",
                        "year": "2024-25",
                        "source_id": "pbs-ag-census-2024-country",
                        "source_ref": "Table 7.1, page 115",
                        "retrieved_on": RETRIEVED_ON,
                        "confidence": "official",
                        "notes": "",
                    })

    # 2. Provincial reports Table 7.1 (District-level)
    for prov_id, source_id, rel_path, start_p, end_p in PROVINCE_REPORTS:
        pdf_path = RAW_DIR / rel_path
        if not pdf_path.exists():
            continue
        r = pypdf.PdfReader(str(pdf_path))
        matched = 0
        for p_idx in range(start_p, min(end_p, len(r.pages))):
            txt = r.pages[p_idx].extract_text() or ""
            if "TABLE 7.2" in txt.upper():
                break
            lines = [l.strip() for l in txt.splitlines() if l.strip()]
            for i, line in enumerate(lines):
                if "DIVISION" in line.upper() or "CHOLISTAN" in line.upper():
                    continue
                m = ROW_RE.match(line)
                if not m:
                    continue
                raw_name = m.group(1).strip()
                if "DISTRICT" not in raw_name.upper():
                    # Check if previous line had part of a wrapped district name
                    if i > 0 and "DISTRICT" in line.upper():
                        raw_name = f"{lines[i-1]} {raw_name}"
                    else:
                        continue
                did = resolve_district_id(raw_name, valid_ids)
                if not did or did in district_livestock:
                    continue
                vals = [to_int(m.group(k)) for k in range(2, 7)]
                for idx, (sp_key, sp_label) in enumerate(SPECIES):
                    district_livestock.setdefault(did, []).append({
                        "id": f"{prov_id}.{did}.livestock.{sp_key}",
                        "category": "livestock",
                        "label": sp_label,
                        "value": vals[idx],
                        "unit": "head",
                        "original_value": vals[idx],
                        "original_unit": "head",
                        "season": "annual",
                        "year": "2024-25",
                        "source_id": source_id,
                        "source_ref": f"Table 7.1, page {p_idx + 1}",
                        "retrieved_on": RETRIEVED_ON,
                        "confidence": "official",
                        "notes": "",
                    })
                matched += 1
        print(f"[LIVESTOCK] {prov_id}: {matched} districts extracted from Table 7.1")

    out = {
        "retrieved_on": RETRIEVED_ON,
        "districts": district_livestock,
        "provinces": province_livestock,
    }
    (OUT_DIR / "livestock_2024.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[LIVESTOCK] Total districts with official 2024-25 livestock: {len(district_livestock)}")
    return out


if __name__ == "__main__":
    extract_livestock()
