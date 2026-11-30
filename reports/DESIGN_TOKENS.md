# Taleem Se Taraqqi — Design Tokens & Component Library Specification

*Single Source of Truth: [`web/src/styles/tokens.css`](../web/src/styles/tokens.css) + [`web/src/index.css`](../web/src/index.css)*
*Dev Preview Route: `/design` (available in `vite dev` only; excluded from production navigation and routes)*

---

## 1. Color Tokens & Computed WCAG Contrast Ratios

Every text/background pair meets or exceeds WCAG 2.1 AA (`>= 4.5:1` for body text, `>= 3:1` for large text and UI borders).

| Token | Hex | Paired Background | Computed Ratio | WCAG Status | Usage |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `--color-ink` | `#1c1917` | `--color-surface` (`#faf8f4`) | **16.7:1** | AAA | Primary body & headings on page canvas |
| `--color-ink` | `#1c1917` | `--color-surface-raised` (`#ffffff`) | **17.7:1** | AAA | Primary text on cards & inputs |
| `--color-ink-muted` | `#57534e` | `--color-surface` (`#faf8f4`) | **7.3:1** | AAA | Secondary copy, metadata, captions |
| `--color-ink-muted` | `#57534e` | `--color-surface-raised` (`#ffffff`) | **7.7:1** | AAA | Secondary text on cards |
| `--color-ink-inverse` | `#ffffff` | `--color-brand-700` (`#115e59`) | **7.7:1** | AAA | Primary button label |
| `--color-ink-inverse` | `#ffffff` | `--color-brand-800` (`#134e4a`) | **9.4:1** | AAA | Primary button hover |
| `--color-brand-600` | `#0f766e` | `--color-surface-raised` (`#ffffff`) | **5.5:1** | AA | Links, active text accents, focus rings |
| `--color-brand-600` | `#0f766e` | `--color-surface` (`#faf8f4`) | **5.2:1** | AA | Links on warm cream canvas |
| `--color-accent` | `#9a3412` | `--color-surface-raised` (`#ffffff`) | **7.5:1** | AAA | Rare warm terracotta highlight |
| `--color-success-ink` | `#14532d` | `--color-success-bg` (`#eefaf1`) | **9.2:1** | AAA | Mastered / correct feedback |
| `--color-warning-ink` | `#78350f` | `--color-warning-bg` (`#fef9ec`) | **8.6:1** | AAA | Draft / approximate / pending notice |
| `--color-danger-ink` | `#881337` | `--color-danger-bg` (`#fff1f2`) | **9.5:1** | AAA | Safety warning / error feedback |
| `--color-danger-solid` | `#9f1239` | `--color-ink-inverse` (`#ffffff`) | **8.1:1** | AAA | Destructive action button |
| `--color-info-ink` | `#134e4a` | `--color-info-bg` (`#edf7f5`) | **8.4:1** | AAA | Neutral informational notice |
| `--color-border-strong` | `#8c857b` | `--color-surface-raised` (`#ffffff`) | **3.7:1** (`3.5:1` on cream) | AA UI (`>= 3:1`) | Interactive input & button borders |

---

## 2. Typography System

- **Latin Headings:** `Source Serif 4` (`600`), self-hosted via `@fontsource/source-serif-4`. Gives an authoritative editorial public-service tone distinct from generic SaaS sans-only templates.
- **Latin Body & UI:** `Inter` (`400`, `500`, `600`), self-hosted via `@fontsource/inter`.
- **Urdu & Sindhi UI + Body:** `Noto Naskh Arabic` (`400`, `500`, `600`, `700`), self-hosted via `@fontsource/noto-naskh-arabic`. Receives `+2px` body size and `2.0` line-height so dots and diacritics never clip.
- **Optional Nastaliq (Urdu only):** `Noto Nastaliq Urdu` (`400`) used strictly on display/H1 headings when toggled in Settings — never for body text or buttons.

| Token / Class | Mobile | Desktop (`>= 768px`) | Line Height | Usage |
| :--- | :--- | :--- | :--- | :--- |
| `--text-caption` / `.type-caption` | `13px` | `13px` | `1.45` | Table source lines, timestamps |
| `--text-small` / `.type-small` | `14px` | `14px` | `1.5` | Secondary labels, form helpers |
| `--text-body` / `.type-body` | `17px` (`19px` ur/sd) | `18px` (`20px` ur/sd) | `1.65` (`2.0` ur/sd) | Default reading text |
| `--text-lead` / `.type-lead` | `20px` | `22px` | `1.55` | Hero subhead, section intros |
| `--text-h3` / `.type-h3` | `22px` | `24px` | `1.35` | Subsection titles |
| `--text-h2` / `.type-h2` | `28px` | `34px` | `1.35` | Major section headings |
| `--text-h1` / `.type-h1` | `34px` | `46px` | `1.2` | Page title |
| `--text-display` / `.type-display` | `40px` | `56px` | `1.2` | Landing hero headline |

---

## 3. Spacing, Layout, Shape & Motion

