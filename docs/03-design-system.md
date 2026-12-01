# 03 — Design system (taken from the design prototype)

Source of truth: `design/prototype/*.dc.html`. Values below are extracted from those files.
Implement them once as a Tailwind theme + a small component library in `frontend/src/components/`,
then use only tokens in screens.

## 1. Brand

- Logo: `design/assets/itsystems-logo.png` (mountains + serif "ITSystems" wordmark). Header height 40 px; site map 64 px. Always link the logo to Home.
- Brand colours come from the logo: **navy `#002850`** and **steel blue `#4070A8`**.
- Tone: calm, corporate, light surfaces, one strong colour (navy) for primary actions and headings.

## 2. Colour tokens

| Token | Hex | Use |
| --- | --- | --- |
| `brand-navy` | `#002850` | Page titles, primary buttons, selected chips, active filter |
| `brand-steel` | `#4070A8` | Focus/selected borders, secondary button border, accents |
| `link` | `#2F5E99` | Links, KPI "info" numbers; hover → `brand-navy` |
| `ink` | `#14213D` | Body text |
| `ink-secondary` | `#3D4A5C` | Secondary text on tinted backgrounds |
| `muted` | `#5B6577` | Labels, captions, meta (passes 4.5:1 on white) |
| `canvas` | `#F4F6FA` | Page background |
| `surface` | `#FFFFFF` | Cards, panels, header |
| `surface-subtle` | `#F8FAFC` | Inputs, record cards |
| `border` | `#DCE3EC` | Card and panel borders |
| `border-strong` | `#C9D3E0` | Inputs, filter chips |
| `divider` | `#EEF1F5` | Row separators inside panels |
| `tint-blue` | `#DCE7F5` | Active nav item, type chips, avatars |
| `tint-blue-soft` | `#EEF3FA` | Hover backgrounds |
| `selected-bg` | `#F5F8FD` | Selected list item |

**Status colours (fixed meaning — never reuse for decoration)**

| Meaning | Text | Background | Examples |
| --- | --- | --- | --- |
| Success / covered / on track / approved | `#1F6B3D` | `#E3F2E8` | Covered pill, Approve button (solid `#1F6B3D`) |
| Warning / needs attention / pending / expiring / billable | `#8A5300` | `#FFF3DC` | Pending, Expiring soon, Billable |
| Danger / breached / rejected | `#B42318` | `#FDECEA` | SLA breached, Reject button (outline) |
| People / workload accent | `#B4480F` | `#FDEBDD` (border `#F0B48A`) | "On leave today" KPI, "working prototype" chip |

## 3. Typography

- Latin: **Inter** 400/500/600/700. Arabic: **Noto Sans Arabic** 400/600/700. Stack: `Inter, 'Noto Sans Arabic', system-ui, sans-serif`.
- Scale (px / weight): site title 32/700 · page title 28/700 · section 18/700 · panel title 16/700 ·
  body 14–15/400 · meta 13/400 · chip & caption 12/600 · nav group label 12/600 uppercase, letter-spacing 0.04em · KPI value 34/700, line-height 1.
- Line height 1.45–1.5 for paragraphs.

## 4. Space, size, shape

- Spacing scale (px): 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 40, 48, 64. Page padding 24; panel padding 20–22; card padding 18.
- Content max width: 1280 (site map, approvals) / 1440 (app shell).
- Radius: pill 999 · card/panel 12 · list item 10 · input/button 8 · search field 20.
- Control heights: chip/filter 36 · input/select 40 · primary button and icon button 44 (touch target).
- Elevation: none. Borders separate surfaces; selected state = steel border + 1 px inset ring.

## 5. Layout

- **App shell**: white top bar (logo, global search, sample/env badge, language toggle, chat icon,
  notifications, user menu) over a two-column body: side nav (220–260 px) + main (`flex: 999 1 560px; min-width: 0`).
  Body wraps under ~840 px so the nav stacks above content on phones.
- Grids: KPI cards `repeat(auto-fill, minmax(200px, 1fr))`, gap 16; panels `repeat(auto-fit, minmax(300px, 1fr))`, gap 16; site-map cards `minmax(260px, 1fr)`.
- List + detail (approvals): list `flex: 999 1 520px`, detail panel `flex: 1 1 340px`; stacks on small screens.
- Chat: channel list (230–280) · conversation (flex) · info panel (240–300).

