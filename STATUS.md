# Taleem Se Taraqqi — Status Tracker (Phase 2)

*Last Updated: 2026-12-06 · Branch: `feat/react-web-prototype` · Workspace: `D:\dev\taleem-se-taraqqi`*

> **Boundary Guarantee:** Parked folders (`mobile/`, `backend/`, `admin-web/`, `docker-compose.yml`) are 100% untouched.
>
> **Storage / Backend Honesty:**
> - **Firebase:** Optional Google Sign-In only (local `DEMO` sign-in when `VITE_FIREBASE_*` keys are unset).
> - **Learner Progress & Family Profiles:** Stored strictly in browser `localStorage` (not a cloud database), with JSON export & delete in `/settings`.
> - **District Statistics:** Static JSON files (`web/src/data/districts/*.json`) generated from official PDFs and bundled into the Vite build.
> - **`backend/` & `mobile/`:** Not used in this web prototype.

## Phase Progress

- [x] **Phase A: Foundation** *(COMPLETE — commit `f550e69`)*
  - Real `react-router-dom` routing with public landing + auth-guarded routes.
  - Typed `i18next` across 11 namespaces (`en`, `ur`, `sd`), bundled `@fontsource` fonts (Noto Naskh Arabic default + optional Nastaliq toggle + Inter), RTL/LTR switching, zero-hardcoded-strings Vitest check.
  - Editorial journal-style Landing page (`/`) driven by `web/src/content/site.json`.
  - Firebase Google Auth + honest `DEMO` local fallback + Family Learning Account (up to 6 profiles) + child consent screen + Settings (sign out, JSON export, delete data).
- [x] **Phase B: All-Pakistan Official Data Extraction & District Hub** *(COMPLETE — commit `d56a8d6`)*
  - Downloaded 11 official Pakistani government PDFs into `data-pipeline/raw/` with SHA-256 checksums in `data-pipeline/raw/manifest.json`.
  - Extracted **136 official Census 2023 districts** (Punjab 36, Sindh 30, KP 35, Balochistan 34, ICT 1) + honest `gb` & `ajk` territory entries (`tier_c`).
  - Extracted **2,411 official district facts** (`1,328` MNFSR CAP 2024–25 crop/fruit facts across 113 districts + `675` PBS Ag Census 2024–25 Table 7.1 livestock facts across 135 districts + `408` PBS Census 2023 demographics facts across 136 districts) + **30 provincial aggregate facts**.
  - Coverage tiers: **112 `tier_a`** (Census + Crops + Livestock), **24 `tier_b`** (Census + partial Crops/Livestock), **0 `tier_c`** among PBS Census districts (`gb` and `ajk` territories remain `tier_c` with honest `Data pending` UI).
  - Fixed Phase A mislabeled-census-metrics bug in `en.json` and rebuilt real `DistrictHubScreen.tsx` with Sections A–F (Demographics, Crops & Derived Top Crops, Livestock, Markets Pending, Provincial Context Fallback, Freshness Bar & Report Wrong Data).
  - Data quality report committed at [data-pipeline/reports/data_quality.md](data-pipeline/reports/data_quality.md) (**0 integrity errors**).
- [x] **Phase C: Learning Engine + Core Subjects (Languages L0–L1, Math L1–L3)** *(COMPLETE — commit `33514c1`)*
  - Strict Zod lesson schema (`web/src/schemas/lessonSchema.ts`) with explicit `[Not yet translated]` fallback protection (`resolveLocalized`) and runtime-validated lesson loader (`web/src/services/lessonLoader.ts`).
  - **32 schema-valid trilingual lessons** (`review_status: "ai_draft"`): **8 Languages** (L0–L1: Urdu, Sindhi, English) + **24 Mathematics** (8 in L1, 8 in L2, 8 in L3), each with 2+ explain blocks (including live Phase B `district_fact` cards), step-by-step worked example, 4–6 mixed practice items, 5-item mastery quiz, and targeted remediation.
  - Full 8-part teacher-style lesson engine (`LessonPlayerScreen.tsx` + `ExerciseRenderer.tsx`) supporting `multiple_choice`, `numeric`, `ordering`, `matching`, and `drag_to_sort`, progressive stepped hints, per-answer right/wrong explanations, `>= 80%` mastery gate with targeted remediation on `< 80%`, and deterministic Leitner spaced review (`spacedReview.ts` + `SpacedReviewScreen.tsx`).
  - Adaptive Skill Map (`SubjectCurriculumScreen.tsx` at `/lessons` & `/curriculum/:subject`), per-subject Placement Check (`PlacementQuizScreen.tsx` at `/placement`), and Home Hub progress/recommendation integration persisted per-account in `accountStorage.ts`.
