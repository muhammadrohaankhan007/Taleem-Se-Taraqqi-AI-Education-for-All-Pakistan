"""
data-pipeline/extract_crops.py
Extracts official 2024-25 district-wise Crops Area & Production from MNFSR CAP 2024-25.pdf
for major Kharif/Rabi crops and fruits across all provinces of Pakistan.
Preserves original units (000 hectares / hectares / 000 tonnes / tonnes / 000 bales)
alongside normalized acres and tonnes.
"""
import json
import re
from datetime import date
from pathlib import Path
import pypdf
from normalize import resolve_district_id, hectares_to_acres

PIPELINE_DIR = Path(__file__).resolve().parent
RAW_DIR = PIPELINE_DIR / "raw"
OUT_DIR = PIPELINE_DIR / "out"
RETRIEVED_ON = date.today().isoformat()

# Verified page ranges (1-based) in CAP_2024-25.pdf
CROP_TABLES = [
    ("wheat", "crops", "rabi", "Table 1", 20, 22, {"en": "Wheat", "ur": "گندم", "sd": "ڪڻڪ"}, "tonnes"),
    ("rice", "crops", "kharif", "Table 2", 23, 25, {"en": "Rice", "ur": "چاول / دھان", "sd": "چانور / ساريون"}, "tonnes"),
    ("maize", "crops", "kharif", "Table 3", 26, 28, {"en": "Maize", "ur": "مکئی", "sd": "مڪئي"}, "tonnes"),
    ("sugarcane", "crops", "kharif", "Table 7", 38, 40, {"en": "Sugarcane", "ur": "گنا", "sd": "ڪمند"}, "tonnes"),
    ("cotton", "crops", "kharif", "Table 8", 41, 43, {"en": "Cotton", "ur": "کپاس", "sd": "ڪپهه"}, "bales"),
    ("gram", "crops", "rabi", "Table 13", 54, 56, {"en": "Gram", "ur": "چنا", "sd": "چڻا"}, "tonnes"),
    ("potato", "fruits_vegetables", "rabi", "Table 34", 109, 111, {"en": "Potato", "ur": "آلو", "sd": "پٽاٽا"}, "tonnes"),
    ("citrus", "fruits_vegetables", "annual", "Table 38", 121, 123, {"en": "Citrus", "ur": "کینو / ترشاوہ پھل", "sd": "ڪينو / ليمون"}, "tonnes"),
    ("mango", "fruits_vegetables", "annual", "Table 39", 124, 126, {"en": "Mango", "ur": "آم", "sd": "انب"}, "tonnes"),
    ("banana", "fruits_vegetables", "annual", "Table 40", 127, 129, {"en": "Banana", "ur": "کیلا", "sd": "ڪيلو"}, "tonnes"),
]

# Matches 8-column rows (Area23-24, %, Area24-25, %, Prod23-24, %, Prod24-25, %)
ROW8_RE = re.compile(
    r"^([A-Za-z][A-Za-z.\s/\-()]+?)\s+([\d,.]+|-)\s+([\d,.]+|-)\s+([\d,.]+|-)\s+([\d,.]+|-)\s+([\d,.]+|-)\s+([\d,.]+|-)\s+([\d,.]+|-)\s+([\d,.]+|-)$"
)
# Matches 4-column rows (Area23-24, Area24-25, Prod23-24, Prod24-25) used in minor/fruit tables
ROW4_RE = re.compile(
    r"^([A-Za-z][A-Za-z.\s/\-()]+?)\s+([\d,.]+|-)\s+([\d,.]+|-)\s+([\d,.]+|-)\s+([\d,.]+|-)$"
)


def parse_num(tok: str) -> float:
    tok = tok.replace(",", "").strip()
    if tok in ("", "-", "*"):
        return 0.0
    try:
        return float(tok)
    except ValueError:
        return 0.0


