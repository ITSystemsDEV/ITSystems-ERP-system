# 03 — Design system

| | |
| --- | --- |
| **Identity** | The ITSystems website identity (logo, Manrope/Cairo, navy + teal), tuned for a daily work tool: light by default, denser, calmer. ADR-008 |
| **Rules** | Token architecture, spacing, radius, states and motion follow the `ai-design-skills` rules (MIT). Exceptions are listed in §11 |
| **Screens** | Claude Design canvas https://claude.ai/artifact/WtqbAVqE2rGKja7UD2vTNU: Home (EN light), Home (AR dark, RTL), website ticket, token sheet |
| **Layouts** | Screen layouts and flows stay as in `design/prototype/*.dc.html` and `04-screens.md`; only the visual layer changes |
| **Supersedes** | The handoff's Inter / `#002850` palette. Status colours are kept unchanged |

Implement once as CSS variables + a Tailwind theme + a small component library in `frontend/src/components/`; screens use tokens only, never raw hex.

## 1. Brand

- Logo: `design/assets/itsystems-logo.png` (mountains + wordmark), the same file as the website. Header height 32 px; site map 56 px. The logo always links to Home.
- Brand colours: **navy `#0B2447`** (structure, titles, active navigation) and **teal `#0E7C8A`** (the one action colour). Dark mode uses the website's dark navy `#050C15` and cyan `#3FCBD8`.
- Tone: calm, corporate, flat. One accent. No gradients, no decorative glows, no emoji.
- What differs from the website: the website is dark-first and expressive (hero gradients, glow); the ERP is light-first and quiet, so data reads first.

### 1.1 In the Frappe desk (built 2026-12-01)

The desk keeps Frappe's layouts (ADR-002) and takes the identity through a small layer in `its_erp`:

| What | Where |
| --- | --- |
| Apps-screen tile "IT Systems" → `/desk/it-systems` (ITS roles and System Manager) | `hooks.py` `add_to_apps_screen`, `its_core/branding.py` |
| Home page: ticket counts, quick access, website intake | `its_core/workspace/it_systems/`, sidebar in `its_core/sidebar/it_systems/` |
| Manrope / Cairo / IBM Plex Mono, teal primary buttons, focus ring, Cairo first in Arabic | `public/css/its_brand.css` (desk and login) |
| Name "IT Systems ERP", wordmark on login, square mark on the apps screen, favicon, default app | `setup/branding.py`, applied on every migrate only while a setting is still at a Frappe default |

Not yet: dark-mode surfaces in the website's navy (dark mode uses Frappe's greys with the cyan accent) and Arabic translations of the new labels.

## 2. Token architecture (two layers)

1. **Core palette** — raw ramps, never used directly in components.
2. **Semantic tokens** — named by role, with a Light and a Dark value. Components use only these.

### 2.1 Core palette

| Ramp | 50 | 100 | 200 | 300 | 500 | 600 | 700 | 900 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `navy` | `#F2F5FA` | `#E3EAF3` | `#C9D4E2` | `#9FB1C8` | `#3D5A80` | `#1E3A5F` | `#0B2447` | `#050C15` |
| `teal` | `#ECF7F8` | `#D3EEF1` | `#A6DDE3` | `#7FE3EC` | `#3FCBD8` | `#0E7C8A` | `#0B6A76` | `#04212A` |
| `slate` | `#F7F9FB` | `#F4F7FA` | `#E2E8EE` | `#C9D4DE` | `#627281` | `#41566B` | `#2A3A4A` | `#0B1A2A` |

### 2.2 Semantic tokens

