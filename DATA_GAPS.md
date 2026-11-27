# Data Gaps Log

*Last Updated: 2026-11-27 (Phase B Audit)*

Per Rule 0.1 & 0.2: every number must be programmatically extracted from an official government source in `data-pipeline/raw/manifest.json`. Where an official source was unreachable or lacks a sub-table, the UI displays **"Data pending"** and the gap is recorded below.

| Scope | Missing Data | Exact Reason / Error | Current UI Behavior |
| :--- | :--- | :--- | :--- |
| **Gilgit-Baltistan (GB)** & **Azad Jammu & Kashmir (AJK)** | District-level Census 2023 demographics, Crops 2024–25, Livestock 2024–25 | Not published in PBS Census 2023 Table 1 PDFs, PBS Ag Census 2024–25 Country Report Table 7.1, or MNFSR CAP 2024–25 | Listed in Province selector as `tier_c` with honest `"Data pending"` banner |
| **AMIS Daily Market Rates** (`pitb.gov.pk/node/2960` / `agripunjab.punjab.gov.pk`) | District mandi daily/weekly commodity prices | Rate sheets are dynamic web tables / not static downloadable district PDFs | Section D displays honest `"Data pending — Ask your local facilitator"` |
| **SMEDA District Profiles & Pre-Feasibility Studies** (`smeda.org`) | District-level industry/trade profiles | Not programmatically extracted in Phase B (scheduled for Phase D Enterprise integration) | Section D displays honest `"Data pending"` |
| **Punjab Crop Reporting Service** (`https://crs-agripunjab.punjab.gov.pk/`) | Supplemental Kharif/Rabi final estimates | DNS resolution failed (`The remote name could not be resolved`) | Covered instead by official MNFSR `CAP 2024-25.pdf` (112 districts) |
| **Balochistan Bureau of Statistics** (`https://bos.balochistan.gov.pk/`) | Supplemental provincial agricultural bulletin | DNS resolution failed (`getaddrinfo failed`) | Covered by official PBS Census 2023 (34 districts), PBS Ag Census 2024–25 Balochistan Report (34 districts), and MNFSR `CAP 2024-25.pdf` |
| **24 Urban / Newly Split Districts** (e.g., Karachi sub-districts, newly created districts) | District-specific crop rows in MNFSR CAP 2024–25 (112 of 136 districts have non-zero crop rows; 135 of 136 have livestock rows) | Urban districts report zero/merged crop area in MNFSR CAP | Marked `tier_b`; District Hub automatically displays **Section E: Provincial Context Fallback** alongside verified district demographics & livestock |