## 6. Components (build these once)

| Component | Anatomy | States | Seen in |
| --- | --- | --- | --- |
| `AppHeader` | logo, search, env badge, lang toggle, chat, bell, user | — | all |
| `SideNav` | grouped links; group label (caption style); active item tint-blue + 600 weight | active, hover | Home |
| `KpiCard` | label (13 muted), value (34/700, status colour) | loading skeleton | Home |
| `Panel` | title 16/700, rows with divider, footer link | empty state text | Home |
| `StatusPill` | 12/600 text on status bg, pill radius | success / warning / danger / info / neutral | Approvals, Chat |
| `TypeChip` | 12/600, tint-blue bg, navy text | — | Approvals |
| `FilterChips` | row of 36 px chips; selected = navy fill, white text | selected, hover, focus | Approvals |
| `ApprovalListItem` | type chip · title + "requester · age" · amount · status pill; whole row is a `<button>` | selected, hover, focus | Approvals |
| `DetailPanel` | chips row, title, `<dl>` facts, comment `<textarea>`, Approve (solid green) / Reject (red outline), result box + Undo | pending, decided | Approvals |
| `ChannelList` | layer groups (caption labels), channel buttons with lock icon for private | active | Chat |
| `MessageItem` | avatar initials (36 px circle, tint-blue), name 700, "role · time" meta, text, optional `RecordCard` | — | Chat |
| `RecordCard` | caption "TICKET", title, subtitle, status pills, "Open ticket →" | no-permission variant (title only) | Chat |
| `Composer` | input 44 px + Send (navy); read-only notice replaces it when posting not allowed | enabled, read-only | Chat |
| `CoverageBanner` | full-width 40 px banner: dot + one-line status; green covered, amber billable/expired | covered, billable, expired, unknown | Ticket (see Prototype screens doc) |

## 7. Iconography

Inline stroke SVG, 1.8–2 px stroke, `currentColor`, 14–22 px. No emoji. Icon-only buttons carry `aria-label`.

## 8. Arabic and RTL

- The language toggle shows the *other* language's name ("عربي" / "English").
- Set `dir="rtl"` and `lang="ar"` on `<html>`; use logical properties only (`margin-inline-start`, Tailwind `ms-*`, `text-start`).
- Arrows in links flip: "Open … →" becomes "← فتح …".
- Keep codes and IDs (AGR-0007, ISS-00042, channel names) in Latin script inside Arabic text.
- Arabic strings used in the prototype are in `design/prototype/Home.dc.html` (`renderVals`) — reuse them as initial translations, then have a native speaker review.

## 9. Accessibility checklist

Real `<button>`/`<a>`/`<input>` + `<label>` (no clickable divs) · visible focus ring (steel, 2 px) ·
contrast ≥ 4.5:1 for text (tokens above pass) · colour never the only signal (pills carry words) ·
44 px targets · `aria-label` on icon buttons · lists and regions labelled (`aria-label="Channels"` etc.).

## 10. Tailwind theme starter

```js
// frontend/tailwind.config.js (extend frappe-ui's preset)
theme: { extend: {
  colors: {
    brand: { navy: '#002850', steel: '#4070A8' }, link: '#2F5E99',
    ink: { DEFAULT: '#14213D', secondary: '#3D4A5C' }, muted: '#5B6577',
    canvas: '#F4F6FA', surface: { DEFAULT: '#FFFFFF', subtle: '#F8FAFC' },
    line: { DEFAULT: '#DCE3EC', strong: '#C9D3E0', divider: '#EEF1F5' },
    tint: { blue: '#DCE7F5', soft: '#EEF3FA', selected: '#F5F8FD' },
    ok: { fg: '#1F6B3D', bg: '#E3F2E8' }, warn: { fg: '#8A5300', bg: '#FFF3DC' },
    bad: { fg: '#B42318', bg: '#FDECEA' }, people: { fg: '#B4480F', bg: '#FDEBDD', line: '#F0B48A' },
  },
  fontFamily: { sans: ['Inter', 'Noto Sans Arabic', 'system-ui', 'sans-serif'] },
  borderRadius: { card: '12px', item: '10px', control: '8px' },
  height: { chip: '36px', control: '40px', target: '44px' },
}}
```
