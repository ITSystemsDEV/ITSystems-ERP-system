# 02 — Architecture

Status: target architecture for Phase 1. Decisions and their reasons are in `adr/`.

## 1. Principles

1. **Modular monolith on Frappe.** One site, one database, one deployable bench. Modules talk
   through Python service functions and DocType links, never through each other's tables.
2. **Configure → extend → build.** Use standard Frappe/ERPNext/HRMS/Raven behaviour first,
   extend via fixtures and hooks second, write new DocTypes last (ADR-001).
3. **Two front doors, one backend.** Power users and admins use Frappe **Desk**. Everyday users
   use the **ITS Portal** — a Vue SPA that matches the design prototype — over the same
   permission-checked APIs (ADR-002).
4. **Upgrade-safe.** Zero edits to third-party apps; everything custom lives in `its_erp`.
5. **Permission is enforced on the server**, never only by hiding UI.

## 2. System context

```mermaid
flowchart LR
  subgraph Users
    E[Employees] ---|browser / phone| P
    A[Admins & power users] ---|browser| D
  end
  subgraph Bench["Frappe bench (one site)"]
    P[ITS Portal SPA<br/>/its] --> API[its_erp APIs]
    D[Frappe Desk<br/>/app] --> FW
    R[Raven UI<br/>/raven] --> FW
    API --> FW[Frappe Framework v16]
    FW --> ERP[ERPNext v16]
    FW --> HR[Frappe HR]
    FW --> RV[Raven]
    FW --> ITS[its_erp app]
    FW --> Q[(Redis: queue, cache, realtime)]
    FW --> DB[(MariaDB)]
  end
  FW --> MAIL[Email server]
  FW -.Phase 3.-> ETA[ETA e-invoicing API]
  FW -.when approved.-> SSO[Company identity provider]
```

## 3. Apps on the bench

| App | Source | Role | We modify it? |
| --- | --- | --- | --- |
| frappe | Frappe, v16 branch | Framework: DocTypes, auth, permissions, workflow, REST, scheduler | Never |
| erpnext | Frappe, v16 branch | Customer, Contract, Serial No, Item, Issue, SLA, Assets, Buying, Stock, Projects, Selling, Accounts | Never |
| hrms | Frappe HR, v16-compatible branch | Employee, Department, Leave, Attendance, Onboarding, Appraisal, (Payroll) | Never |
| raven | The Commit Company / Frappe, v16-compatible branch | Team chat: channels, DMs, threads, document sharing, bots | Never |
| helpdesk | Frappe | Optional; evaluated in a Phase 1 spike (ADR-004) | Never |
| **its_erp** | ours | Custom fields, DocTypes, services, APIs, portal SPA, fixtures, seed data | Yes — all our code |

Check branch compatibility for each app against Frappe v16 before installing; record versions in
`docs/06-build-order.md` §5.

## 4. `its_erp` app layout

```text
apps/its_erp/
├── its_erp/
│   ├── hooks.py                 # doc_events, scheduler_events, fixtures, website_route_rules, permission hooks
│   ├── modules.txt              # ITS Core, ITS Service Delivery, ITS Approvals, ITS Connect, ITS People, ITS Portal
│   ├── its_core/                # shared: roles setup, utilities, audit helpers
│   ├── its_service_delivery/    # agreements, coverage check, renewals
│   │   ├── doctype/its_agreement_asset/
│   │   ├── services/coverage.py, agreements.py, renewals.py
│   │   └── report/agreements_expiring/, sla_compliance_by_customer/
│   ├── its_approvals/
│   │   └── services/inbox.py, checks.py     # aggregates Workflow Actions; per-doctype "check" lines
│   ├── its_connect/
│   │   ├── doctype/its_channel_rule/        # layer → Raven channel membership rules
│   │   └── services/membership.py, notify.py
│   ├── its_people/              # HRMS extensions only (custom fields, hooks)
│   ├── its_portal/              # portal page + build glue
│   ├── api/                     # whitelisted endpoints for the portal: home.py, approvals.py, service.py, me.py
│   ├── setup/install.py, demo.py # after_install, idempotent fictional seed
│   ├── fixtures/                # Custom Field, Property Setter, Role, Workflow, Workspace, Number Card…
│   ├── public/                  # built portal assets
│   └── www/its.html             # SPA entry served at /its
├── frontend/                    # Vue 3 + Vite + frappe-ui + Tailwind (tokens from 03-design-system.md)
│   └── src/{router,pages,components,stores,i18n}
└── tests/ (or test_*.py beside code)
```

