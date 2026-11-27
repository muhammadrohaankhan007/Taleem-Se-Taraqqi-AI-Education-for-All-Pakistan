# Taleem Se Taraqqi — Status Tracker (Phase 2)

*Last Updated: 2026-11-27 · Branch: `feat/react-web-prototype` · Workspace: `D:\dev\taleem-se-taraqqi`*

> **Note:** Parked folders (`mobile/`, `backend/`, `admin-web/`, `docker-compose.yml`) are untouched per ADR-011 and Phase 2 Rule 8.

## Phase Progress

- [x] **Phase A: Foundation** *(COMPLETE — verified with oxlint, build, Vitest 6/6, Playwright 3-language E2E & 12 screenshots)*
  - [x] Routing (`react-router-dom`) with public landing + auth-guarded onboarding/app routes
  - [x] Typed `i18next` + `react-i18next` across 11 namespaces (`en`, `ur`, `sd`), bundled `@fontsource` fonts (Noto Naskh Arabic default + optional Nastaliq toggle + Inter), RTL/LTR switching, zero-hardcoded-strings test
  - [x] Editorial journal-style Landing page (`/`) driven by `web/src/content/site.json`
  - [x] Firebase Google Auth (`Continue with Google`) + honest `DEMO` local fallback + Family Learning Account (up to 6 profiles) + child consent screen + Settings (sign out, export JSON, delete data)
  - [x] Area selection (Province -> District -> Local Livelihoods) backed by official PBS Census 2023 Punjab (36) & Sindh (30) district list
  - [x] Vitest unit tests (6/6) + Playwright E2E in `en`, `ur`, `sd` + 12 screenshots in `reports/screenshots/`
- [ ] **Phase B: District data (Tier A: Multan, Rahim Yar Khan, Larkana, Thatta, Karachi)**
- [ ] **Phase C: Learning engine + core subjects (Languages L0-L1, Math L1-L3)**
- [ ] **Phase D: Science, agriculture, health, enterprise + tested simulators**
- [ ] **Phase E: Dashboards (learner/parent/facilitator), Ustad grounded tutor, dead-control crawler**
- [ ] **Phase F: Release build, Netlify deploy notes, demo script**

## Data Quality Report
- Pending Phase B: `data-pipeline/reports/data_quality.md` (not yet generated).
