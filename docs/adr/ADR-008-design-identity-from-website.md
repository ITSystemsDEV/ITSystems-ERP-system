# ADR-008 — ERP visual identity follows the website, tuned for daily work

Status: Proposed (2026-12-01)

## Context
The handoff design used Inter with a navy `#002850` / steel `#4070A8` palette. Since then the public website shipped with its own identity: Manrope (EN), Cairo (AR), IBM Plex Mono, dark navy `#050C15`, cyan `#3FCBD8` (dark) / teal `#0E7C8A` (light). Management asked for the ERP to share that identity "but a little different", and to apply the `elayadesign/ai-design-skills` rules, which ban Inter, require role-named two-layer tokens, a fixed spacing scale, nested radii, flat surfaces and a complete state set.

## Decision
- Same logo and typefaces as the website (Manrope is on the skills' approved list).
- **Light theme by default** (the website is dark-first); dark theme available and built from the website's dark tokens.
- Teal `#0E7C8A` is the single action colour; navy `#0B2447` carries titles and active navigation; flat surfaces, no gradients.
- Tokens, spacing, radius, states and motion follow the skills; deliberate exceptions (dark navy instead of neutral greys, hyphenated IDs, RTL rules, compact desktop rows) are listed in `03-design-system.md` §11.
- Prototype layouts and flows (`design/prototype`, `04-screens.md`) are unchanged.

## Consequences
+ Customers and staff see one company across website and ERP; one font set to self-host.
+ Status colours from the handoff are kept, so their meaning and contrast are unchanged.
− Prototype HTML files still show the old palette; `03-design-system.md` and the Claude Design screens are the visual source of truth from now on.
