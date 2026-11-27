# Taleem Se Taraqqi — Status Tracker (Phase 2)

*Last Updated: 2026-11-27 · Branch: `feat/react-web-prototype` · Workspace: `D:\dev\taleem-se-taraqqi`*

> **Boundary Guarantee:** Parked folders (`mobile/`, `backend/`, `admin-web/`, `docker-compose.yml`) are 100% untouched.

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
- [x] **Phase C: Learning Engine + Core Subjects (Languages L0–L1, Math L1–L3)** *(COMPLETE)*
  - Strict Zod lesson schema (`web/src/schemas/lessonSchema.ts`) with explicit `[Not yet translated]` fallback protection (`resolveLocalized`) and runtime-validated lesson loader (`web/src/services/lessonLoader.ts`).
  - **32 schema-valid trilingual lessons** (`review_status: "ai_draft"`): **8 Languages** (L0–L1: Urdu, Sindhi, English) + **24 Mathematics** (8 in L1, 8 in L2, 8 in L3), each with 2+ explain blocks (including live Phase B `district_fact` cards), step-by-step worked example, 4–6 mixed practice items, 5-item mastery quiz, and targeted remediation.
  - Full 8-part teacher-style lesson engine (`LessonPlayerScreen.tsx` + `ExerciseRenderer.tsx`) supporting `multiple_choice`, `numeric`, `ordering`, `matching`, and `drag_to_sort`, progressive stepped hints, per-answer right/wrong explanations, `>= 80%` mastery gate with targeted remediation on `< 80%`, and deterministic Leitner spaced review (`spacedReview.ts` + `SpacedReviewScreen.tsx`).
  - Adaptive Skill Map (`SubjectCurriculumScreen.tsx` at `/lessons` & `/curriculum/:subject`), per-subject Placement Check (`PlacementQuizScreen.tsx` at `/placement`), and Home Hub progress/recommendation integration persisted per-account in `accountStorage.ts`.
- [ ] **Phase D: Science, agriculture, health, enterprise + tested simulators**
- [ ] **Phase E: Dashboards (learner/parent/facilitator), Ustad grounded tutor, dead-control crawler**
- [ ] **Phase F: Release build, Netlify deploy notes, demo script**
