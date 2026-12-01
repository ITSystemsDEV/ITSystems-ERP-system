# ADR-002 — ITS Portal (Vue + frappe-ui) for everyday users, Desk for power users

Status: Accepted

## Context
The approved design (role dashboards, unified approvals inbox, bilingual app shell) differs from
Frappe Desk's generic list/form UI. Restyling Desk heavily with CSS breaks on upgrades.

## Decision
Build a single-page portal at `/its` with Vue 3 + frappe-ui + Tailwind, the same stack Frappe uses
for its Helpdesk and CRM apps. It calls only `its_erp.api.*` whitelisted, permission-checked
methods and standard REST. Desk stays for admins, configuration and modules not yet designed.
Desk gets only light branding (logo, colours) via `app_include_css`.

## Consequences
+ Matches the design; upgrade-safe; one backend and permission model.
− Two UIs to maintain; every portal screen needs an API and tests.
Rule: a module gets a portal screen only after it has an approved design (see 04-screens §6).
