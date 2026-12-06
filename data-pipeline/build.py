"""
data-pipeline/build.py
Merges extracted Census 2023 demographics, PBS Agricultural Census 2024-25 livestock,
and MNFSR CAP 2024-25 crops into:
  - web/src/data/geo/districts.json
  - web/src/data/districts/<districtId>.json
  - web/src/data/provinces/<provinceId>.json
  - web/src/data/sources.json
Computes deterministic derived metrics (top crops by area, yield = production / area).
"""
import json
from datetime import date
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent
RAW_DIR = PIPELINE_DIR / "raw"
OUT_DIR = PIPELINE_DIR / "out"
WEB_DATA = PIPELINE_DIR.parent / "web" / "src" / "data"
RETRIEVED_ON = date.today().isoformat()

PROVINCE_META = [
    {"id": "punjab", "name": {"en": "Punjab", "ur": "پنجاب", "sd": "پنجاب"}},
    {"id": "sindh", "name": {"en": "Sindh", "ur": "سندھ", "sd": "سنڌ"}},
    {"id": "kp", "name": {"en": "Khyber Pakhtunkhwa", "ur": "خیبر پختونخوا", "sd": "خيبر پختونخوا"}},
    {"id": "balochistan", "name": {"en": "Balochistan", "ur": "بلوچستان", "sd": "بلوچستان"}},
    {"id": "ict", "name": {"en": "Islamabad Capital Territory", "ur": "اسلام آباد", "sd": "اسلام آباد"}},
    {"id": "gb", "name": {"en": "Gilgit-Baltistan", "ur": "گلگت بلتستان", "sd": "گلگت بلتستان"}},
    {"id": "ajk", "name": {"en": "Azad Jammu & Kashmir", "ur": "آزاد جموں و کشمیر", "sd": "آزاد ڄمون ۽ ڪشمير"}},
]