| Token | Light | Dark | Use |
| --- | --- | --- | --- |
| `bg-canvas` | `#F4F7FA` | `#050C15` | Page background |
| `bg-surface` | `#FFFFFF` | `#0A1622` | Cards, panels, header, side nav |
| `bg-subtle` | `#F7F9FB` | `#0D1A28` | Inputs, table header, record cards |
| `bg-hover` | `#ECF1F6` | `#122234` | Row and item hover |
| `bg-selected` | `#ECF7F8` | `#0F2B36` | Selected row / list item |
| `bg-nav-active` | `#E3EAF3` | `#122234` | Active side-nav item |
| `text-primary` | `#0B1A2A` | `#E6EDF3` | Body text |
| `text-secondary` | `#2A3A4A` | `#C8D6E2` | Secondary text |
| `text-muted` | `#5A6B7C` | `#93A6B8` | Labels, captions, meta (≥ 4.5:1 on surface) |
| `text-title` | `#0B2447` | `#FFFFFF` | Page and panel titles, active nav text |
| `text-link` | `#0E7C8A` | `#3FCBD8` | Links; hover → `action-hover` |
| `border-default` | `#E2E8EE` | `#1D3245` | Card and panel borders |
| `border-strong` | `#C9D4DE` | `#2B4A63` | Inputs, chips |
| `border-divider` | `#EEF2F6` | `#16293A` | Row separators |
| `action-primary` | `#0E7C8A` | `#3FCBD8` | Primary buttons, selected chips, switches |
| `action-hover` | `#0B6A76` | `#7FE3EC` | Hover on primary |
| `action-pressed` | `#095A64` | `#A6EEF3` | Pressed |
| `on-action` | `#FFFFFF` | `#04212A` | Text on primary (white on `#0E7C8A` = 5.2:1) |
| `focus-ring` | `#0E7C8A` | `#7FE3EC` | 2 px ring, 2 px offset |
| `chip-type-bg` / `chip-type-fg` | `#E3EAF3` / `#0B2447` | `#122234` / `#C8D6E2` | Type chips, avatars |

### 2.3 Status colours (fixed meaning, never decoration)

| Meaning | Text (light) | Background (light) | Text (dark) | Background (dark) |
| --- | --- | --- | --- | --- |
| Success / covered / approved / verified | `#1F6B3D` | `#E3F2E8` | `#7FD8A0` | `#10301E` |
| Warning / pending / expiring / billable / not verified | `#8A5300` | `#FFF3DC` | `#F5C76B` | `#33240A` |
| Danger / breached / rejected | `#B42318` | `#FDECEA` | `#F08A8A` | `#3A1414` |
| Info / website source | `#0B5C67` | `#D3EEF1` | `#7FE3EC` | `#0F2B36` |
| People / workload | `#B4480F` | `#FDEBDD` | `#F5A878` | `#3A1E0C` |

Pills always carry a word ("Covered", "Not verified"); colour is never the only signal.

## 3. Typography

- Latin: **Manrope** 400/500/600/700/800. Arabic: **Cairo** 400/600/700. Codes and IDs: **IBM Plex Mono** 500. Self-hosted WOFF2 inside the app (no font CDN), the same faces as the website.
- Stack: `Manrope, Cairo, system-ui, sans-serif`; Arabic pages put Cairo first.
- Scale (px / weight / line-height): page title 24/800/1.2 · section 18/700/1.3 · panel title 15/700/1.35 · body 14/400/1.5 · table 13/500/1.4 · meta 12/500/1.4 · caption & chip 12/600 · nav group label 11/700 uppercase, letter-spacing 0.06em (Latin only) · KPI value 30/800/1, tabular numbers.
- Sentence case for every label and button. Numbers in tables use `font-variant-numeric: tabular-nums`.

## 4. Space, size, shape

- **Spacing scale (px): 0, 2, 4, 8, 12, 16, 24, 32, 40, 48, 64, 80, 96.** No values outside it. Page padding 24 (16 on phones); panel padding 16–24; table cell 12 × 16; gap between cards 16.
- Content max width: 1440 (app shell).
- **Radius:** panel 12 · card inside a panel 8 (12 − 4 gap, nested rule: inner = outer − gap) · button and input 8 · chip and pill 999 · avatar 999.
- Control heights: compact 32 (dense tables, desktop only) · default 40 · touch 44 (all mobile layouts and primary actions).
- Elevation: none for surfaces; borders separate them. Popovers and menus only: `0 8px 24px rgb(5 12 21 / 0.12)`.
- Borders: full borders only (no single-side accent borders on cards). Selected state = `bg-selected` + 1 px `action-primary` border.