If the prototype app `its_service` exists in the bench, migrate its code and fixtures into
`its_erp/its_service_delivery/` (ADR-005), keeping field names (`its_*`) so data and tests carry over.

## 5. Data model — Phase 1

Standard DocTypes are reused; custom work is limited to the rows marked **custom**.

```mermaid
erDiagram
  CUSTOMER ||--o{ ADDRESS : "sites"
  CUSTOMER ||--o{ CONTRACT : "agreements"
  CONTRACT ||--o{ ITS_AGREEMENT_ASSET : "covers (custom child)"
  ITS_AGREEMENT_ASSET }o--|| SERIAL_NO : "device"
  ITS_AGREEMENT_ASSET }o--o| ADDRESS : "site"
  SERIAL_NO }o--|| ITEM : "model"
  CONTRACT }o--o| SERVICE_LEVEL_AGREEMENT : "its_service_level_agreement"
  ISSUE }o--|| CUSTOMER : "customer"
  ISSUE }o--o| SERIAL_NO : "its_serial_no"
  ISSUE }o--o| CONTRACT : "its_agreement (set by check)"
  ISSUE }o--o| SERVICE_LEVEL_AGREEMENT : "applied SLA"
  EMPLOYEE }o--|| DEPARTMENT : "belongs to"
  EMPLOYEE ||--o| USER : "login"
  ITS_CHANNEL_RULE }o--|| RAVEN_CHANNEL : "keeps members in sync"
```

| DocType | Type | Fields we add / own | Notes |
| --- | --- | --- | --- |
| Contract | standard + **custom fields** | `its_agreement_type` (Select: Maintenance incl. parts / Maintenance excl. parts / Per-call / Outsourcing), `its_service_level_agreement` (Link SLA), `its_renewal_notice_days` (Int, default 60), `its_annual_value` (Currency, permlevel 1), `its_covered_assets` (Table → ITS Agreement Asset), `its_renewal_alert_sent_on` (Date, hidden, read-only) | Business label in UI: "Agreement" |
| ITS Agreement Asset | **custom child DocType** | `serial_no` (Link Serial No, reqd), `item_code` (fetch), `site_address` (Link Address), `coverage_notes` | |
| Issue | standard + **custom fields** | `its_serial_no` (Link Serial No), `its_agreement` (Link Contract, RO), `its_coverage_status` (Select: Covered / Not covered / Expired, RO), `its_billable` (Check, RO), `its_request_scope` (Select: Client / Internal IT) | Internal IT requests reuse Issue with scope = Internal IT |
| Service Level Agreement | standard | — | Seed "Standard 8x5" (sample, confirm real targets) |
| Employee, Department, Leave Application, Attendance, Employee Onboarding | standard (HRMS) | none in Phase 1 unless a gap is proven | |
| Workflow, Workflow Action | standard | Workflows as fixtures: Leave Application, Material Request (purchase), Expense Claim, Quotation discount | Inbox reads Workflow Action |
| Raven Channel / Raven Channel Member | standard (Raven) | — | Created and synced by `its_erp.its_connect` |
| ITS Channel Rule | **custom DocType** | `channel` (Link Raven Channel), `layer` (Select), `rule_type` (All active employees / Department / Designation list / Role / Manual), `rule_value`, `posting` (Everyone / Restricted roles), `posting_roles` (Table MultiSelect Role) | Source of truth for layer membership |

## 6. Server behaviour (hooks and jobs)

