# UI Changes Log — Phase E0 (Voice Dialect Selector + UI Polish)

*Date: 2026-11-30 · Branch: `feat/react-web-prototype`*
*Before screenshots: `reports/screenshots/ui-before/` (72 files)*
*After screenshots: `reports/screenshots/ui-after/` (72 files) + `demo/screenshots/` (refreshed phone shots)*

---

## 1. Global Typography, Spacing & Accessibility (`web/src/index.css`)
- **Typography floor:** Set body font-size floor to `16px` (`1rem`), with Urdu (`html[lang="ur"]`) and Sindhi (`html[lang="sd"]`) body text set to `20px` (`1.25rem`) with generous line-height (`2.1` for Nastaliq, `1.9` for Naskh) so diacritics and ligatures never clip.
- **Reduced motion:** Added `@media (prefers-reduced-motion: reduce)` rule disabling non-essential transitions and animations.
- **Focus rings:** Preserved high-contrast `:focus-visible` outlines (`2px solid #0f766e`, `2px` offset) across all interactive controls.

## 2. Header & Consolidated Honesty Status Bar (`web/src/components/AppHeader.tsx`)
- **Removed repeated per-card "AI draft" badges** across `LessonPlayerScreen`, `SubjectCurriculumScreen`, `BusinessHubScreen`, and `HealthHubScreen`, replacing them with ONE calm persistent status bar (`data-testid="ai-draft-banner"`) directly under the header with a direct link to the transparency/limits detail modal.
- **Lesson Focus Mode:** Global top navigation links (`Home`, `My District`, `Subjects`, `Business`, `Health`) are hidden while inside `/lesson/*` so learners stay focused on the lesson.
- **Accessibility fix (axe-core):** Replaced `aria-label` on `nav-settings-link` with `title` + `<span className="sr-only">` so the accessible name always contains the visible profile name (resolved `label-content-name-mismatch` across 6 screens).

## 3. Voice / Dialect Selector (`tts.ts`, `translit.ts`, `ListenButton.tsx`, `SettingsScreen.tsx`)
- **Voice discovery & grouping:** Discovers device voices via `speechSynthesis.getVoices()` + `voiceschanged`, grouping only `ur-*`, `sd-*`, `hi-IN`, and `en-IN`/`en-PK`/`en-GB`/`en-US` (hiding unrelated locales).
- **3 reading modes persisted per profile in `localStorage`:** `Native voice`, `Hindi-accent voice (approximate)` (uses curated `speech.hi` Devanagari respellings on all 8 language lessons or `translit.ts` fallback with `"Approximate pronunciation"` badge), and `Indian English voice`.
- **Settings > Listening section:** Added reading mode selector, device voice dropdown (only voices available on the current device), speed slider (`0.6–1.2`), and `"Test voice"` button.
- **`ListenButton` component:** Reusable Listen button showing active mode pill (`Native` / `Hindi-accent` / `Indian English`), inline speaker-menu mode switcher, and `"Approximate pronunciation"` badge when Hindi fallback is used.
- **`SpeechNoticeBadge`:** Shown only when `tts.getVoiceStatus(lang) === 'none'` (no usable voice at all).

## 4. Screen-by-Screen Polish
- **Landing (`LandingScreen.tsx` & `site.json`):** Removed all raw `{{PLACEHOLDER}}` tokens from `site.json`; tightened hero to one clear concrete headline, one primary CTA (`Start your education journey`), compact cited District Preview, and concise official sources & privacy commitments.
- **Home Hub (`HomeHubScreen.tsx`):** Reordered to **Continue learning** first, then **Due reviews & progress**, then clean **Subjects list**; removed duplicate tile grids.
- **District Hub (`DistrictHubScreen.tsx`):** Right-aligned numeric columns (`text-end tabular-nums`) in Crops table and stat cards; softened Provincial Context Fallback banner from loud amber to calm neutral stone (`bg-stone-50/70 border-stone-300`); added explicit `htmlFor`/`id` to Report Wrong Data textarea; preserved all official source lines under every table.
- **Lesson Player (`LessonPlayerScreen.tsx`):** Focus-mode `max-w-[720px]` reading column, accessible progress bar (`role="progressbar"` with `aria-label`) across the 6 steps, `ListenButton` wired to `lesson.speech`, removed duplicate `"AI draft"` pill.
- **Subject Curriculum (`SubjectCurriculumScreen.tsx`):** Removed duplicate `"AI draft"` pill, replaced bare TTS button on Recommended card with `<ListenButton compact />`, ensured `>= 44px` tap targets, and removed `opacity-75` / light gray text on locked lesson cards to pass WCAG AA 4.5:1 contrast (`axe-core` `color-contrast` 0 violations).
- **Business Hub (`BusinessHubScreen.tsx`) & Health Hub (`HealthHubScreen.tsx`):** Removed duplicate `"AI draft"` header pills, ensured `>= 44px` action links, and added `aria-label` on the Health Safety Checker input.
