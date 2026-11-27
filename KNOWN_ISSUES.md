# Known Issues Log

*Last Updated: 2026-11-27 (Phase C)*

| ID | Phase | Description | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| KI-001 | Pre-Phase A | `web/src/components/tools/WaterPurifierTool.tsx` (unreferenced legacy file) contains unverified chlorine drop counts. | Open (scheduled for Phase D replacement) | Not rendered in Phase A/B/C routes; will be replaced with cited boiling/filtration concepts only in Phase D. |
| KI-002 | Phase A | `en.json` `landing.previewFact1/2/3` mislabeled Census 2023 Population / Area / Urban % as Crop Area / Livestock / Market Rates. | **CLOSED (Fixed in Phase B)** | Fixed in `web/src/i18n/locales/en.json` and locked with unit test in `phaseB.test.ts` + E2E assertion in `phaseB.spec.ts`. |
| KI-003 | Phase A | Browser `window.speechSynthesis` rarely ships native Sindhi (`sd-PK`) or Urdu (`ur-PK`) voices on desktop OS. | Known platform limit | Handled via `SpeechNoticeBadge` (text-mode fallback notice) without blocking interaction. |
| KI-004 | Phase B | 1 of 136 PBS Census districts (a newly carved KP district) and 24 urban/split districts lack matching rows in PBS Ag Census Table 7.1 or MNFSR CAP 2024–25. | Tracked in `DATA_GAPS.md` | Automatically handled via `tier_b` + Section E Provincial Context Fallback in `DistrictHubScreen.tsx`. |
| KI-005 | Phase C | All 32 Languages & Math lesson JSON files are AI-drafted (`review_status: "ai_draft"`) and require native Urdu/Sindhi speaker and subject-teacher review before pilot deployment. | Open (Human review required) | Visible `"AI draft – pending native review"` badge shown on curriculum and lesson screens; tracked in `CONTENT_REVIEW.md`. |