- **Spacing (4-pt scale):** `4, 8, 12, 16, 24, 32, 48, 64, 96` (`--space-1` through `--space-24`). Section rhythm: `48px`–`64px` mobile, `80px`–`96px` desktop. Card padding: `20px` mobile / `24px` desktop.
- **Layout:** `--container-max: 1120px`, `--reading-max: 680px`, `--gutter-mobile: 16px`. CSS logical properties (`ms/me`, `ps/pe`, `text-start/end`) used everywhere for automatic RTL mirroring.
- **Shape & Depth:** `--radius-control: 8px` (buttons, inputs, selects, chips), `--radius-card: 12px` (cards, tables, modals), `1px` borders, at most one shadow token (`--shadow-overlay`) for raised modals/menus. Zero nested cards.
- **Icons:** `lucide-react` only, stroke `1.75`, sizes `16 / 20 / 24px`, directional icons flip via `rtl:rotate-180` / `rtl:-scale-x-100`.
- **Motion:** `150ms–200ms cubic-bezier(0.16, 1, 0.3, 1)` for interactive hover/focus/open only; zero load animations; full `prefers-reduced-motion: reduce` support.

---

## 4. Component Library (`web/src/components/ui/`)

| Component | File | Key Props | Accessibility & Token Notes |
| :--- | :--- | :--- | :--- |
| `Button` | `ui/Button.tsx` | `variant?: 'primary' \| 'secondary' \| 'ghost' \| 'danger'`, `size?: 'md' \| 'sm'`, `fullWidth?: boolean`, `...ButtonHTMLAttributes` | `min-h-[48px]` (`md`) / `min-h-[44px]` (`sm`), `rounded-control`, `150ms` transitions |
| `IconButton` | `ui/Button.tsx` | `label: string` (required), `variant?: 'secondary' \| 'ghost'`, `...ButtonHTMLAttributes` | Enforces `aria-label` + `title`, `min-h-[44px] min-w-[44px]` |
| `Input` | `ui/FormControls.tsx` | `label: string`, `helperText?: string`, `errorText?: string`, `...InputHTMLAttributes` | Visible `<label htmlFor>` above input, `min-h-[48px]`, `border-border-strong` |
| `Select` | `ui/FormControls.tsx` | `label: string`, `helperText?: string`, `...SelectHTMLAttributes` | Visible `<label htmlFor>` above select, `min-h-[48px]` |
| `SearchField` | `ui/FormControls.tsx` | `label: string`, `hideLabel?: boolean`, `...InputHTMLAttributes` | Logical `ps-11` icon spacing for RTL, `type="search"`, `min-h-[48px]` |
| `ChoiceRow` | `ui/FormControls.tsx` | `label: string`, `description?: string`, `selected: boolean`, `mode?: 'checkbox' \| 'radio'`, `onToggle: () => void`, `testId?: string` | Full-row button with `role="checkbox"\|"radio"`, `aria-checked`, checkmark indicator |
| `Card` | `ui/Display.tsx` | `padding?: 'default' \| 'compact' \| 'none'`, `...HTMLAttributes` | Flat `bg-surface-raised`, `1px` `border-border`, `rounded-card`; never nested |
| `Notice` | `ui/Display.tsx` | `tone?: 'info' \| 'warning' \| 'draft' \| 'danger' \| 'success'`, `title?: string`, `testId?: string` | Icon + text (never color alone), replaces all ad-hoc banners |
| `Chip` | `ui/Display.tsx` | `tone?: 'neutral' \| 'brand' \| 'success' \| 'warning'` | Compact `rounded-control` pill with `1px` border |
| `Stat` | `ui/Display.tsx` | `label: string`, `value: string \| number`, `unit?: string`, `source?: string`, `testId?: string` | `tabular-nums`, optional unit and source line |
| `ProgressBar` | `ui/Display.tsx` | `value: number`, `max?: number`, `label: string` | `role="progressbar"` with mandatory `aria-label` |
| `Tabs` | `ui/Navigation.tsx` | `items: TabItem[]`, `activeId: string`, `onChange: (id: string) => void`, `ariaLabel: string` | `role="tablist"` / `role="tab"`, `aria-selected`, `min-h-[44px]` |
| `Stepper` | `ui/Navigation.tsx` | `steps: StepItem[]`, `currentIndex: number` | Ordered `<ol>`, `aria-current="step"`, checkmark for completed steps |
| `ListRow` | `ui/Navigation.tsx` | `title: string`, `subtitle?: string`, `meta?: ReactNode`, `selected?: boolean`, `leadingIcon?: ReactNode`, `testId?: string` | Whole row is a single `<button>`, `min-h-[48px]`, selected checkmark |
| `Modal` | `ui/Navigation.tsx` | `open: boolean`, `title: string`, `closeLabel: string`, `onClose: () => void` | `role="dialog"`, `aria-modal="true"`, single `--shadow-overlay` token |
| `Table` | `ui/Table.tsx` | `columns: TableColumn<T>[]`, `rows: T[]`, `rowKey: (row: T) => string`, `sourceCaption?: ReactNode`, `emptyText?: string` | Numeric columns use `text-end tabular-nums`; source caption slot sits directly underneath |
| `ListenButton` | `ListenButton.tsx` (re-exported from `ui/index.ts`) | `text: string`, `speechHint?: SpeechHint`, `testId?: string`, `compact?: boolean` | Active voice-mode pill + inline mode switcher + approximate pronunciation badge |
