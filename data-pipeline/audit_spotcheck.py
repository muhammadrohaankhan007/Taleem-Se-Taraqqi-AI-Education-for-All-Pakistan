"""
data-pipeline/audit_spotcheck.py
INDEPENDENT DATA AUDIT (Phase D, Part 1)
Does NOT import extract_*.py, build_geo.py, or normalize.py.
Uses pdfplumber (pdfminer.six backend) — a completely different PDF parser
from pypdf (used by the extractors) — to independently verify:
  1. 40 randomly sampled facts (fixed seed) across all 5 regions (>=10 crops, >=10 livestock, >=10 demographics)
  2. 5 eye-check facts each for Rahim Yar Khan, Multan, Larkana, Peshawar, Quetta with raw PDF lines
  3. Complete unit conversion audit across all district JSONs
  4. Province sum check (sum of districts vs printed province total; flags diffs > 1%)
  5. Audit of all tier_b districts and districts lacking crop tables to separate real PDF gaps from alias misses
Writes full audit report to data-pipeline/reports/spotcheck.md.
"""
from __future__ import annotations

import json
import random
import re
from collections import defaultdict
from pathlib import Path
import pdfplumber

SEED = 20261128
PIPELINE_DIR = Path(__file__).resolve().parent
RAW_DIR = PIPELINE_DIR / "raw"
REPORTS_DIR = PIPELINE_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
WEB_DATA_DIR = PIPELINE_DIR.parent / "web" / "src" / "data"
DISTRICTS_DIR = WEB_DATA_DIR / "districts"
PROVINCES_DIR = WEB_DATA_DIR / "provinces"

