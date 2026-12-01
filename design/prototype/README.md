# Design prototype source files

Exported from the Claude Design canvas "ITSystems ERP — Design Prototype" (round 1). Four screens:

| File | Screen | Interactive behaviour in the prototype |
| --- | --- | --- |
| `Main.dc.html` | Site map of all modules with phase labels | Links to the other screens |
| `Home.dc.html` | Home dashboard | "View as" role switcher filters nav and KPIs; English/Arabic (RTL) toggle |
| `Approvals.dc.html` | Approvals inbox | Filters, select item, approve/reject with comment, undo |
| `Connect.dc.html` | ITS Connect chat | "View as" changes visible channels; read-only announcements; send a message |

## How to read them

These are **Design Component** files for the Claude Design canvas, not production code. They
will not render on their own (they need the canvas runtime `support.js`). Read them as a precise
spec:

- **Markup inside `<x-dc>`**: layout, structure, copy, inline styles (exact sizes, colours, gaps).
- **`<helmet><style>`**: shared classes (chips, nav items, pills) and their colours.
- **`{{hole}}` placeholders**: values computed in the script.
- **`<sc-for>` / `<sc-if>`**: repeated lists and conditional blocks.
- **`<script type="text/x-dc">` → `renderVals()`**: the sample data, role rules (which role sees
  which nav item and KPI), Arabic strings, and interaction handlers. Treat the role arrays and KPI
  definitions as the intended behaviour; treat names, numbers and dates as **fictional sample data**.
- Images use `/_blob/…` URLs from the canvas; use `design/assets/itsystems-logo.png` instead.

Production implementation follows `docs/03-design-system.md` and `docs/04-screens.md`; where the
prototype and the docs disagree, the docs win and the difference should be flagged.