## 5. Layout

- **App shell:** top bar (logo, global search, environment badge, language toggle, theme toggle, chat, notifications, user menu) over side nav (240 px; collapses to icons at 1024 px, to a drawer under 840 px) + main (`flex: 999 1 560px; min-width: 0`).
- Grids: KPI cards `repeat(auto-fill, minmax(200px, 1fr))`, gap 16; panels `repeat(auto-fit, minmax(320px, 1fr))`, gap 16.
- List + detail: list `flex: 999 1 520px`, detail `flex: 1 1 360px`; stacks under 840 px.
- Chat: channel list 240–280 · conversation (flex) · info panel 260–300.

## 6. Components (build once)

| Component | Anatomy | Required states |
| --- | --- | --- |
| `AppHeader` | logo, search, env badge, language, theme, chat, bell, user | focus on every control |
| `SideNav` | grouped links, group captions, active item `bg-nav-active` + `text-title` 700 | default, hover, active, focus, collapsed |
| `Button` | primary (teal solid), secondary (border-strong outline), quiet (text), danger (outline red), success (solid green for Approve) | default, hover, pressed, focus, disabled, loading (spinner + label kept) |
| `KpiCard` | label, value, delta or status pill | loading skeleton, empty ("—" + reason) |
| `Panel` | title, rows with divider, footer link | loading skeleton, empty state with next action, error with retry |
| `DataTable` | sticky header `bg-subtle`, 13 px rows, row hover, selectable rows | loading skeleton rows, empty, error, no-permission |
| `StatusPill` | 12/600 word on status bg | success · warning · danger · info · people · neutral |
| `TypeChip` | 12/600 `chip-type` colours | — |
| `FilterChips` | 36 px chips; selected = `action-primary` fill, `on-action` text | default, hover, selected, focus |
| `TicketHeader` | ID (mono), subject, source chip ("Website"), verified pill, priority, SLA timer | — |
| `CoverageBanner` | full-width 40 px, dot + one line | covered, billable, expired, unknown |
| `DetailPanel` | chips, title, `<dl>` facts, comment, actions, result + Undo | pending, decided |
| `ChannelList`, `MessageItem`, `RecordCard`, `Composer` | as in the prototype | as in the prototype, plus read-only and no-permission |
| `Field` | label above, input, help text, inline error below (icon + text, `aria-describedby`) | default, hover, focus, error, disabled, read-only |
| `Toast` | bottom-end, auto-dismiss 5 s, Undo where possible | info, success, error |

## 7. Motion

Only `transform` and `opacity`. Easing `cubic-bezier(0.22, 1, 0.36, 1)`. Durations: hover 120 ms, panels and menus 180 ms, page transitions none. Everything is disabled under `prefers-reduced-motion: reduce`.

## 8. Iconography

Inline stroke SVG (Lucide set, bundled), 1.75 px stroke, `currentColor`, 16/20 px. No emoji. Icon-only buttons have `aria-label` and a tooltip.

## 9. Arabic and RTL

- Language toggle shows the other language's name ("عربي" / "English").
- `dir="rtl"` and `lang="ar"` on `<html>`; logical properties only (`ms-*`, `pe-*`, `text-start`, `inset-inline-start`).
- Directional icons flip (chevrons, "open" arrows); clocks, charts and media controls do not.
- Codes and IDs (`ISS-2026-00042`, `REQ-2026-000123`) stay in Latin script, wrapped in `<bdi>` inside Arabic text.
- No letter-spacing and no uppercase in Arabic.
- Arabic strings from `design/prototype/Home.dc.html` (`renderVals`) are the initial translations; a native speaker reviews them.

## 10. Accessibility

Real `<button>`/`<a>`/`<input>` + `<label>` · visible 2 px focus ring with 2 px offset · text ≥ 4.5:1, UI edges and icons ≥ 3:1 · colour never the only signal · 44 px targets on touch layouts · `aria-label` on icon buttons · landmarks and labelled regions · tables with `<th scope>` · live region for toasts. Target: WCAG 2.2 AA.

