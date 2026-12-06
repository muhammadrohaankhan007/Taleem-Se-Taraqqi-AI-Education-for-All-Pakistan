# Content & Translation Review Log

*Last Updated: 2026-12-06 (Trilingual Voice Guide)*

> **Rule:** Every AI-drafted translation file, district label, and lesson JSON is marked `review_status: "ai_draft"`. Only a qualified human reviewer may change status to `approved`.

| File | Language(s) | Status | Native / Subject Reviewer | Review Date | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `web/src/i18n/locales/en.json` | `en` | `ai_draft` | Pending | — | Phase A–E0 keys (including Phase E0 Listening/Voice selector & consolidated status bar) |
| `web/src/i18n/locales/ur.json` | `ur` | `ai_draft` | Pending | — | Phase A–E0 keys (Urdu — including Phase E0 voice/listening strings; **needs native check**) |
| `web/src/i18n/locales/sd.json` | `sd` | `ai_draft` | Pending | — | Phase A–E0 keys (Sindhi — including Phase E0 voice/listening strings; **needs native check**) |
| `web/src/i18n/glossary.json` | `en, ur, sd` | `ai_draft` | Pending | — | Shared domain glossary |
| `web/src/data/geo/districts.json` | `en, ur, sd` | `ai_draft` | Pending | — | 136 official PBS Census 2023 districts; Urdu/Sindhi transliterations need native check |
| `web/src/data/districts/*.json` (136 files) | `en, ur, sd` | `ai_draft` | Pending | — | 2,489 official PBS & MNFSR facts (40/40 independent spot-check PASS); metric labels need native check |
| `web/src/data/provinces/*.json` (7 files) | `en, ur, sd` | `ai_draft` | Pending | — | Official provincial aggregates |
| `web/src/content/site.json` | `en, ur, sd` | `ai_draft` | Pending | — | Phase E0: removed all raw `{{PLACEHOLDER}}` tokens; concise honest copy (**needs native check**) |
| `web/src/content/lessons/languages/l0/*.json` (4 files) | `en, ur, sd, hi (Devanagari)` | `ai_draft` | Pending | — | `lang.l0.urdu.01`, `lang.l0.sindhi.01`, `lang.l0.urdu.02`, `lang.l0.sindhi.02` — Phase E0 added `speech.hi` Devanagari respellings for Hindi-accent reading mode; **needs native check** |
| `web/src/content/lessons/languages/l1/*.json` (4 files) | `en, ur, sd, hi (Devanagari)` | `ai_draft` | Pending | — | `lang.l1.urdu.01`, `lang.l1.sindhi.01`, `lang.l1.urdu.02`, `lang.l1.sindhi.02` — Phase E0 added `speech.hi` Devanagari respellings for Hindi-accent reading mode; **needs native check** |
| `web/src/services/translit.ts` | `ur→hi, sd→hi` | `ai_draft` | Pending | — | Phase E0 documented Urdu→Devanagari and Sindhi→Devanagari fallback tables (including Sindhi implosives `ٻ ڄ ڳ ڃ ڏ ڱ`); approximate pronunciation only, **needs native check** |
| `web/src/data/voiceGuidance.ts` | `en, ur, sd` | `ai_draft` | Pending | — | Trilingual explanatory guidance scripts (`what` / `how` / `when`) for Auth, Onboarding Area, Lesson Explain, Exercise Start/Hint/Feedback; **needs native check** |
| `web/src/content/lessons/math/l1–l3/*.json` (24 files) | `en, ur, sd` | `ai_draft` | Pending | — | `math.l1.counting.01` & `math.l2.fractions.05` hand-written in Phase D; numeric answers programmatically verified by Vitest |
| `web/src/content/lessons/science/l1–l2/*.json` (7 files) | `en, ur, sd` | `ai_draft` | Pending | — | Phase D Science (SNC / PMD / NEPRA); **needs expert & native review** |
| `web/src/content/lessons/agriculture/l1–l2/*.json` (7 files) | `en, ur, sd` | `ai_draft` | Pending | — | Phase D Agriculture (MNFSR / PBS / PARC / FAO); zero chemical/drug dosing; **needs expert review** |
| `web/src/content/lessons/health/l1–l2/*.json` (7 files) | `en, ur, sd` | `ai_draft` | Pending | — | Phase D Health & Safety (WHO / UNICEF / NDMA / MoNHSRC / PRCS); zero dosing/chemical quantities, mandatory `helpBox`; **needs expert review** |
| `web/src/content/lessons/enterprise/l2–l3/*.json` (9 files) | `en, ur, sd` | `ai_draft` | Pending | — | Phase D Business Basics (ILO SIYB / SMEDA principles); zero invented prices; **needs native review** |