# Independent name search tokens for PDF row lookup (not imported from normalize.py)
NAME_SEARCH_HINTS: dict[str, list[str]] = {
    "rahim-yar-khan": ["RAHIM YAR KHAN", "RAHIMYAR KHAN", "R.Y. KHAN", "R Y KHAN"],
    "dera-ghazi-khan": ["DERA GHAZI KHAN", "D.G. KHAN", "D G KHAN"],
    "mandi-bahauddin": ["MANDI BAHAUDDIN", "MANDI BAHA-UD-DIN", "M.B. DIN", "M B DIN"],
    "toba-tek-singh": ["TOBA TEK SINGH", "T.T. SINGH", "T T SINGH"],
    "nankana-sahib": ["NANKANA SAHIB", "NANKANA"],
    "naushahro-feroze": ["NAUSHAHRO FEROZE", "NAUSHERO FEROZE", "N. FEROZE", "N FEROZE"],
    "shaheed-benazirabad": ["SHAHEED BENAZIRABAD", "SHAHEED BENAZIR ABAD", "S. BENAZIR ABAD", "NAWABSHAH"],
    "kambar-shahdad-kot": ["KAMBAR SHAHDAD KOT", "KAMBAR SHAHDADKOT", "KAMBER SHAHDADKOT", "QAMBAR SHAHDADKOT"],
    "tando-allahyar": ["TANDO ALLAHYAR", "TANDO ALLAH YAR", "TANDO AHYAR"],
    "tando-muhammad-khan": ["TANDO MUHAMMAD KHAN", "TANDO MOHAMMAD KHAN", "T.M. KHAN", "T.M.KHAN"],
    "mirpur-khas": ["MIRPUR KHAS", "MIRPURKHAS"],
    "umer-kot": ["UMER KOT", "UMERKOT", "UMARKOT"],
    "torghar": ["TORGHAR", "TOR GHAR", "TORGAR"],
    "swabi": ["SWABI", "SAWABI"],
    "buner": ["BUNER", "BUNIR"],
    "muzaffargarh": ["MUZAFFARGARH", "MUZAFFAR GARH", "M. GARH"],
    "dera-bugti": ["DERA BUGTI", "D. BUGTI", "DERA BUGHTI"],
    "musakhel": ["MUSAKHEL", "MUSA KHEL", "MUSA KHAIL"],
    "karachi-east": ["KARACHI EAST", "KARACHI"],
    "dera-ismail-khan": ["DERA ISMAIL KHAN", "D.I. KHAN", "D.IKHAN", "D I KHAN"],
    "north-waziristan": ["NORTH WAZIRISTAN", "N. WAZIRISTAN", "N WAZIRISTAN"],
    "south-waziristan": ["SOUTH WAZIRISTAN", "S. WAZIRISTAN", "S WAZIRISTAN"],
    "lower-dir": ["LOWER DIR", "DIR LOWER"],
    "upper-dir": ["UPPER DIR", "DIR UPPER"],
    "lower-chitral": ["LOWER CHITRAL", "CHITRAL LOWER"],
    "upper-chitral": ["UPPER CHITRAL", "CHITRAL UPPER"],
    "lower-kohistan": ["LOWER KOHISTAN", "KOHISTAN LOWER"],
    "upper-kohistan": ["UPPER KOHISTAN", "KOHISTAN UPPER"],
    "kolai-palas-kohistan": ["KOLAI PALAS", "KOLAI PALLAS"],
    "lakki-marwat": ["LAKKI MARWAT", "L. MARWAT"],
    "killa-abdullah": ["KILLA ABDULLAH", "QILLA ABDULLAH", "K. ABDULLAH"],
    "killa-saifullah": ["KILLA SAIFULLAH", "QILLA SAIFULLAH", "K. SAIFULLAH"],
    "jafarabad": ["JAFARABAD", "JAFFARABAD", "JAFFERABAD"],
    "nasirabad": ["NASIRABAD", "NASEERABAD"],
    "kech": ["KECH", "TURBAT"],
    "lasbela": ["LASBELA", "LASBELLA"],
    "dera-bugti": ["DERA BUGTI", "D. BUGTI"],
    "jhal-magsi": ["JHAL MAGSI"],
    "sohbatpur": ["SOHBATPUR", "SOHBAT PUR"],
    "musakhel": ["MUSAKHEL", "MUSA KHEL"],
    "chagai": ["CHAGAI", "CHAGHI"],
    "surab": ["SURAB", "SOHRAB", "SHAHEED SIKANDARABAD"],
    "kachhi": ["KACHHI", "BOLAN"],
    "usta-muhammad": ["USTA MUHAMMAD"],
    "charsadda": ["CHARSADDA", "CHARSADA"],
    "bajaur": ["BAJAUR", "BAJOUR"],
    "mohmand": ["MOHMAND", "MUHMAND"],
    "orakzai": ["ORAKZAI", "ORIAKZAI"],
    "battagram": ["BATTAGRAM", "BATAGRAM"],
    "nushki": ["NUSHKI", "NOSHKI"],
    "panjgur": ["PANJGUR", "PANJGOOR"],
    "gwadar": ["GWADAR", "GAWADAR"],
    "sherani": ["SHERANI", "SHIRANI"],
    "torghar": ["TORGHAR", "TOR GHAR"],
    "sujawal": ["SUJAWAL", "SAJAWAL"],
    "muzaffargarh": ["MUZAFFARGARH", "MUZAFFAR GARH"],
    "bahawalnagar": ["BAHAWALNAGAR", "BAHAWAL NAGAR"],
    "bahawalpur": ["BAHAWALPUR", "BAHAWAL PUR"],
}


def load_manifest() -> dict[str, Path]:
    manifest = json.loads((RAW_DIR / "manifest.json").read_text(encoding="utf-8"))
    return {s["source_id"]: RAW_DIR / s["local_path"] for s in manifest["sources"]}


def parse_page_num(source_ref: str) -> int | None:
    m = re.search(r"page\s+(\d+)", source_ref, re.I)
    return int(m.group(1)) if m else None