def extract_crops() -> dict:
    geo = json.loads((OUT_DIR / "geo_master.json").read_text(encoding="utf-8"))
    valid_ids = {d["id"] for d in geo["districts"]}
    id_to_prov = {d["id"]: d["province_id"] for d in geo["districts"]}

    pdf_path = RAW_DIR / "mnfsr-cap-2024-25/CAP_2024-25.pdf"
    reader = pypdf.PdfReader(str(pdf_path))

    district_crops: dict[str, list[dict]] = {}
    province_crops: dict[str, list[dict]] = {}

    prov_totals_map = {
        "punjab": "punjab",
        "sindh": "sindh",
        "khyber pakhtunkhwa": "kp",
        "kpk": "kp",
        "k.p.k": "kp",
        "balochistan": "balochistan",
    }

    for crop_key, category, season, table_no, p_start, p_end, label, prod_unit_base in CROP_TABLES:
        # Detect whether table uses thousands ("000") from the first page header
        first_txt = reader.pages[p_start - 1].extract_text() or ""
        area_thousands = bool(re.search(r"000['’\"]?\s*hectare", first_txt, re.I))
        prod_thousands = bool(re.search(r"000['’\"]?\s*(ton|bale)", first_txt, re.I))
        orig_area_unit = "000 hectares" if area_thousands else "hectares"
        orig_prod_unit = f"000 {prod_unit_base}" if prod_thousands else prod_unit_base
        area_mult = 1000.0 if area_thousands else 1.0
        prod_mult = 1000.0 if prod_thousands else 1.0

        seen_for_crop: set[str] = set()
        seen_prov_for_crop: set[str] = set()

        for p_num in range(p_start, p_end + 1):
            txt = reader.pages[p_num - 1].extract_text() or ""
            for raw_line in txt.splitlines():
                line = re.sub(r"\s+", " ", raw_line).strip()
                if not line:
                    continue
                m8 = ROW8_RE.match(line)
                m4 = ROW4_RE.match(line) if not m8 else None
                if m8:
                    raw_name = m8.group(1).strip()
                    area_24 = parse_num(m8.group(4))
                    prod_24 = parse_num(m8.group(8))
                elif m4:
                    raw_name = m4.group(1).strip()
                    area_24 = parse_num(m4.group(3))
                    prod_24 = parse_num(m4.group(5))
                else:
                    continue

                name_low = re.sub(r"[^a-z.\s]", "", raw_name.lower()).strip()
                # Provincial total row?
                if name_low in prov_totals_map and prov_totals_map[name_low] not in seen_prov_for_crop:
                    pid = prov_totals_map[name_low]
                    seen_prov_for_crop.add(pid)
                    if area_24 > 0 or prod_24 > 0:
                        area_acres = hectares_to_acres(area_24 * area_mult)
                        prod_norm = round(prod_24 * prod_mult, 1)
                        province_crops.setdefault(pid, []).append({
                            "id": f"{pid}.{category}.{crop_key}.area",
                            "category": category,
                            "label": {
                                "en": f"{label['en']} area",
                                "ur": f"{label['ur']} کا رقبہ",
                                "sd": f"{label['sd']} جي ايراضي",
                            },
                            "value": area_acres,
                            "unit": "acres",
                            "original_value": area_24,
                            "original_unit": orig_area_unit,
                            "season": season,
                            "year": "2024-25",
                            "source_id": "mnfsr-cap-2024-25",
                            "source_ref": f"{table_no}, page {p_num}",
                            "retrieved_on": RETRIEVED_ON,
                            "confidence": "official",
                            "notes": "",
                        })
                        province_crops.setdefault(pid, []).append({
                            "id": f"{pid}.{category}.{crop_key}.production",
                            "category": category,
                            "label": {
                                "en": f"{label['en']} production",
                                "ur": f"{label['ur']} کی پیداوار",
                                "sd": f"{label['sd']} جي پيداوار",
                            },
                            "value": prod_norm,
                            "unit": prod_unit_base,
                            "original_value": prod_24,
                            "original_unit": orig_prod_unit,
                            "season": season,
                            "year": "2024-25",
                            "source_id": "mnfsr-cap-2024-25",
                            "source_ref": f"{table_no}, page {p_num}",
                            "retrieved_on": RETRIEVED_ON,
                            "confidence": "official",
                            "notes": "",
                        })
                    continue

                did = resolve_district_id(raw_name, valid_ids)
                if not did or did in seen_for_crop:
                    continue
                seen_for_crop.add(did)
                if area_24 <= 0 and prod_24 <= 0:
                    continue
                pid = id_to_prov[did]
                area_acres = hectares_to_acres(area_24 * area_mult)
                prod_norm = round(prod_24 * prod_mult, 1)

                district_crops.setdefault(did, []).append({
                    "id": f"{pid}.{did}.{category}.{crop_key}.area",
                    "category": category,
                    "label": {
                        "en": f"{label['en']} area",
                        "ur": f"{label['ur']} کا رقبہ",
                        "sd": f"{label['sd']} جي ايراضي",
                    },
                    "value": area_acres,
                    "unit": "acres",
                    "original_value": area_24,
                    "original_unit": orig_area_unit,
                    "season": season,
                    "year": "2024-25",
                    "source_id": "mnfsr-cap-2024-25",
                    "source_ref": f"{table_no}, page {p_num}",
                    "retrieved_on": RETRIEVED_ON,
                    "confidence": "official",
                    "notes": "",
                })
                district_crops.setdefault(did, []).append({
                    "id": f"{pid}.{did}.{category}.{crop_key}.production",
                    "category": category,
                    "label": {
                        "en": f"{label['en']} production",
                        "ur": f"{label['ur']} کی پیداوار",
                        "sd": f"{label['sd']} جي پيداوار",
                    },
                    "value": prod_norm,
                    "unit": prod_unit_base,
                    "original_value": prod_24,
                    "original_unit": orig_prod_unit,
                    "season": season,
                    "year": "2024-25",
                    "source_id": "mnfsr-cap-2024-25",
                    "source_ref": f"{table_no}, page {p_num}",
                    "retrieved_on": RETRIEVED_ON,
                    "confidence": "official",
                    "notes": "",
                })

        print(f"[CROPS] {crop_key} ({table_no}): {len(seen_for_crop)} districts, {len(seen_prov_for_crop)} provinces")

    out = {
        "retrieved_on": RETRIEVED_ON,
        "districts": district_crops,
        "provinces": province_crops,
    }
    (OUT_DIR / "crops_2024_25.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[CROPS] Total districts with official 2024-25 crop facts: {len(district_crops)}")
    return out


if __name__ == "__main__":
    extract_crops()
