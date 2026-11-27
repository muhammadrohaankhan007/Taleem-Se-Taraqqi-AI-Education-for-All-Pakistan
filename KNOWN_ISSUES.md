# Known Issues Log

*Last Updated: 2026-11-27*

| ID | Phase | Description | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| KI-001 | Pre-Phase A | `web/src/components/tools/WaterPurifierTool.tsx` (from earlier prototype) contains unverified chlorine drop counts (`2 to 3 drops`). | Open (scheduled for Phase D removal/replacement) | Violates Phase 2 Section 10/15 rule against unverified chemical dosing; will be replaced with cited boiling/filtration concepts only in Phase D. |
| KI-002 | Phase A | Legacy screens (`LearnerHomeScreen`, `SubjectCurriculumScreen`, `LessonPlayerScreen`, `PlacementQuizScreen`, `FacilitatorDashboardScreen`) still hold hard-coded strings until rebuilt in Phases C–E. | Tracked | Phase A enforces zero hard-coded JSX strings on all new Phase A screens (`Landing`, `Auth`, `Onboarding`, `Settings`, `Navbar`, `LimitsModal`) and tracks legacy files separately until replaced. |
| KI-003 | Phase A | Browser `window.speechSynthesis` rarely ships native Sindhi (`sd-PK`) or Urdu (`ur-PK`) voices on desktop Windows/Linux. | Known platform limit | Handled via `SpeechNoticeBadge` (text-mode fallback notice) without blocking interaction. |
