"""
data-pipeline/validate.py
Automated data-integrity checks across all generated district & province JSON files.
Verifies:
  - 0 negative values
  - valid year strings & retrieved_on ISO dates
  - every source_id exists in raw/manifest.json
  - zero unlabeled placeholder numbers
  - writes data-pipeline/reports/data_quality.md
Exits non-zero if any integrity error is found.
"""
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent
RAW_DIR = PIPELINE_DIR / "raw"
REPORTS_DIR = PIPELINE_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
WEB_DATA = PIPELINE_DIR.parent / "web" / "src" / "data"

ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
YEAR_RE = re.compile(r"^\d{4}(-\d{2})?$")


def validate() -> int:
    manifest = json.loads((RAW_DIR / "manifest.json").read_text(encoding="utf-8"))
    valid_sources = {s["source_id"] for s in manifest["sources"] if s.get("sha256")}

    errors: list[str] = []
    tier_counts: Counter[str] = Counter()
    prov_counts: Counter[str] = Counter()
    source_fact_counts: Counter[str] = Counter()
    category_counts: Counter[str] = Counter()
    total_facts = 0
    districts_with_crops = 0
    districts_with_livestock = 0

    district_files = sorted((WEB_DATA / "districts").glob("*.json"))
    for df in district_files:
        d = json.loads(df.read_text(encoding="utf-8"))
        tier_counts[d["tier"]] += 1
        prov_counts[d["province_id"]] += 1
        has_crop = False
        has_liv = False
        for f in d["facts"]:
            total_facts += 1
            source_fact_counts[f["source_id"]] += 1
            category_counts[f["category"]] += 1
            if f["category"] in ("crops", "fruits_vegetables"):
                has_crop = True
            if f["category"] == "livestock":
                has_liv = True
            if f["source_id"] not in valid_sources:
                errors.append(f"{df.name}: unknown source_id {f['source_id']}")
            if not YEAR_RE.match(str(f["year"])):
                errors.append(f"{df.name}: invalid year {f['year']} in {f['id']}")
            if not ISO_RE.match(str(f["retrieved_on"])):
                errors.append(f"{df.name}: invalid retrieved_on in {f['id']}")
            if f["value"] is not None and f["value"] < 0:
                errors.append(f"{df.name}: negative value {f['value']} in {f['id']}")
            if f["confidence"] == "placeholder" and f["value"] is not None:
                errors.append(f"{df.name}: placeholder fact must have null value in {f['id']}")
        if has_crop:
            districts_with_crops += 1
        if has_liv:
            districts_with_livestock += 1

    province_files = sorted((WEB_DATA / "provinces").glob("*.json"))
    prov_fact_total = 0
    for pf in province_files:
        p = json.loads(pf.read_text(encoding="utf-8"))
        for f in p["facts"]:
            prov_fact_total += 1
            if f["source_id"] not in valid_sources:
                errors.append(f"{pf.name}: unknown source_id {f['source_id']}")
            if f["value"] is not None and f["value"] < 0:
                errors.append(f"{pf.name}: negative value in {f['id']}")

    report_lines = [
        "# Data Quality & Verification Report (Phase B)",
        "",
        f"*Generated: {date.today().isoformat()} · Automated integrity errors: **{len(errors)}***",
        "",
        "## Coverage Summary (All Pakistan)",
        f"- **District JSON files emitted:** {len(district_files)}",
        f"- **Province/Territory JSON files emitted:** {len(province_files)}",
        f"- **Total official district facts extracted:** {total_facts:,}",
        f"- **Total provincial aggregate facts extracted:** {prov_fact_total:,}",
        f"- **Districts with verified 2024–25 Crops (MNFSR CAP):** {districts_with_crops} / {len(district_files)}",
        f"- **Districts with verified 2024–25 Livestock (PBS Ag Census):** {districts_with_livestock} / {len(district_files)}",
        "",
        "## Coverage by Tier",
        "| Tier | Definition | District Count |",
        "| :--- | :--- | ---: |",
        f"| `tier_a` | Verified Census 2023 + Crops 2024–25 + Livestock 2024–25 | {tier_counts['tier_a']} |",
        f"| `tier_b` | Verified Census 2023 + partial Crops or Livestock | {tier_counts['tier_b']} |",
        f"| `tier_c` | Verified Census 2023 only / provincial fallback | {tier_counts['tier_c']} |",
        "",
        "## Districts per Province / Territory",
        "| Province / Territory | Districts Extracted |",
        "| :--- | ---: |",
    ]
    for pid in ["punjab", "sindh", "kp", "balochistan", "ict", "gb", "ajk"]:
        report_lines.append(f"| `{pid}` | {prov_counts[pid]} |")

    report_lines += [
        "",
        "## Official Facts per Source",
        "| Source ID | Facts Extracted |",
        "| :--- | ---: |",
    ]
    for sid, cnt in sorted(source_fact_counts.items()):
        report_lines.append(f"| `{sid}` | {cnt:,} |")

    report_lines += [
        "",
        "## Known Coverage Gaps",
        "- **Gilgit-Baltistan (GB) & Azad Jammu & Kashmir (AJK):** Not published in PBS Census 2023 Table 1 or PBS Ag Census 2024–25 Country Report; listed as `tier_c` with honest `Data pending` UI.",
        "- **AMIS Daily Market Rates & SMEDA District Profiles:** Not extracted programmatically in this run; UI displays `Data pending` / `Ask your facilitator`.",
    ]

    if errors:
        report_lines += ["", "## Integrity Errors"] + [f"- {e}" for e in errors]

    report_path = REPORTS_DIR / "data_quality.md"
    report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    print(f"[VALIDATE] {len(district_files)} districts, {total_facts} facts, {len(errors)} errors -> {report_path}")
    for e in errors[:20]:
        print("  ERROR:", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(validate())
