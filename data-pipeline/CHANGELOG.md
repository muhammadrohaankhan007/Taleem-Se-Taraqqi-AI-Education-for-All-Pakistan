# Data Pipeline Changelog

## 2026-11-27 — Phase B: Nationwide All-Pakistan Official Extraction
- Added modular pipeline: `fetch.py`, `normalize.py`, `build_geo.py`, `extract_census_ag.py`, `extract_crops.py`, `build.py`, `validate.py`.
- Downloaded 11 official government PDFs (`200 OK`, SHA-256 checksums recorded in `raw/manifest.json`):
  - PBS 7th Population & Housing Census 2023 Table 1 (Punjab, Sindh, KP, Balochistan, ICT)
  - MNFSR Crops Area & Production (District Wise) 2024–25 (`CAP_2024-25.pdf`)
  - PBS 7th Integrated Agricultural Census 2024–25 (Country, Punjab, Sindh, KP, Balochistan Reports, published May–Aug 2026)
- Emitted **136 district JSON files**, **7 province/territory JSON files**, **master `geo/districts.json`**, and **`sources.json`**.
- Extracted **2,395 official district facts** + **30 provincial facts** with **0 integrity errors** (`reports/data_quality.md`).

## 2026-11-27 — Phase A: Initial Geo Directory
- Extracted initial 66 Punjab & Sindh districts from PBS Census 2023 Table 1 PDFs.
