# HUMAN TODO — Actions Only a Human Can Complete

*Last Updated: 2026-11-27*

## 1. Firebase Google Sign-In Configuration (Phase A)
Without these environment variables, the app runs with a clearly labelled local **`DEMO`** sign-in fallback and never fakes a Google login screen.

1. Go to [Firebase Console](https://console.firebase.google.com/) and create a project (e.g., `taleem-se-taraqqi`).
2. In **Build -> Authentication -> Sign-in method**, enable **Google**.
3. In **Authentication -> Settings -> Authorized domains**, add:
   - `localhost`
   - Your Netlify production domain (e.g., `<your-site>.netlify.app`)
4. In **Project settings -> Your apps**, register a Web app and copy the config values into `web/.env` (never commit `web/.env`):
   ```env
   VITE_FIREBASE_API_KEY=...
   VITE_FIREBASE_AUTH_DOMAIN=...
   VITE_FIREBASE_PROJECT_ID=...
   VITE_FIREBASE_APP_ID=...
   ```
5. Add the exact same 4 variables in **Netlify -> Site configuration -> Environment variables**.

## 2. Fill Real Project Credibility Metadata (`web/src/content/site.json`)
Replace all `{{PLACEHOLDER}}` values in `web/src/content/site.json` with real, verified names:
- Team member names
- Institution / university name
- Supervisor name(s)
- Contact email / address
- Planned pilot locations (keep labelled as *planned*, never as achieved)

## 3. Native-Speaker & Subject-Expert Content Review
All AI-drafted Urdu and Sindhi translations and lessons are marked `review_status: "ai_draft"`. Assign native Urdu, native Sindhi, and subject reviewers in `CONTENT_REVIEW.md` before removing the `AI draft – pending review` badge.

## 4. Official Source Downloads Blocked from Automated Fetch (Phase B)
- `https://crs-agripunjab.punjab.gov.pk/` failed DNS resolution on 2026-11-27. If Punjab Crop Reporting Service PDFs are needed and not mirrored on `agripunjab.punjab.gov.pk`, download them manually into `data-pipeline/raw/` (exact filenames will be listed in Phase B).
