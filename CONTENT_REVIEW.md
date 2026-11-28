# Content & Translation Review Log

*Last Updated: 2026-11-28 (Phase D)*

> **Rule:** Every AI-drafted translation file, district label, and lesson JSON is marked `review_status: "ai_draft"`. Only a qualified human reviewer may change status to `approved`.

| File | Language(s) | Status | Native / Subject Reviewer | Review Date | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `web/src/i18n/locales/en.json` | `en` | `ai_draft` | Pending | — | Phase A–D keys (District Hub, Learning Engine, Business Hub, Health Hub) |
| `web/src/i18n/locales/ur.json` | `ur` | `ai_draft` | Pending | — | Phase A–D keys (Urdu — needs native check) |
| `web/src/i18n/locales/sd.json` | `sd` | `ai_draft` | Pending | — | Phase A–D keys (Sindhi — needs native check) |
| `web/src/i18n/glossary.json` | `en, ur, sd` | `ai_draft` | Pending | — | Shared domain glossary |
| `web/src/data/geo/districts.json` | `en, ur, sd` | `ai_draft` | Pending | — | 136 official PBS Census 2023 districts; Urdu/Sindhi transliterations need native check |
| `web/src/data/districts/*.json` (136 files) | `en, ur, sd` | `ai_draft` | Pending | — | 2,489 official PBS & MNFSR facts (40/40 independent spot-check PASS); metric labels need native check |
| `web/src/data/provinces/*.json` (7 files) | `en, ur, sd` | `ai_draft` | Pending | — | Official provincial aggregates |
| `web/src/content/site.json` | `en, ur, sd` | `ai_draft` | Pending | — | Contains `{{PLACEHOLDER}}` markers for human-supplied team/institution facts |
| `web/src/content/lessons/languages/l0/*.json` (4 files) | `en, ur, sd` | `ai_draft` | Pending | — | `lang.l0.urdu.01` & `lang.l0.sindhi.01` hand-written in Phase D; phonetic/Sindhi dot-count examples verified against Unicode, still **needs native check** |
| `web/src/content/lessons/languages/l1/*.json` (4 files) | `en, ur, sd` | `ai_draft` | Pending | — | `lang.l1.urdu.01` & `lang.l1.sindhi.01` hand-written in Phase D; **needs native check** |
| `web/src/content/lessons/math/l1–l3/*.json` (24 files) | `en, ur, sd` | `ai_draft` | Pending | — | `math.l1.counting.01` & `math.l2.fractions.05` hand-written in Phase D; numeric answers programmatically verified by Vitest |
| `web/src/content/lessons/science/l1–l2/*.json` (7 files) | `en, ur, sd` | `ai_draft` | Pending | — | Phase D Science (SNC / PMD / NEPRA); **needs expert & native review** |
| `web/src/content/lessons/agriculture/l1–l2/*.json` (7 files) | `en, ur, sd` | `ai_draft` | Pending | — | Phase D Agriculture (MNFSR / PBS / PARC / FAO); zero chemical/drug dosing; **needs expert review** |
| `web/src/content/lessons/health/l1–l2/*.json` (7 files) | `en, ur, sd` | `ai_draft` | Pending | — | Phase D Health & Safety (WHO / UNICEF / NDMA / MoNHSRC / PRCS); zero dosing/chemical quantities, mandatory `helpBox`; **needs expert review** |
| `web/src/content/lessons/enterprise/l2–l3/*.json` (9 files) | `en, ur, sd` | `ai_draft` | Pending | — | Phase D Business Basics (ILO SIYB / SMEDA principles); zero invented prices; **needs native review** |
