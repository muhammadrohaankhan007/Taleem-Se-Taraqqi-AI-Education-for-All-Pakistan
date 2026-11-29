# What Is Real, What Is Draft, and What Is Pending

*Last Updated: 2026-11-29 · Prototype Scope Transparency Sheet*

---

## Where Data Is Stored (Database / Backend Honesty)
- **Firebase:** Used **only** for optional Google Sign-In (`VITE_FIREBASE_*` environment variables). When absent, the app runs in clearly labelled local `DEMO` sign-in mode.
- **Learner Progress & Family Profiles:** Stored strictly in the **browser's `localStorage`** (keyed by signed-in user ID), with JSON export and full delete controls in `/settings`. **`localStorage` is browser storage, not a cloud database.**
- **District Statistics:** **Static JSON files** (`web/src/data/districts/*.json`) generated programmatically from official government PDFs and bundled into the Vite build.
- **`backend/` and `mobile/`:** **Not used** in this web prototype (parked folders, untouched).

---

## 1. What Is Real Right Now
- **Official Cited All-Pakistan District Data:** 136 districts across Punjab (36), Sindh (30), KP (35), Balochistan (34), and ICT (1) with **2,489 facts** programmatically extracted from 11 official PBS Census 2023, PBS Agricultural Census 2024–25 (Table 7.1), and MNFSR CAP 2024–25 PDFs (`data-pipeline/raw/manifest.json` with SHA-256 hashes). Independently spot-checked (`pdfplumber` vs `pypdf`): **40/40 PASS (0 FAIL)**.
- **Working 8-Part Lesson Engine:** 62 schema-validated trilingual lessons across 6 subjects (Languages 8, Math 24, Science 7, Agriculture 7, Health & Safety 7, Enterprise 9) with live district fact cards, worked examples, progressive hints, 5 mixed question types, `>= 80%` mastery gate with remediation, per-subject placement, and Leitner spaced review.
- **Tested Business Simulators:** Pure unit-tested Profit & Loss, Break-Even, Monthly Budget, and Pakistani Local Unit Converter (`maund`, `seer`, `acre`, `kanal`, `marla`) operating strictly on learner-typed numbers.
- **Deterministic Safety Rule Engine:** Flags critical emergencies (chest pain, snakebite, seizures, poisoning, downer livestock) and refuses medicine-dosing, chlorine/bleach/pesticide quantity, and diagnosis queries in English, Urdu, and Sindhi.
- **True 3-Language UI & Offline Fonts:** Instant English / Urdu / Sindhi switching with automatic LTR/RTL flipping and locally bundled `@fontsource` Inter, Noto Naskh Arabic, and Noto Nastaliq Urdu fonts (zero external CDN).

---

## 2. What Is AI-Drafted (Pending Human Review)
- All 62 lesson JSONs, trilingual UI translations (`en.json`, `ur.json`, `sd.json`), and Urdu/Sindhi district transliterations are marked **`review_status: "ai_draft"`** with visible UI badges until reviewed by native Urdu/Sindhi speakers, teachers, and health/agriculture experts (`CONTENT_REVIEW.md`).
- Project credibility metadata in `web/src/content/site.json` contains `{{PLACEHOLDER}}` markers to be filled by the human team.

---

## 3. What Is Honestly "Data Pending"
- **Gilgit-Baltistan (GB) & Azad Jammu & Kashmir (AJK):** Not published in PBS Census 2023 Table 1 or MNFSR CAP PDFs; shown honestly as `tier_c` / `Data pending`.
- **16 Urban / Newly Carved / Merged Districts** (e.g., Karachi sub-districts, Chitral/Kohistan splits): Confirmed absent as separate crop rows in MNFSR CAP 2024–25; shown with Provincial Context Fallback.
- **AMIS Daily Market Prices & SMEDA District Profiles:** Not extracted as static PDFs; UI states *"Data pending — ask your local market committee or facilitator."*

---

## 4. What Is Not Built Yet (Future Phases)
- **Phase E:** Parent / Facilitator analytics dashboards and a grounded conversational Ustad AI tutor.
- **Cloud Database & Sync:** Cross-device learner sync via a real backend/database (currently `localStorage` only).
- **Recorded Human Audio:** Native human Urdu and Sindhi voiceovers (currently browser `speechSynthesis` with text-mode fallback).
- **Native Mobile App:** Flutter app in `mobile/` is parked; current prototype is a mobile-responsive web app.