def build_all() -> None:
    manifest = json.loads((RAW_DIR / "manifest.json").read_text(encoding="utf-8"))
    geo = json.loads((OUT_DIR / "geo_master.json").read_text(encoding="utf-8"))
    livestock = json.loads((OUT_DIR / "livestock_2024.json").read_text(encoding="utf-8"))
    crops = json.loads((OUT_DIR / "crops_2024_25.json").read_text(encoding="utf-8"))

    districts_dir = WEB_DATA / "districts"
    provinces_dir = WEB_DATA / "provinces"
    geo_dir = WEB_DATA / "geo"
    districts_dir.mkdir(parents=True, exist_ok=True)
    provinces_dir.mkdir(parents=True, exist_ok=True)
    geo_dir.mkdir(parents=True, exist_ok=True)

    # Clear old district JSONs before regenerating
    for old in districts_dir.glob("*.json"):
        old.unlink()

    # 1. Write web/src/data/sources.json
    sources_map = {s["source_id"]: s for s in manifest["sources"]}
    (WEB_DATA / "sources.json").write_text(
        json.dumps({"retrieved_on": manifest["retrieved_on"], "sources": manifest["sources"]}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    geo_districts_list = []
    prov_demo_totals: dict[str, dict[str, float]] = {}

    # 2. Emit every district JSON
    for d in geo["districts"]:
        did = d["id"]
        pid = d["province_id"]
        c23 = d["census2023"]

        prov_demo_totals.setdefault(pid, {"pop": 0, "area": 0, "count": 0})
        prov_demo_totals[pid]["pop"] += c23["population"]
        prov_demo_totals[pid]["area"] += c23["area_sq_km"]
        prov_demo_totals[pid]["count"] += 1

        demo_facts = [
            {
                "id": f"{pid}.{did}.demographics.population",
                "category": "demographics",
                "label": {"en": "Population (Census 2023)", "ur": "آبادی (مردم شماری 2023)", "sd": "آبادي (مردم شماري 2023)"},
                "value": c23["population"],
                "unit": "persons",
                "original_value": c23["population"],
                "original_unit": "persons",
                "season": "n/a",
                "year": "2023",
                "source_id": c23["source_id"],
                "source_ref": c23["source_ref"],
                "retrieved_on": c23["retrieved_on"],
                "confidence": "official",
                "notes": "",
            },
            {
                "id": f"{pid}.{did}.demographics.area",
                "category": "demographics",
                "label": {"en": "Land Area (sq km)", "ur": "کل رقبہ (مربع کلومیٹر)", "sd": "ڪل ايراضي (چورس ڪلوميٽر)"},
                "value": c23["area_sq_km"],
                "unit": "sq km",
                "original_value": c23["area_sq_km"],
                "original_unit": "sq km",
                "season": "n/a",
                "year": "2023",
                "source_id": c23["source_id"],
                "source_ref": c23["source_ref"],
                "retrieved_on": c23["retrieved_on"],
                "confidence": "official",
                "notes": "",
            },
            {
                "id": f"{pid}.{did}.demographics.urban_pct",
                "category": "demographics",
                "label": {"en": "Urban Share (%)", "ur": "شہری آبادی کا تناسب (%)", "sd": "شهري آبادي جو سيڪڙو (%)"},
                "value": c23["urban_pct"],
                "unit": "%",
                "original_value": c23["urban_pct"],
                "original_unit": "%",
                "season": "n/a",
                "year": "2023",
                "source_id": c23["source_id"],
                "source_ref": c23["source_ref"],
                "retrieved_on": c23["retrieved_on"],
                "confidence": "official",
                "notes": "",
            },
        ]

        crop_facts = crops["districts"].get(did, [])
        liv_facts = livestock["districts"].get(did, [])

        # Compute deterministic derived top crops by area & yield
        area_by_crop: dict[str, dict] = {}
        prod_by_crop: dict[str, dict] = {}
        for f in crop_facts:
            parts = f["id"].split(".")
            crop_key = parts[3]
            if parts[-1] == "area":
                area_by_crop[crop_key] = f
            elif parts[-1] == "production":
                prod_by_crop[crop_key] = f

        top_crops = []
        for crop_key, af in sorted(area_by_crop.items(), key=lambda kv: kv[1]["value"], reverse=True)[:5]:
            pf = prod_by_crop.get(crop_key)
            top_crops.append({
                "crop_key": crop_key,
                "label": {
                    "en": af["label"]["en"].replace(" area", ""),
                    "ur": af["label"]["ur"].replace(" کا رقبہ", ""),
                    "sd": af["label"]["sd"].replace(" جي ايراضي", ""),
                },
                "area_acres": af["value"],
                "production_value": pf["value"] if pf else 0,
                "production_unit": pf["unit"] if pf else "tonnes",
                "season": af["season"],
                "year": af["year"],
                "source_id": af["source_id"],
                "confidence": "derived",
                "notes": "Derived by sorting official MNFSR CAP 2024-25 crop area facts descending.",
            })

        # Honest coverage tier per Section 2.2
        has_crops = len(crop_facts) > 0
        has_livestock = len(liv_facts) > 0
        if has_crops and has_livestock:
            tier = "tier_a"
        elif has_crops or has_livestock:
            tier = "tier_b"
        else:
            tier = "tier_c"

        profile = {
            "id": did,
            "province_id": pid,
            "name": d["name"],
            "tier": tier,
            "review_status": "ai_draft",
            "retrieved_on": RETRIEVED_ON,
            "facts": demo_facts + crop_facts + liv_facts,
            "derived": {
                "top_crops_by_area": top_crops,
            },
        }
        (districts_dir / f"{did}.json").write_text(json.dumps(profile, indent=2, ensure_ascii=False), encoding="utf-8")

        geo_districts_list.append({
            "id": did,
            "provinceId": pid,
            "tier": tier,
            "name": d["name"],
            "hasCrops": has_crops,
            "hasLivestock": has_livestock,
            "census2023": {
                "population": c23["population"],
                "areaSqKm": c23["area_sq_km"],
                "urbanPct": c23["urban_pct"],
                "avgHouseholdSize": c23["avg_household_size"],
                "year": c23["year"],
                "source_id": c23["source_id"],
                "source_ref": c23["source_ref"],
                "retrieved_on": c23["retrieved_on"],
                "confidence": "official",
            },
        })

    # 3. Emit provincial profiles (all 7 provinces/territories)
    provinces_geo = []
    for pm in PROVINCE_META:
        pid = pm["id"]
        dt = prov_demo_totals.get(pid, {"pop": 0, "area": 0, "count": 0})
        p_facts = []
        if dt["count"] > 0:
            src_id = f"pbs-census-2023-{pid}"
            p_facts.append({
                "id": f"{pid}.demographics.population",
                "category": "demographics",
                "label": {"en": "Population (Census 2023)", "ur": "آبادی (مردم شماری 2023)", "sd": "آبادي (مردم شماري 2023)"},
                "value": int(dt["pop"]),
                "unit": "persons",
                "original_value": int(dt["pop"]),
                "original_unit": "persons",
                "season": "n/a",
                "year": "2023",
                "source_id": src_id,
                "source_ref": f"Derived sum of {int(dt['count'])} districts in Table 1",
                "retrieved_on": RETRIEVED_ON,
                "confidence": "derived",
                "notes": "Sum of official PBS Census 2023 Table 1 district populations.",
            })
        p_facts.extend(crops["provinces"].get(pid, []))
        p_facts.extend(livestock["provinces"].get(pid, []))

        p_profile = {
            "id": pid,
            "name": pm["name"],
            "review_status": "ai_draft",
            "retrieved_on": RETRIEVED_ON,
            "district_count": int(dt["count"]),
            "facts": p_facts,
        }
        (provinces_dir / f"{pid}.json").write_text(json.dumps(p_profile, indent=2, ensure_ascii=False), encoding="utf-8")

        provinces_geo.append({
            "id": pid,
            "tier": "tier_a" if dt["count"] > 0 else "tier_c",
            "name": pm["name"],
            "districtListComplete": dt["count"] > 0,
            "districtCount": int(dt["count"]),
        })

    # 4. Write master nationwide web/src/data/geo/districts.json
    preview_ids = ["multan", "rahim-yar-khan", "larkana", "thatta", "peshawar", "quetta"]
    tier_a_previews = [d for d in geo_districts_list if d["id"] in preview_ids]

    geo_out = {
        "review_status": "ai_draft",
        "retrieved_on": RETRIEVED_ON,
        "sources": sources_map,
        "provinces": provinces_geo,
        "tierAPreviews": tier_a_previews,
        "districts": geo_districts_list,
    }
    (geo_dir / "districts.json").write_text(json.dumps(geo_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[BUILD] Emitted {len(geo_districts_list)} district JSONs, {len(provinces_geo)} province JSONs, and districts.json")


if __name__ == "__main__":
    build_all()
