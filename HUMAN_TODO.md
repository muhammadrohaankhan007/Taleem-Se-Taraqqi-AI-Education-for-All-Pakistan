# HUMAN TODO — Actions Only a Human Can Complete

*Last Updated: 2026-11-27 (Phase B)*

## 1. Firebase Google Sign-In Configuration (Phase A)
Without these environment variables, the app runs with a clearly labelled local **`DEMO`** sign-in fallback and never fakes a Google login screen.

1. Create a Firebase project at [Firebase Console](https://console.firebase.google.com/) and enable **Authentication -> Google**.
2. Add authorized domains: `localhost` and your Netlify production domain.
3. Copy the web app config into `web/.env` (never commit `web/.env`):
   ```env
   VITE_FIREBASE_API_KEY=...
   VITE_FIREBASE_AUTH_DOMAIN=...
   VITE_FIREBASE_PROJECT_ID=...
   VITE_FIREBASE_APP_ID=...
   ```
4. Add the exact same 4 variables in Netlify site environment settings.

## 2. Fill Real Project Credibility Metadata (`web/src/content/site.json`)
Replace all `{{PLACEHOLDER}}` values in `web/src/content/site.json` with verified team, institution, supervisor, and contact details.

## 3. Optional Manual Downloads for Blocked / Non-PBS Sources (Phase B)
All 11 core national & provincial PDFs (PBS Census 2023, PBS Ag Census 2024–25, MNFSR CAP 2024–25) downloaded programmatically with `200 OK`. The following supplemental sources could not be fetched automatically:
- **Gilgit-Baltistan & AJK Census / Agriculture bulletins:** Download official GB Planning & Development Dept (`gbpnd.gov.pk`) and AJK Planning & Development Dept (`pndajk.gov.pk`) statistical yearbooks into `data-pipeline/raw/gb/` and `data-pipeline/raw/ajk/`.
- **Punjab CRS (`https://crs-agripunjab.punjab.gov.pk/`):** Host failed DNS on 2026-11-27; if needed beyond MNFSR CAP 2024–25, check `https://agripunjab.punjab.gov.pk/crs-crop-estimates` manually.
- **Balochistan BoS (`https://bos.balochistan.gov.pk/`):** Host failed DNS on 2026-11-27; Balochistan Census 2023, Ag Census 2024–25, and MNFSR CAP 2024–25 are already extracted.

## 4. Native-Speaker & Subject-Expert Content Review
Review all `ai_draft` files listed in `CONTENT_REVIEW.md` before removing the `"AI draft – pending native review"` badge.
