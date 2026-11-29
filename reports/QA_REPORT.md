# Taleem Se Taraqqi — Phase F Production QA Report

*Date: 2026-11-29 · Branch: `feat/react-web-prototype` · Target: Vercel Production Build (`npx vite preview`)*

| QA Check | Method | Result | Notes |
| :--- | :--- | :--- | :--- |
| **1. Vercel SPA Routing Config** | `web/vercel.json` + reload on `/home`, `/district`, `/lessons`, `/lesson/health.l1.safewater.02`, `/business`, `/health`, `/placement`, `/review`, `/settings` | **PASS** | `{"rewrites":[{"source":"/(.*)","destination":"/index.html"}]}` present; all deep-route reloads succeeded cleanly against production `vite preview`. |
| **2. Production Bundle Size Optimization** | `npm run build` (`tsc -b && vite build`) with route-level `React.lazy()` + dynamic lesson loading | **PASS** | Main chunk reduced from `1,242.03 kB` (Phase C) → `896.71 kB` (Phase D) → **`434.45 kB` (`134.28 kB` gzip)** in Phase F; **0 chunk-size warnings**. |
| **3. Local Bundled Fonts (Zero External CDN)** | Playwright request interceptor in `phaseF.spec.ts` across `en`, `ur`, `sd` | **PASS** | `0` external HTTP/CDN requests; `@fontsource` Inter, Noto Naskh Arabic, and Noto Nastaliq Urdu load 100% from `dist/assets/*.woff2`. |
| **4. Phone-Width Layout (`390×844`) & Overflow Check** | Playwright `scrollWidth - clientWidth <= 2` across all 8 core screens (`landing`, `auth`, `onboarding`, `district`, `curriculum`, `lesson`, `business`, `health`) in `en`, `ur`, `sd` | **PASS** | `0` horizontal overflow on every route in all 3 languages. |
| **5. Dead-Control & Translation Crawler** | Playwright check across all routes (`main a[href]`, `[Not yet translated]` absence, `pageerror` listener) | **PASS** | `0` dead `#` links, `0` unexpected `[Not yet translated]` markers, `0` uncaught runtime errors. |
| **6. Browser Back & Forward Navigation** | `page.goBack()` & `page.goForward()` between `/home` and `/business` in `phaseF.spec.ts` | **PASS** | History stack transitions cleanly without losing state. |
| **7. Offline / Chunk-Load Failure Handling** | `try/catch` + `lesson-load-error` / `lesson-retry-load-btn` in `LessonPlayerScreen.tsx` (`en`/`ur`/`sd`) | **PASS** | Friendly localized retry screen + back-to-curriculum link when dynamic lesson import fails. |
| **8. Accessibility Quick Pass** | `:focus-visible` keyboard focus rings in `index.css`, labeled inputs across simulators/forms, `>= 44px` touch targets, `role="status"` / `role="alert"` | **PASS** | Visible `#0f766e` focus outlines added globally; zero missing form labels. |
| **9. Secrets & Repo Hygiene** | `git ls-files "*env*"` | **PASS** | Only `.env.example` tracked; zero Firebase keys or `.env` files in git. |
| **10. Independent Data & Pipeline Gates** | `audit_spotcheck.py` + `validate.py` | **PASS** | `40/40 PASS (0 FAIL)` spot-check; `136 districts, 2,489 facts, 0 errors`. |
| **11. Lint, Unit & E2E Gates** | `oxlint`, `vitest run`, `playwright test` (production preview) | **PASS** | `oxlint`: 0 warnings / 0 errors; `vitest`: 29/29 passed; `playwright`: 5/5 passed (desktop `1280×800` + phone `390×844`). |

## Captured Phone Screenshots (`390×844`)
Saved in `demo/screenshots/` (24 files covering `en`, `ur`, `sd`):
- `phone-landing-{en,ur,sd}.png`
- `phone-auth-{en,ur,sd}.png`
- `phone-onboarding-{en,ur,sd}.png`
- `phone-district-{en,ur,sd}.png`
- `phone-curriculum-{en,ur,sd}.png`
- `phone-lesson-{en,ur,sd}.png`
- `phone-business-{en,ur,sd}.png`
- `phone-health-{en,ur,sd}.png`
