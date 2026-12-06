# UI Audit — Before Polish (Phase E0, Part 2)

*Baseline screenshots captured in `reports/screenshots/ui-before/` at `390×844` (phone) and `1280×800` (desktop) across `en`, `ur`, and `sd` (72 screenshots).*

## Elements Identified for Removal or Simplification

| Screen | Fluff / Problem Found in `ui-before` | Action Taken |
| :--- | :--- | :--- |
| **Global Header & All Screens** | Repeated `"AI draft – pending native review"` pills stamped inside individual screen headers (`Curriculum`, `Lesson`, `Business`, `Health`) in addition to the top header banner. | Consolidate into **ONE** calm persistent status line under `AppHeader` (`data-testid="ai-draft-banner"`) with a single `"What's real / pending"` detail button. Keep all **Source** lines directly under statistics. |
| **Global Typography & Motion** | Body text used small `text-xs` / `14px` in many places; Urdu/Sindhi body text lacked a `>= 20px` floor; no `prefers-reduced-motion` rule. | Enforce readable body `>= 16px`, Urdu/Sindhi `>= 20px` with generous line height, `max-w-[720px]` reading width on Lesson Player, and `@media (prefers-reduced-motion: reduce)`. |
| **Landing (`/`)** | Long page with raw `{{PLACEHOLDER: ...}}` strings visible on screen, 5-card SDG marketing grid, redundant 4-card "How it works" section, and two competing hero buttons. | Remove all raw `{{PLACEHOLDER}}` strings from `site.json`; tighten Landing to concrete essentials: what it is, who it is for, 3 languages, **one primary CTA**, compact cited District Preview, and one concise official sources strip. |
| **Home (`/home`)** | Large decorative avatar header + 4-tile grid duplicating the top navigation (`My District`, `Start a Business`, `Health & Safety`). | Put **"Continue learning"** (recommended next lesson) first as the single primary action, followed by due spaced-review count and a clean list of subjects/hubs. |
| **District Hub (`/district`)** | Numbers in crop tables were left-aligned without `tabular-nums`; provincial fallback banner used loud amber styling. | Right-align numeric columns with `tabular-nums` and units; keep source line directly under every table; style provincial fallback calmly in neutral stone/teal. |
| **Lesson Player (`/lesson/:id`)** | Global navigation bar stayed visible during lessons; no visual progress bar across steps; bare Listen button lacked mode indicator/switcher; max width was wide (`max-w-4xl`). | Enable **focus mode** (hide global nav links on `/lesson/*`), add a clean progress bar across the lesson steps, set `max-w-[720px]` reading width, and replace bare Listen button with `ListenButton` (showing Native / Hindi-accent / Indian English mode + quick switcher). |
| **Business & Health Hubs (`/business`, `/health`)** | Duplicate `"AI draft"` pills and busy icon-for-everything headers. | Remove duplicate badges, simplify headings, keep calculators as plain forms with clear outputs, and keep the Health `"When to Get Professional Help"` box calm, high-contrast, and clear. |

## Deferred to Next Polish Pass
- Onboarding Step 1–5 stepper consolidation into a 3-step stepper (Language → Area → Goals) is logged as **next** because existing Phase A/B/C/D/F E2E tests explicitly test the 5-step onboarding URLs (`/onboarding/language`, `/profile`, `/area`, `/livelihoods`, `/placement`). The Area step already received full touch/keyboard/checkmark polish in `029923f`.