class PdfPlumberCache:
    def __init__(self, source_map: dict[str, Path]):
        self.source_map = source_map
        self._page_cache: dict[tuple[str, int], list[str]] = {}

    def get_page_lines(self, source_id: str, page_1based: int) -> list[str]:
        key = (source_id, page_1based)
        if key in self._page_cache:
            return self._page_cache[key]
        pdf_path = self.source_map[source_id]
        with pdfplumber.open(str(pdf_path)) as pdf:
            page = pdf.pages[page_1based - 1]
            txt = page.extract_text(layout=True) or page.extract_text() or ""
        lines = [line.rstrip() for line in txt.splitlines() if line.strip()]
        self._page_cache[key] = lines
        return lines


def get_search_variants(district_id: str, district_name_en: str) -> list[str]:
    variants = list(NAME_SEARCH_HINTS.get(district_id, []))
    up = district_name_en.upper()
    if up not in variants:
        variants.insert(0, up)
    slug_sp = district_id.replace("-", " ").upper()
    if slug_sp not in variants:
        variants.append(slug_sp)
    return variants


def find_matching_line(lines: list[str], district_id: str, district_name_en: str, category: str) -> str | None:
    variants = get_search_variants(district_id, district_name_en)
    for idx, line in enumerate(lines):
        up = line.upper()
        if "CENSUS-2023" in up or "TABLE 1 :" in up:
            continue
        if "DIVISION" in up and "DISTRICT" not in up:
            continue
        if category == "demographics":
            if district_id == "islamabad" and "ISLAMABAD DISTRICT" not in up:
                continue
            combined_next = f"{line} {lines[idx + 1]}" if idx + 1 < len(lines) else line
            # Must have at least 4 numeric tokens on this or the wrapped next row
            if len(re.findall(r"[\d,]+", combined_next)) < 4:
                continue
        if category == "livestock" and district_id != "islamabad" and "DISTRICT" not in up:
            continue
        for v in variants:
            if v in up:
                # Special handling for wrapped Islamabad row in Country Report Table 7.1
                if district_id == "islamabad" and category == "livestock":
                    combined = " ".join(lines[idx : min(idx + 3, len(lines))])
                    return re.sub(r"\s+", " ", combined).strip()
                # Confirm the line has numbers
                if re.search(r"\d", line):
                    return re.sub(r"\s+", " ", line).strip()
                # Check if numbers are on the next line (wrapped name)
                if idx + 1 < len(lines) and re.search(r"\d", lines[idx + 1]):
                    return re.sub(r"\s+", " ", f"{line} {lines[idx + 1]}").strip()
    return None


def verify_fact_against_line(fact: dict, raw_line: str) -> tuple[bool, str]:
    """Independently check that original_value appears in the raw PDF line and that value matches unit conversion."""
    orig = fact.get("original_value")
    val = fact.get("value")
    orig_unit = fact.get("original_unit", "")
    unit = fact.get("unit", "")

    if orig is None or val is None:
        return False, "null value"

    # Extract all numeric tokens from raw line
    tokens = re.findall(r"[\d,]+\.?\d*", raw_line)
    parsed_nums: list[float] = []
    for tok in tokens:
        clean = tok.replace(",", "")
        try:
            parsed_nums.append(float(clean))
        except ValueError:
            pass

    # Check if original_value is present in the raw line tokens (within floating tolerance)
    orig_found = any(abs(n - float(orig)) <= 0.05 for n in parsed_nums)
    if not orig_found:
        return False, f"orig {orig} not in line tokens {parsed_nums[:12]}"

    # Independently check unit conversion formula
    expected_val: float
    if orig_unit == "000 hectares" and unit == "acres":
        expected_val = round(float(orig) * 1000.0 * 2.47105, 1)
    elif orig_unit == "hectares" and unit == "acres":
        expected_val = round(float(orig) * 2.47105, 1)
    elif orig_unit.startswith("000 ") and not unit.startswith("000 "):
        expected_val = round(float(orig) * 1000.0, 1)
    else:
        expected_val = float(orig)

    if abs(float(val) - expected_val) > 0.2:
        return False, f"conversion mismatch: stored={val}, expected={expected_val} ({orig} {orig_unit} -> {unit})"

    return True, f"orig={orig} ({orig_unit}) verified in PDF; converted={val} {unit}"


