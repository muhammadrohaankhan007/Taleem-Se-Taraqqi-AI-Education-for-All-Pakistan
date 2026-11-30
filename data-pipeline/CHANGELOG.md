# Data Pipeline Changelog

## 2026-11-30 — Phase E0 (Voice Dialect Selector & UI Polish — No District Data Changes)
- Zero changes to extracted district/province statistics (2,489 official facts across 136 districts remain untouched).
- Added optional `speech: { hi?: string, en?: string }` to `web/src/schemas/lessonSchema.ts` and populated curated `ai_draft` Devanagari `speech.hi` respellings across all 8 language-track lessons (`languages/l0/*.json`, `languages/l1/*.json`) for the Hindi-accent voice reading mode.

## 2026-11-29 — Phase F (Production Build Verification)
- Re-verified `audit_spotcheck.py` (40/40 PASS, 0 FAIL) and `validate.py` (136 districts, 2,489 facts, 0 errors) against the Vercel production build and Demo Pack (`demo/WHAT_IS_REAL.md`).

## 2026-11-28 — Phase D (Part 1 Independent Audit & Alias Recovery)
- Added independent spot-check auditor `data-pipeline/audit_spotcheck.py` using `pdfplumber` (`pdfminer.six` backend — does not import `extract_*.py` or `pypdf`) with fixed seed `20261128`.
- **Spot-Check Result:** **40/40 PASS (0 FAIL)** across all 5 regions (Crops, Livestock, Demographics); full report at `data-pipeline/reports/spotcheck.md`.
- **Recovered 7 District Crop Aliases in `normalize.py`:** `M. Garh` → `muzaffargarh`, `Umarkot` → `umer-kot`, `Torgar` → `torghar`, `Sawabi` → `swabi`, `Bunir` → `buner`, `Musa Khail` → `musakhel`, `Dera Bughti` → `dera-bugti`.
- Re-extracted MNFSR CAP 2024–25 and rebuilt all 136 district JSONs:
  - Districts with official crop tables increased from **113 → 120** (remaining 16 confirmed absent/merged in MNFSR CAP pp.20–28).
  - Total official district facts increased from **2,411 → 2,489** (`validate.py`: **0 errors**).
- Documented province-sum diffs `> 1%` transparently (Punjab Cattle `-2.14%` due to non-district `Cholistan` row in Table 7.1; KP Buffalo `-1.00%` due to 1 newly carved district; Sindh and Balochistan `0.00%`).
- Added `data-pipeline/generate_phase_d_lessons.py` emitting 30 new trilingual lessons (Science 7, Agriculture 7, Health & Safety 7, Enterprise 9) and lightweight lazy-load `manifest.json` indexing all 62 lessons.

## 2026-11-27 — Phase B (Initial Nationwide Extraction)
- Downloaded 11 official PBS & MNFSR government PDFs into `data-pipeline/raw/` with SHA-256 checksums in `manifest.json`.
- Extracted 136 official Census 2023 districts and 2,411 official district facts (`0` validation errors).