- [x] **Phase D: Independent Data Audit, Lesson Quality Fixes, Science/Agri/Health & Start-a-Business** *(COMPLETE)*
  - **Part 1 Independent Audit:** `data-pipeline/audit_spotcheck.py` (independent `pdfplumber` parser, fixed seed `20261128`) passed **40/40 PASS (0 FAIL)** and recovered 7 missing district crop aliases (`muzaffargarh`, `umer-kot`, `torghar`, `swabi`, `buner`, `musakhel`, `dera-bugti`), increasing extracted facts from `2,411` → **`2,489`** (`120` districts with crop tables; `16` confirmed urban/newly-carved/merged gaps). Report at [data-pipeline/reports/spotcheck.md](data-pipeline/reports/spotcheck.md).
  - **Part 2 Quality & Bundle:** Audited templating honestly, hand-wrote 6 rich non-templated lessons (2 Urdu, 2 Sindhi, 2 Math), added Vitest math answer recomputation & alphabet audit, converted `lessonLoader.ts` to lazy dynamic loading via `manifest.json`, and deleted unreferenced legacy `web/src/components/tools/` (including `WaterPurifierTool.tsx` — closing KI-001).
  - **Part 3 New Subjects:** Added **21 new trilingual lessons** (**7 Science**, **7 Agriculture**, **7 Health & Safety** with mandatory `"When to Get Professional Help"` box, zero dosing/chemical quantities, cited to SNC/PARC/WHO/UNICEF/NDMA/MoNHSRC).
  - **Part 4 Start-a-Business (`/business`):** Built Opportunity Finder (district top crops/livestock with clear non-guarantee disclaimer + derived formula), **9 Business Basics lessons (L2–L3)** (**62 total lessons** across 6 subjects), AMIS honest `"Data pending"`, and **4 tested Practice Simulators** (`Profit & Loss`, `Break-Even`, `Monthly Budget`, `Local Unit Converter`) with `"Practice tool — your numbers, not real prices"` banner.
  - **Part 5 Safety & Gates:** Extended `safetyEngine.ts` with Phase D dosage/chlorine/bleach/pesticide/diagnosis refusals in `en`/`ur`/`sd`, built live `HealthHubScreen.tsx`, added comprehensive Vitest + Playwright E2E + dead-control crawler.
- [x] **Phase E0: Voice Dialect Selector + UI Polish** *(COMPLETE)*
  - **Voice / Dialect Selector (`tts.ts`, `translit.ts`, `ListenButton.tsx`, `SettingsScreen.tsx`):** Device voice discovery (`ur-*`, `sd-*`, `hi-IN`, `en-IN`/`en-PK`/`en-GB`/`en-US`), 3 per-profile persisted reading modes (`Native`, `Hindi-accent (approximate)`, `Indian English`), speed slider (`0.6–1.2`), `"Test voice"` button, curated `ai_draft` Devanagari `speech.hi` across all 8 language-track lessons + documented `translit.ts` fallback with `"Approximate pronunciation"` badge.
  - **UI Polish & Accessibility:** Removed all raw `{{PLACEHOLDER}}` tokens from `site.json`, consolidated honesty labels into one calm status bar under `AppHeader`, added Lesson Focus Mode (`max-w-[720px]` + accessible progress bar), right-aligned District Hub numeric columns, calmed provincial fallback banner, captured 72 before/after screenshots (`reports/screenshots/ui-before/` & `ui-after/`), and passed `@axe-core/playwright` with **0 critical and 0 serious violations** across all 8 core screens.
- [x] **Trilingual Explanatory Voice Guide & Open-Source TTS Hook** *(COMPLETE)*
  - Added structured `{ what, how, when }` trilingual (`en`, `ur`, `sd`, `review_status: "ai_draft"`) guidance scripts in `web/src/data/voiceGuidance.ts` covering Auth, Onboarding Area, Lesson Explain/Worked Example, and Exercise Start/Hint/Feedback flows.
  - Upgraded `web/src/services/tts.ts` with optional open-source local TTS HTTP endpoint hook (`VITE_TTS_ENDPOINT`, e.g., Piper or Meta MMS VITS) with 3.5s timeout and error-safe fallback to browser `speechSynthesis` and text-only read-along captions (`useVoiceGuide.ts` + `VoiceGuideBar.tsx`), zero silent Arabic-as-Sindhi masquerading, and automatic speech cancellation on route/language switches.
- [ ] **Phase E: Dashboards (learner/parent/facilitator), Ustad grounded tutor** *(Deferred — not started before demo)*
- [x] **Phase F: Deploy-Ready Prototype (Vercel) + Demo Pack** *(COMPLETE)*
  - Added [web/vercel.json](web/vercel.json) SPA rewrite for deep-route reloads (`/lesson/...`, `/business`, `/district`, `/review`).
  - Added route-level `React.lazy()` + `Suspense` splitting in `App.tsx`, friendly chunk-load error retry UI in `LessonPlayerScreen.tsx`, and keyboard `:focus-visible` outlines in `index.css`.
  - Switched Playwright E2E to run against the **production build** (`npx vite preview`), verifying local bundled fonts (0 external CDN requests), phone-width (`390×844`) zero-overflow QA crawler, reload & back/forward across all routes, and 24 phone screenshots in `demo/screenshots/`.
  - Created complete Demo Pack (`demo/DEMO_SCRIPT.md`, `demo/FALLBACKS.md`, `demo/WHAT_IS_REAL.md`, `demo/QUESTIONS_AND_ANSWERS.md`), `reports/QA_REPORT.md`, and Vercel/Firebase `HUMAN_TODO.md`.
