# Known Issues Log

*Last Updated: 2026-11-28 (Phase D)*

| ID | Phase | Description | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| KI-001 | Pre-Phase A | `web/src/components/tools/WaterPurifierTool.tsx` (unreferenced legacy file) contains unverified chlorine drop counts. | **CLOSED (Deleted in Phase D)** | Entire unreferenced `web/src/components/tools/` folder deleted; replaced by cited `health.l1.safewater.02` lesson (boiling + clean covered storage, zero chemical quantities) and locked with Vitest existence check. |
| KI-002 | Phase A | `en.json` `landing.previewFact1/2/3` mislabeled Census 2023 Population / Area / Urban % as Crop Area / Livestock / Market Rates. | **CLOSED (Fixed in Phase B)** | Fixed in `web/src/i18n/locales/en.json` and locked with unit test in `phaseB.test.ts` + E2E assertion in `phaseB.spec.ts`. |
| KI-003 | Phase A | Browser `window.speechSynthesis` rarely ships native Sindhi (`sd-PK`) or Urdu (`ur-PK`) voices on desktop OS. | Known platform limit | Handled via `SpeechNoticeBadge` (text-mode fallback notice) without blocking interaction. |
| KI-004 | Phase B / D | 16 urban/newly-carved/merged districts (down from 23 after Phase D recovered 7 MNFSR aliases) lack separate crop rows in MNFSR CAP 2024–25; Punjab Cattle district sum is `-2.14%` below province total because Cholistan is a non-district row in Table 7.1, and KP Buffalo is `-1.00%` due to 1 newly carved district. | Tracked in `DATA_GAPS.md` & `spotcheck.md` | Automatically handled via `tier_b` + Section E Provincial Context Fallback in `DistrictHubScreen.tsx`. |
| KI-005 | Phase C / D | All 62 lesson JSON files and trilingual UI strings are AI-drafted (`review_status: "ai_draft"`) and require native Urdu/Sindhi speaker and subject/health expert review before pilot deployment. | Open (Human review required) | Visible `"AI draft – pending native review"` badge shown across curriculum, lesson, business, and health screens; tracked in `CONTENT_REVIEW.md`. |
| KI-006 | Phase F | Learner progress and family profiles are stored in browser `localStorage` (not a cloud database); clearing browser data erases local progress unless exported via Settings JSON export. | Known prototype scope | Documented transparently in `STATUS.md` and `demo/WHAT_IS_REAL.md`; cloud sync is planned after Phase E. |
