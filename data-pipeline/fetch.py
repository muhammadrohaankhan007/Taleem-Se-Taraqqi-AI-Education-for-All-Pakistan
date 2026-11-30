"""
data-pipeline/fetch.py
Idempotent official source downloader for Taleem Se Taraqqi (Phase B).
Downloads verified Pakistani government PDFs/Excel files into data-pipeline/raw/<source_id>/
and records URL, SHA-256 hash, byte size, HTTP status, and retrieval date in raw/manifest.json.
Never substitutes unofficial sources.
"""
import hashlib
import json
import ssl
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = Path(__file__).resolve().parent / "raw"
MANIFEST_PATH = RAW_DIR / "manifest.json"
RETRIEVED_ON = date.today().isoformat()

OFFICIAL_SOURCES = [
    # 1. PBS 7th Population & Housing Census 2023 (Table 1 - All Provinces & ICT)
    {
        "source_id": "pbs-census-2023-punjab",
        "title": "Pakistan Bureau of Statistics — 7th Population & Housing Census 2023, Table 1 (Punjab Districts)",
        "year": "2023",
        "url": "https://www.pbs.gov.pk/wp-content/uploads/census_tables/tables/table_1_punjab_districts.pdf",
        "filename": "table_1_punjab_districts.pdf",
    },
    {
        "source_id": "pbs-census-2023-sindh",
        "title": "Pakistan Bureau of Statistics — 7th Population & Housing Census 2023, Table 1 (Sindh Districts)",
        "year": "2023",
        "url": "https://www.pbs.gov.pk/wp-content/uploads/census_tables/tables/table_1_sindh_districts.pdf",
        "filename": "table_1_sindh_districts.pdf",
    },
    {
        "source_id": "pbs-census-2023-kp",
        "title": "Pakistan Bureau of Statistics — 7th Population & Housing Census 2023, Table 1 (Khyber Pakhtunkhwa Districts)",
        "year": "2023",
        "url": "https://www.pbs.gov.pk/wp-content/uploads/census_tables/tables/table_1_kp_districts.pdf",
        "filename": "table_1_kp_districts.pdf",
    },
    {
        "source_id": "pbs-census-2023-balochistan",
        "title": "Pakistan Bureau of Statistics — 7th Population & Housing Census 2023, Table 1 (Balochistan Districts)",
        "year": "2023",
        "url": "https://www.pbs.gov.pk/wp-content/uploads/census_tables/tables/table_1_balochistan_districts.pdf",
        "filename": "table_1_balochistan_districts.pdf",
    },
    {
        "source_id": "pbs-census-2023-ict",
        "title": "Pakistan Bureau of Statistics — 7th Population & Housing Census 2023, Table 1 (Islamabad Capital Territory)",
        "year": "2023",
        "url": "https://www.pbs.gov.pk/wp-content/uploads/census_tables/tables/table_1_islamabad.pdf",
        "filename": "table_1_islamabad.pdf",
    },
    # 2. MNFSR Crops Area & Production (District Wise) 2024-25 — All of Pakistan
    {
        "source_id": "mnfsr-cap-2024-25",
        "title": "Ministry of National Food Security & Research (MNFSR) — Crops Area & Production (District Wise) 2024-25",
        "year": "2024-25",
        "url": "https://mnfsr.gov.pk/SiteImage/Publication/CAP%202024-25.pdf",
        "filename": "CAP_2024-25.pdf",
    },
    # 3. PBS 7th Integrated Agricultural Census 2024-25 (Country & Provincial Reports)
    {
        "source_id": "pbs-ag-census-2024-country",
        "title": "Pakistan Bureau of Statistics — 7th Integrated Agricultural Census 2024-25 (Country Report, June 2026)",
        "year": "2024-25",
        "url": "https://www.pbs.gov.pk/wp-content/uploads/2020/07/IAC-Country-Report-02-06-2026-2.pdf",
        "filename": "IAC-Country-Report-2026.pdf",
    },
    {
        "source_id": "pbs-ag-census-2024-punjab",
        "title": "Pakistan Bureau of Statistics — 7th Integrated Agricultural Census 2024-25 (Punjab Report, May 2026)",
        "year": "2024-25",
        "url": "https://www.pbs.gov.pk/wp-content/uploads/2020/07/IAC-Punjab-Report-25-05-2026-1-1.pdf",
        "filename": "IAC-Punjab-Report-2026.pdf",
    },
    {
        "source_id": "pbs-ag-census-2024-sindh",
        "title": "Pakistan Bureau of Statistics — 7th Integrated Agricultural Census 2024-25 (Sindh Report, May 2026)",
        "year": "2024-25",
        "url": "https://www.pbs.gov.pk/wp-content/uploads/2020/07/IAC-Sindh-Report-25-05-2026-1-1.pdf",
        "filename": "IAC-Sindh-Report-2026.pdf",
    },
    {
        "source_id": "pbs-ag-census-2024-kp",
        "title": "Pakistan Bureau of Statistics — 7th Integrated Agricultural Census 2024-25 (KP Report, August 2026)",
        "year": "2024-25",
        "url": "https://www.pbs.gov.pk/wp-content/uploads/2020/07/KP-Report-31-08-2026-Final.pdf",
        "filename": "IAC-KP-Report-2026.pdf",
    },
    {
        "source_id": "pbs-ag-census-2024-balochistan",
        "title": "Pakistan Bureau of Statistics — 7th Integrated Agricultural Census 2024-25 (Balochistan Report, August 2026)",
        "year": "2024-25",
        "url": "https://www.pbs.gov.pk/wp-content/uploads/2020/07/Balochistan-Report-31-08-2026-Final.pdf",
        "filename": "IAC-Balochistan-Report-2026.pdf",
    },
]


def download_all() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    headers = {"User-Agent": "Mozilla/5.0 (TaleemSeTaraqqi-DataPipeline/1.0)"}

    entries = []
    for src in OFFICIAL_SOURCES:
        target_dir = RAW_DIR / src["source_id"]
        target_dir.mkdir(parents=True, exist_ok=True)
        out_path = target_dir / src["filename"]

        if out_path.exists() and out_path.stat().st_size > 1000:
            data = out_path.read_bytes()
            sha = hashlib.sha256(data).hexdigest()
            print(f"[CACHED] {src['source_id']}: {len(data):,} bytes")
            entries.append({**src, "local_path": f"{src['source_id']}/{src['filename']}", "sha256": sha, "bytes": len(data), "retrieved_on": RETRIEVED_ON, "http_status": 200})
            continue

        try:
            req = urllib.request.Request(src["url"], headers=headers)
            with urllib.request.urlopen(req, timeout=90, context=ctx) as resp:
                data = resp.read()
                status = getattr(resp, "status", 200)
            out_path.write_bytes(data)
            sha = hashlib.sha256(data).hexdigest()
            print(f"[OK] {src['source_id']}: {status} {len(data):,} bytes sha256={sha[:12]}")
            entries.append({**src, "local_path": f"{src['source_id']}/{src['filename']}", "sha256": sha, "bytes": len(data), "retrieved_on": RETRIEVED_ON, "http_status": status})
        except Exception as exc:
            print(f"[FAIL] {src['source_id']}: {exc}")
            entries.append({**src, "local_path": None, "sha256": None, "bytes": 0, "retrieved_on": RETRIEVED_ON, "http_status": None, "error": str(exc)})

    manifest = {
        "retrieved_on": RETRIEVED_ON,
        "sources": entries,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Manifest written to {MANIFEST_PATH} ({len(entries)} sources)")


if __name__ == "__main__":
    download_all()