## 11. Deliberate exceptions to the design-skill rules

| Rule | Exception | Why |
| --- | --- | --- |
| Neutral dark greys for dark mode | Dark mode uses the website's navy blacks (`#050C15`, `#0A1622`) | Brand continuity with the website |
| No hyphenated identifiers in copy | `ISS-2026-00042` style IDs keep hyphens | They are system identifiers customers quote |
| Skills give no RTL guidance | §9 rules from the website | Arabic is a first-class language |
| 44 px minimum everywhere | 32 px compact rows on desktop tables only | Density for agents working lists all day; touch layouts keep 44 |

## 12. Implementation starter

```css
/* frontend/src/styles/tokens.css */
:root {
  --bg-canvas: #F4F7FA; --bg-surface: #FFFFFF; --bg-subtle: #F7F9FB; --bg-hover: #ECF1F6;
  --bg-selected: #ECF7F8; --bg-nav-active: #E3EAF3;
  --text-primary: #0B1A2A; --text-secondary: #2A3A4A; --text-muted: #5A6B7C; --text-title: #0B2447;
  --text-link: #0E7C8A; --border-default: #E2E8EE; --border-strong: #C9D4DE; --border-divider: #EEF2F6;
  --action-primary: #0E7C8A; --action-hover: #0B6A76; --action-pressed: #095A64; --on-action: #FFFFFF;
  --focus-ring: #0E7C8A; --ease: cubic-bezier(0.22, 1, 0.36, 1);
  --font-sans: "Manrope", "Cairo", system-ui, sans-serif; --font-mono: "IBM Plex Mono", ui-monospace, monospace;
}
:root[data-theme="dark"] {
  --bg-canvas: #050C15; --bg-surface: #0A1622; --bg-subtle: #0D1A28; --bg-hover: #122234;
  --bg-selected: #0F2B36; --bg-nav-active: #122234;
  --text-primary: #E6EDF3; --text-secondary: #C8D6E2; --text-muted: #93A6B8; --text-title: #FFFFFF;
  --text-link: #3FCBD8; --border-default: #1D3245; --border-strong: #2B4A63; --border-divider: #16293A;
  --action-primary: #3FCBD8; --action-hover: #7FE3EC; --action-pressed: #A6EEF3; --on-action: #04212A;
  --focus-ring: #7FE3EC;
}
:root[lang="ar"] { --font-sans: "Cairo", "Manrope", system-ui, sans-serif; }
```

```js
// frontend/tailwind.config.js (extends frappe-ui's preset)
theme: { extend: {
  colors: {
    canvas: 'var(--bg-canvas)', surface: { DEFAULT: 'var(--bg-surface)', subtle: 'var(--bg-subtle)' },
    hover: 'var(--bg-hover)', selected: 'var(--bg-selected)', 'nav-active': 'var(--bg-nav-active)',
    ink: { DEFAULT: 'var(--text-primary)', secondary: 'var(--text-secondary)', muted: 'var(--text-muted)', title: 'var(--text-title)' },
    link: 'var(--text-link)',
    line: { DEFAULT: 'var(--border-default)', strong: 'var(--border-strong)', divider: 'var(--border-divider)' },
    action: { DEFAULT: 'var(--action-primary)', hover: 'var(--action-hover)', pressed: 'var(--action-pressed)', on: 'var(--on-action)' },
  },
  fontFamily: { sans: 'var(--font-sans)', mono: 'var(--font-mono)' },
  spacing: { 0.5: '2px', 1: '4px', 2: '8px', 3: '12px', 4: '16px', 6: '24px', 8: '32px', 10: '40px', 12: '48px', 16: '64px', 20: '80px', 24: '96px' },
  borderRadius: { panel: '12px', card: '8px', control: '8px' },
  height: { compact: '32px', control: '40px', target: '44px' },
  transitionTimingFunction: { brand: 'var(--ease)' },
}}
```