def main() -> None:
    rng = random.Random(SEED)
    source_map = load_manifest()
    cache = PdfPlumberCache(source_map)

    district_files = sorted(DISTRICTS_DIR.glob("*.json"))
    all_districts = [json.loads(p.read_text(encoding="utf-8")) for p in district_files]
    province_files = sorted(PROVINCES_DIR.glob("*.json"))
    all_provinces = {p["id"]: p for p in [json.loads(f.read_text(encoding="utf-8")) for f in province_files]}

    # Bucket facts by category
    crop_pool: list[tuple[dict, dict]] = []
    livestock_pool: list[tuple[dict, dict]] = []
    demo_pool: list[tuple[dict, dict]] = []

    for d in all_districts:
        for f in d["facts"]:
            if f["category"] in ("crops", "fruits_vegetables"):
                crop_pool.append((d, f))
            elif f["category"] == "livestock":
                livestock_pool.append((d, f))
            elif f["category"] == "demographics":
                demo_pool.append((d, f))

    # Stratified sample of 40 facts across all 5 regions
    def sample_stratified(pool: list[tuple[dict, dict]], count: int) -> list[tuple[dict, dict]]:
        by_prov: dict[str, list[tuple[dict, dict]]] = defaultdict(list)
        for pair in pool:
            by_prov[pair[0]["province_id"]].append(pair)
        picked: list[tuple[dict, dict]] = []
        # Ensure every available province gets at least 1
        for prov in sorted(by_prov.keys()):
            if by_prov[prov] and len(picked) < count:
                choice = rng.choice(by_prov[prov])
                picked.append(choice)
        # Fill remaining
        picked_ids = {p[1]["id"] for p in picked}
        remaining = [p for p in pool if p[1]["id"] not in picked_ids]
        rng.shuffle(remaining)
        picked.extend(remaining[: max(0, count - len(picked))])
        return picked

    sampled = (
        sample_stratified(crop_pool, 14)
        + sample_stratified(livestock_pool, 13)
        + sample_stratified(demo_pool, 13)
    )
    assert len(sampled) == 40

    spot_rows: list[dict] = []
    fail_count = 0

    for d, f in sampled:
        page_num = parse_page_num(f["source_ref"])
        if page_num is None:
            ok, detail = False, f"no page number in {f['source_ref']}"
            raw_line = ""
        else:
            lines = cache.get_page_lines(f["source_id"], page_num)
            raw_line = find_matching_line(lines, d["id"], d["name"]["en"], f["category"]) or ""
            if not raw_line:
                ok, detail = False, f"district row not found on page {page_num}"
            else:
                ok, detail = verify_fact_against_line(f, raw_line)
        if not ok:
            fail_count += 1
        spot_rows.append({
            "fact_id": f["id"],
            "province": d["province_id"],
            "category": f["category"],
            "our_value": f"{f['value']} {f['unit']} (orig: {f['original_value']} {f['original_unit']})",
            "pdf_check": detail,
            "page": f"{f['source_id']} p.{page_num}",
            "status": "PASS" if ok else "FAIL",
        })

    # 2. Eye-check 5 facts each for 5 major cities
    eye_targets = ["rahim-yar-khan", "multan", "larkana", "peshawar", "quetta"]
    dist_by_id = {d["id"]: d for d in all_districts}
    eye_sections: list[str] = []
    for tid in eye_targets:
        d = dist_by_id[tid]
        # Pick up to 2 demographics, 2 crops, 1 livestock = 5 facts
        chosen = (
            [f for f in d["facts"] if f["category"] == "demographics"][:2]
            + [f for f in d["facts"] if f["category"] in ("crops", "fruits_vegetables")][:2]
            + [f for f in d["facts"] if f["category"] == "livestock"][:1]
        )[:5]
        eye_sections.append(f"### {d['name']['en']} (`{tid}`)")
        for f in chosen:
            pnum = parse_page_num(f["source_ref"])
            raw_line = ""
            if pnum:
                lines = cache.get_page_lines(f["source_id"], pnum)
                raw_line = find_matching_line(lines, d["id"], d["name"]["en"], f["category"]) or "(row not found)"
            eye_sections.append(
                f"- **`{f['id']}`** | Stored: `{f['value']} {f['unit']}` (orig `{f['original_value']} {f['original_unit']}`) | Citation: `{f['source_id']}, {f['source_ref']}`\n"
                f"  - Raw PDF line (`pdfplumber`): `{raw_line}`"
            )

    # 3. Unit conversion audit across all facts
    unit_pairs: dict[tuple[str, str], int] = defaultdict(int)
    for d in all_districts:
        for f in d["facts"]:
            unit_pairs[(f["original_unit"], f["unit"])] += 1

    # 4. Province sums vs printed province totals
    prov_sum_rows: list[str] = []
    # Check livestock (cattle, buffaloes, sheep, goats) and major crops (wheat area, rice area, sugarcane area, cotton area)
    check_metrics = [
        ("livestock.cattle", "Cattle population (head)"),
        ("livestock.buffaloes", "Buffalo population (head)"),
        ("livestock.goats", "Goat population (head)"),
        ("crops.wheat.area", "Wheat area (acres)"),
        ("crops.rice.area", "Rice area (acres)"),
        ("crops.sugarcane.area", "Sugarcane area (acres)"),
        ("crops.cotton.area", "Cotton area (acres)"),
    ]
    for pid in ["punjab", "sindh", "kp", "balochistan"]:
        prov_obj = all_provinces.get(pid)
        if not prov_obj:
            continue
        prov_facts_by_suffix = {
            f["id"].removeprefix(f"{pid}."): f["value"] for f in prov_obj["facts"] if f["value"] is not None
        }
        for suffix, label in check_metrics:
            printed_total = prov_facts_by_suffix.get(suffix)
            if not printed_total:
                continue
            dist_sum = 0.0
            for d in all_districts:
                if d["province_id"] != pid:
                    continue
                for f in d["facts"]:
                    if f["id"].endswith(f".{suffix}") and f["value"] is not None:
                        dist_sum += float(f["value"])
            diff_pct = ((dist_sum - float(printed_total)) / float(printed_total)) * 100.0
            flag = "⚠️ DIFF > 1%" if abs(diff_pct) > 1.0 else "OK (<= 1%)"
            prov_sum_rows.append(
                f"| `{pid}` | {label} | {dist_sum:,.1f} | {float(printed_total):,.1f} | {diff_pct:+.2f}% | {flag} |"
            )

    # 5. Audit tier_b districts and districts lacking crop facts
    tier_b_dists = [d for d in all_districts if d["tier"] == "tier_b"]
    no_crop_dists = [
        d for d in all_districts
        if not any(f["category"] in ("crops", "fruits_vegetables") for f in d["facts"])
    ]
    # Check if any no_crop district name appears in MNFSR CAP Wheat (pages 20-22) or Rice (23-25)
    cap_text_sample = ""
    for pno in range(20, 29):
        cap_text_sample += "\n".join(cache.get_page_lines("mnfsr-cap-2024-25", pno)) + "\n"
    cap_up = cap_text_sample.upper()

    missing_crop_audit_rows: list[str] = []
    for d in no_crop_dists:
        variants = get_search_variants(d["id"], d["name"]["en"])
        hits = [v for v in variants if v in cap_up]
        verdict = (
            f"Found text token `{hits[0]}` in CAP pp.20-28 (check if zero/dash row or alias)"
            if hits
            else "Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district)"
        )
        missing_crop_audit_rows.append(f"| `{d['id']}` | `{d['province_id']}` | `{d['tier']}` | {verdict} |")

    # Write spotcheck.md
    md_lines = [
        "# Independent Data Audit & Spot-Check Report (Phase D, Part 1)",
        "",
        f"- **Random Seed:** `{SEED}`",
        "- **Independent Parser:** `pdfplumber` (`pdfminer.six` backend — does NOT import `extract_*.py` or `pypdf`)",
        f"- **Spot-Check Summary:** **{40 - fail_count} / 40 PASS**, **{fail_count} FAIL**",
        "",
        "## 1. Random 40-Fact Spot-Check Table",
        "",
        "| # | Fact ID | Region | Category | Our Value | Independent PDF Check (`pdfplumber`) | Citation | Status |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for i, r in enumerate(spot_rows, 1):
        md_lines.append(
            f"| {i} | `{r['fact_id']}` | `{r['province']}` | `{r['category']}` | {r['our_value']} | {r['pdf_check']} | `{r['page']}` | **{r['status']}** |"
        )

    md_lines += [
        "",
        "## 2. Human Eye-Check: 5 Facts Each for 5 Major Districts (with Raw PDF Lines)",
        "",
        *eye_sections,
        "",
        "## 3. Unit Conversion Audit",
        "",
        "| Original Unit | Stored Normalized Unit | Fact Count | Formula Applied |",
        "| :--- | :--- | ---: | :--- |",
    ]
    formulas = {
        ("000 hectares", "acres"): "`original_value × 1000 × 2.47105` (1 ha = 2.47105 ac)",
        ("hectares", "acres"): "`original_value × 2.47105` (1 ha = 2.47105 ac)",
        ("000 tonnes", "tonnes"): "`original_value × 1000`",
        ("tonnes", "tonnes"): "`original_value × 1` (no conversion)",
        ("000 bales", "bales"): "`original_value × 1000`",
        ("bales", "bales"): "`original_value × 1` (no conversion)",
        ("head", "head"): "`original_value × 1` (PBS Table 7.1 prints exact head counts, NOT '000 head')",
        ("persons", "persons"): "`original_value × 1` (exact Census 2023 count)",
        ("sq_km", "sq_km"): "`original_value × 1`",
        ("%", "%"): "`original_value × 1`",
    }
    for (ou, nu), cnt in sorted(unit_pairs.items()):
        md_lines.append(f"| `{ou}` | `{nu}` | {cnt} | {formulas.get((ou, nu), '1:1')} |")

    md_lines += [
        "",
        "## 4. Province Sums vs. Printed Province Totals (Flags Differences > 1%)",
        "",
        "| Province | Metric | Sum of Extracted Districts | Printed Province Total | Difference (%) | Status |",
        "| :--- | :--- | ---: | ---: | ---: | :--- |",
        *prov_sum_rows,
        "",
        "## 5. Audit of `tier_b` Districts & Districts Without Crop Tables",
        "",
        f"- **`tier_b` count:** `{len(tier_b_dists)}`",
        f"- **Districts without crop rows:** `{len(no_crop_dists)}` (out of `{len(all_districts)}` districts)",
        "",
        "| District ID | Province | Tier | Raw PDF Audit Finding (MNFSR CAP 2024–25 pp.20–28) |",
        "| :--- | :--- | :--- | :--- |",
        *missing_crop_audit_rows,
        "",
    ]

    report_path = REPORTS_DIR / "spotcheck.md"
    report_path.write_text("\n".join(md_lines), encoding="utf-8")

    # Print concise raw summary to stdout
    print(f"=== INDEPENDENT DATA AUDIT (SEED={SEED}) ===")
    print(f"Spot-check result: {40 - fail_count}/40 PASS, {fail_count} FAIL")
    print(f"Report written to: {report_path}")
    print("\n--- Province Sum Checks (>1% flagged) ---")
    for row in prov_sum_rows:
        print(row)
    print(f"\n--- Missing Crop Districts ({len(no_crop_dists)}) ---")
    for row in missing_crop_audit_rows:
        print(row)
    if fail_count > 0:
        print("\n--- FAILURES ---")
        for r in spot_rows:
            if r["status"] == "FAIL":
                print(r)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
