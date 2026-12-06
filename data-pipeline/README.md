# Taleem Se Taraqqi — Official Data Pipeline (`data-pipeline/`)

Idempotent Python pipeline that downloads official Pakistani government statistical PDFs, extracts verified district & provincial facts with exact page/table citations, validates integrity, and emits static JSON consumed by the React web app (`web/src/data/`). **Zero scraping occurs at runtime.**

## Pipeline Stages & CLI Commands

Run from `D:\dev\taleem-se-taraqqi\data-pipeline`:

```bash
python fetch.py              # 1. Download official PDFs into raw/<source_id>/ & write raw/manifest.json (SHA-256)
python build_geo.py          # 2. Extract PBS Census 2023 Table 1 demographics (136 districts) -> out/geo_master.json
python extract_census_ag.py  # 3. Extract PBS Ag Census 2024-25 Table 7.1 livestock -> out/livestock_2024.json
python extract_crops.py      # 4. Extract MNFSR CAP 2024-25 district crops & fruits -> out/crops_2024_25.json
python build.py              # 5. Merge, compute derived top crops, emit web/src/data/{geo,districts,provinces,sources}.json
python validate.py           # 6. Run integrity checks (0 errors required) & write reports/data_quality.md
```

## Fact Schema Contract (`web/src/schemas/districtSchema.ts`)

Every fact emitted into `web/src/data/districts/<districtId>.json` and `web/src/data/provinces/<provinceId>.json` conforms strictly to the Zod schema:
- `id`, `category`, `label { en, ur, sd }`
- `value`, `unit`, `original_value`, `original_unit`
- `season` (`annual | kharif | rabi | n/a`), `year`
- `source_id` (must exist in `raw/manifest.json`), `source_ref` (`Table X, page Y`), `retrieved_on` (`YYYY-MM-DD`)
- `confidence` (`official | derived | placeholder`), `notes`

## Dependencies
Python 3.11+ with `pypdf` (`pip install pypdf`).
