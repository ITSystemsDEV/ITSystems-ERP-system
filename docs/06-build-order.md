# 06 — Build order and backlog

Build in this order. Each step ends with the definition of done in `CLAUDE.md`: fresh-site install
works, tests pass (including negative permission tests), English and Arabic checked, fixtures
exported, docs updated.

## 0. Status (2026-12-01)

| Step | State |
| --- | --- |
| 0 Foundation | Done: image (Frappe / ERPNext / HRMS v16, Raven, its_erp), CI with a bench job, test install on the dev PC (`deploy/RUNBOOK.md`) |
| 1 Roles & seed | Done: ITS roles, Issue DocPerms, field engineers see assigned tickets only, fictional demo users (`setup/demo.py`); checked on two PCs |
| Website intake (docs/08) | Done: staging website connected; requests arrive as Issues within a minute |
| Desk branding (ADR-002 light layer) | Done: IT Systems tile, home workspace and sidebar, fonts, teal accent, logos (`03-design-system.md` §1.1) |
| 2 Service delivery | Not started |
| **3 Portal shell → next** | Not started. The designed screens (`design/prototype/*.dc.html`) are this portal at `/its`, not the Desk |
| 4–8 | Not started |

Open follow-ups: Arabic translations for the new Desk labels; dark-mode surfaces in the website navy; website Google / Microsoft sign-in so `its_email_verified` can be true.

## 1. Scope groups

| Group | Scope | Gate |
| --- | --- | --- |
| **Phase 1 (build now)** | Foundation, portal shell, Service delivery, IT support, HR core, Approvals inbox, ITS Connect, Home dashboard | — |
| Phase 2 | Procurement, Spare parts & warehouse, Sales & CRM, Projects, Outsourcing & staffing | Phase 1 accepted |
| Phase 3 | Finance & accounting with ETA e-invoicing, Payroll | Accountant and payroll specialist sign-off |

## 2. Phase 1 build steps

| Step | Epic | Outcome |
| --- | --- | --- |
| 0 | E0 Foundation | Bench with frappe, erpnext, hrms, raven on v16 (`scripts/01`); `its_erp` installed (`scripts/02`); CI workflow; fresh-site check passes; `its_service` migrated (ADR-005); Helpdesk spike note (ADR-004) |
| 1 | E1 Roles & seed | Roles, DocPerms, departments, fictional test users, permission test helper |
| 2 | E2 Service delivery | Covered assets, coverage check, renewal alerts, SLA, Desk banners, reports, "Service Operations" workspace |
| 3 | E3 Portal shell | Vue/frappe-ui app at `/its`, design tokens, header, role-based side nav, i18n + RTL |
| 4 | E4 Home dashboard | Dashboard API, KPI cards, three panels |
| 5 | E5 Approvals | Workflows (leave, purchase, expense, discount), inbox API + screen, realtime, notifications |
| 6 | E6 ITS Connect | Raven branding, channel rules, membership sync, posting restriction, bot notifications, record cards |
| 7 | E7 HR core & IT support | HRMS setup (leave types, Sun–Thu work week holidays, approvers), internal IT requests, asset assignment |
| 8 | E8 Hardening | Security review, performance pass, backup/restore check, user guide, demo script |

## 3. User stories — Steps 0 to 2

**E0-1 Fresh install.** As a developer I want one command sequence to build a working site so that
anyone can reproduce the system.
- [ ] `scripts/fresh-site-check.sh` creates a new site, installs all apps and `its_erp`, seeds, runs all tests, and passes.
- [ ] CI runs the same on every pull request.

**E1-1 Roles.** As an admin I want the eight business roles so that access follows the matrix.
- [ ] Roles and DocPerms exported as fixtures; matrix in `05-roles-permissions.md` §2 enforced for Contract, Issue, ITS Agreement Asset.
- [ ] One negative test per role.

**E2-1 Covered assets.** As a service manager I want to list the serial numbers each agreement
covers so that coverage can be checked automatically.
- [ ] Contract shows a covered-assets table (serial, item fetched, site).
- [ ] Saving an agreement whose serial is already in another overlapping active agreement fails with a translated message (BR1).

**E2-2 Coverage check.** As a helpdesk agent I want the ticket to tell me if the device is covered
so that I know whether the call is billable.
- [ ] All six cases in spec §5.1 behave as described (one unit test each).
- [ ] Covered tickets get the agreement's SLA through ERPNext's standard SLA mechanism.
- [ ] Banner on the Issue form: green / amber / none.

**E2-3 Renewal alerts.** As a service manager I want a single alert before an agreement ends so
that no renewal is missed.
- [ ] Daily job alerts once per agreement inside `its_renewal_notice_days` (frozen-time test).
- [ ] Alert is a Notification Log entry and, once Step 6 exists, a Raven bot message.

**E2-4 Agreement value privacy.** As the company I want contract values hidden from agents and engineers.
- [ ] Agents and engineers cannot read `its_annual_value` via form, list, report or REST (tests).

Later steps: acceptance criteria are in `04-screens.md` (§2 Home, §3 Approvals, §4 Connect, §5 Desk forms).

## 4. Versions in use

Confirmed 2026-12-01 by the CI integration job (`.github/workflows/ci.yml`): the bench installs every app below and `its_erp` tests pass. Pin exact commits or tags before go-live.

| Component | Branch / version |
| --- | --- |
| frappe | `version-16` branch |
| erpnext | `version-16` branch |
| hrms | `version-16` branch |
| raven | `main` branch |
| frappe-ui | _set in Step 3 (portal)_ |
| Node / Python / MariaDB / Redis | Node 24 · Python 3.14 · MariaDB 11.4 · Redis 7.4 |

## 5. Open questions — do not guess

Where a step needs one of these, use the placeholder shown, mark it `# PLACEHOLDER Qn` in code,
and list it in the step summary.

| # | Question | Placeholder until answered |
| --- | --- | --- |
| Q1 | Confirm platform and Phase 1 scope with management | As in this pack |
| Q2 | Real department list and managers | Management, Service Delivery, Human Resources, Finance, IT Support, Sales |
| Q3 | Real SLA targets and working hours | "Standard 8x5": High 4h/1d, Medium 8h/3d, Low 1d/5d; Sun–Thu 09:00–17:00 Africa/Cairo |
| Q4 | Can an approver undo a decision, and until when? | No undo in production |
| Q5 | Discount and purchase approval limits | Discount > 5% needs approval; purchases > EGP 50,000 need executive approval |
| Q6 | Microsoft Teams or Raven? | Raven |
| Q7 | Hosting location and PDPL position | Local Docker only |
| Q8 | Identity provider for SSO | Frappe login + two-factor for admin, HR, finance |
| Q9 | Coverage per serial, site or contract line? | Per serial |