| Trigger | Handler | Does |
| --- | --- | --- |
| `Issue.validate` | `its_service_delivery.services.coverage.apply_coverage` | Coverage check §5.1 of the spec; sets SLA |
| `Contract.validate` | `its_service_delivery.services.agreements.validate_unique_coverage` | BR1: no serial in two overlapping active agreements |
| daily | `its_service_delivery.services.renewals.send_renewal_alerts` | BR2: one alert per agreement; Notification Log + Raven bot DM |
| `Workflow Action` created/closed | `its_approvals.services.inbox.on_action_change` | Push realtime update to the approver's inbox |
| `Employee.on_update` (status, department, designation) | `its_connect.services.membership.sync_employee` | Add/remove from layer channels |
| hourly | `its_connect.services.membership.reconcile_all` | Self-heal drift between rules and members |
| `Raven Message.before_insert` | `its_connect.services.membership.enforce_posting` | BR6 if Raven has no native post restriction (verify first) |

Rules: handlers are idempotent; long work goes to `frappe.enqueue`; external calls never inside a
DB transaction (enqueue after commit).

## 7. Portal API (whitelisted, all permission-checked)

| Endpoint | Method | Returns |
| --- | --- | --- |
| `its_erp.api.me.get_context` | GET | user, full name, roles, employee, department, language, allowed nav groups |
| `its_erp.api.home.get_dashboard` | GET | KPI cards and panels for the user's roles (counts via `frappe.get_list`, so permissions apply) |
| `its_erp.api.approvals.list_pending` | GET | `filter`, `page` → items `{name, reference_doctype, reference_name, type, title, requester, department, amount, age, check, status}` |
| `its_erp.api.approvals.get_detail` | GET | one item + allowed transitions |
| `its_erp.api.approvals.decide` | POST | `reference_doctype, reference_name, action ("Approve"/"Reject"), comment` → applies `frappe.model.workflow.apply_workflow`, adds comment, notifies requester |
| `its_erp.api.service.ticket_coverage` | GET | coverage status for the ticket banner |
| `its_erp.api.connect.unread_summary` | GET | latest messages per visible channel for the home panel |

Conventions: snake_case keys, ISO dates, amounts as numbers + currency code, translated labels
from the server. Errors via `frappe.throw` with translated messages; the portal shows them in a toast.

## 8. Portal SPA

- Vue 3 + Vite + **frappe-ui** + Tailwind; served at `/its/*` via `website_route_rules`
  (same pattern as Frappe's own Helpdesk and CRM apps — read their `hooks.py` and `www/` for the
  current v16 approach before scaffolding).
- Auth: Frappe session cookie; CSRF token from the boot payload; unauthenticated → `/login?redirect-to=/its`.
- Routing: `/its` home, `/its/approvals`, `/its/approvals/:id`, `/its/service/tickets/:id`, `/its/connect` (opens Raven, see ADR-003).
- i18n: messages loaded from Frappe translations for the user's language; `dir` attribute on `<html>` switched by language; Tailwind logical utilities only.
- State: Pinia or frappe-ui resources; no business logic in the client.

## 9. Environments and delivery

| Env | Where | Data | Purpose |
| --- | --- | --- | --- |
| dev | Developer laptop, `frappe_docker` devcontainer | Fictional seed | Build |
| test/CI | GitHub Actions (bench in container) | Fixtures + seed | Automated tests on every PR |
| staging | **TBD with IT** (hosting decision) | Masked copy | UAT, restore tests |
| production | **TBD** — must satisfy Egypt PDPL cross-border rules | Real | Live |

CI pipeline: lint (ruff, eslint, prettier) → build portal → `bench run-tests --app its_erp` →
Playwright smoke on the portal → artefact. Branches: `main` protected; feature branches + PR review.

## 10. Security architecture

- Roles and DocPerm as fixtures; `permlevel 1` for agreement value; **permission query
  conditions** for Issue so field engineers see only tickets assigned to them (BR5).
- User Permissions restrict managers to their own department where needed (HR, approvals).
- MFA (Frappe two-factor) for System Manager, HR and finance roles; SSO via OAuth/LDAP when IT provides an IdP.
- Track Changes on Contract, ITS Agreement Asset, Workflow-driven doctypes, Role/User.
- No PII in logs or error messages; demo data only in non-production.
- Backups: `bench backup --with-files` daily, encrypted, off-site; monthly restore into staging.

## 11. Later integrations (do not build yet)

ETA e-invoicing / e-receipt (Phase 3, via a signing-capable connector), bank files, Microsoft 365
if chosen, client portal for tickets.
