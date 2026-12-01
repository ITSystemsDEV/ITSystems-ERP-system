# 01 — Product specification: ITSystems ERP

## 1. Context

**IT Systems Egypt** (New Cairo) delivers IT infrastructure: core-banking
infrastructure, health-sector infrastructure, turnkey projects, managed services (per-call
maintenance and maintenance agreements with or without spare parts), and IT operations
outsourcing (administrators, operators, helpdesk placed at client sites).

Today that work is assumed to run on spreadsheets, email and standalone tools (to be confirmed
by the discovery interviews). The ERP replaces that with one system, one login and one source of
truth, in English and Arabic.

## 2. Goals and non-goals

**Goals**

1. One place to run service delivery: agreements, covered hardware, tickets, SLA, renewals.
2. One approvals inbox for every request that needs a decision, across departments.
3. Internal team communication with clear layers (company, leadership, managers, departments,
   projects, direct), linked to ERP records.
4. Role-based dashboards so each person sees what needs their attention.
5. Grow department by department without rework: shared foundation, phased modules.

**Non-goals (for now)**

- Client-facing product / multi-tenant SaaS. The system is for IT Systems' own use. Do not add
  tenant isolation unless an ADR says otherwise.
- Replacing the accounting system before Phase 3, or running payroll before specialist review.
- Native mobile apps. The portal must work on phones as a responsive web app.

## 3. Users and roles

| Role (key) | Who | Main jobs in the system |
| --- | --- | --- |
| CEO (`ceo`) | CEO, directors | Company dashboard, approve high-value requests, leadership channel |
| Department manager (`dept_manager`) | Head of any department | Approve team requests, department dashboard |
| HR officer (`hr_officer`) | HR team | Employee records, leave, attendance, onboarding, announcements |
| Finance accountant (`finance_accountant`) | Finance team | Expenses, purchase approvals, (Phase 3) invoices and payroll |
| Service manager (`service_manager`) | Head of service delivery | Agreements, SLA, engineer allocation, renewals |
| Helpdesk agent (`helpdesk_agent`) | Service desk | Log and route client tickets |
| Field engineer (`field_engineer`) | Engineers on site | Work assigned tickets, record visits and parts |
| Employee (`employee`) | Everyone | Self-service: leave, requests, payslips, chat |
| System manager (`System Manager`) | IT admin | Configuration, users, roles (Frappe built-in) |

Users can hold several roles. Full access rules: `05-roles-permissions.md`.

## 4. Modules and phasing

| Area | Module | What it does | Built on | Phase |
| --- | --- | --- | --- | --- |
| Everyone | Home dashboard | Role-based KPIs and "needs attention" panels | its_erp portal | 1 |
| Everyone | Approvals inbox | All pending decisions in one list; approve/reject with comment | Frappe Workflow + its_erp | 1 |
| Everyone | ITS Connect | Layered team chat; share ERP records into chat | Raven | 1 |
| Everyone | Self-service | Leave requests, IT requests, my tickets, payslips (Phase 3) | HRMS, ERPNext Issue, portal | 1 |
| Service & IT | Service delivery | Agreements, covered assets, tickets, coverage check, SLA, renewals | ERPNext (Contract, Issue, SLA) + its_erp; Helpdesk evaluated (ADR-004) | 1 (prototype exists) |
| Service & IT | IT support | Internal staff requests, company asset assignment | ERPNext Issue (scope Internal IT) + Assets | 1 |
| People | Human resources | Employees, org chart, leave, attendance, onboarding, appraisals | Frappe HR | 1 |
| People | Outsourcing & staffing | Staff placed at clients, timesheets, certifications, billing | HRMS + ERPNext + its_erp | 2 |
| People | Payroll | Salary structures, payslips, tax, social insurance | Frappe HR payroll | 3 (specialist review) |
| Operations | Procurement | Purchase requests → approval → PO; suppliers | ERPNext Buying | 2 |
| Operations | Spare parts & warehouse | Stock by warehouse, serial numbers, parts used on tickets | ERPNext Stock | 2 |
| Operations | Projects | Turnkey project plans, tasks, timesheets, budget vs actual | ERPNext Projects | 2 |
| Commercial | Sales & CRM | Leads, pipeline, quotations, discount approval | ERPNext Selling | 2 |
| Finance | Finance & accounting | Invoices with ETA e-invoice status, payments, expenses | ERPNext Accounts + ETA connector | 3 (accountant review) |
| Admin | Roles & permissions | Role matrix, users | Frappe | 1 |

## 5. Key workflows (Phase 1)

### 5.1 Ticket coverage check (core of service delivery)

1. A client reports a fault. A helpdesk agent creates a ticket and selects the **serial number**.
2. On save, the system looks for an agreement that is **active** (submitted, today between start
   and end date), for the **same customer**, whose covered-assets table lists that serial.
3. Found → ticket gets `coverage_status = Covered`, the agreement link, `billable = No`, and the
   agreement's SLA. Not found → `Not covered`; expired agreement → `Expired`; both → `billable = Yes`
   and the default SLA.
4. Two matching agreements → pick the one with the latest end date and add a comment to the ticket.
5. No serial entered → coverage fields stay empty; the agent is warned, not blocked.
6. The ticket shows a coloured banner: green Covered, amber Billable/Expired (see `04-screens.md`).

### 5.2 Agreement lifecycle and renewal

Draft → Active (submitted) → Expiring soon (≤ `renewal_notice_days`, default 60) → Renewed (a new
agreement) or Expired. A daily job sends **one** alert per agreement per threshold to the Service
manager (Notification Log + ITS Connect bot message). A serial may not be covered by two
overlapping active agreements (validation error).

### 5.3 Approvals

Requests that need a decision — leave, purchase requests, expense claims, sales discounts above
limit — follow a Frappe Workflow. Each pending workflow action appears in the approver's
**Approvals inbox** with type, requester, department, amount/duration, details and an automatic
"check" line (e.g. leave balance, budget fit, limit exceeded). Approve or reject with an optional
comment; the requester is notified in ITS Connect. Decisions are audited. Undo is allowed only
until the next workflow step has started (the prototype's "Undo" is a design affordance; confirm
the business rule — open question Q4).

### 5.4 ITS Connect channel layers

| Layer | Example channels | Visible to | Who posts |
| --- | --- | --- | --- |
| Company-wide | #announcements, #general | Everyone | Announcements: leadership + HR; General: everyone |
| Leadership | #leadership | CEO and directors | Members |
| Managers | #managers | Department managers + leadership | Members |
| Department | #hr, #finance, #service-delivery, #it | Department members + their manager | Members |
| Project / client | #proj-delta-bank-upgrade | Named project members | Members |
| Direct | 1:1 and small groups | Participants only | Participants |

Membership of layer channels is **derived from HR data** (Employee → department, designation,
active status) and kept in sync automatically; leavers are removed when their Employee record is
set to Left. ERP records shared into chat render as cards; details show only if the viewer has
read permission on the record.

### 5.5 Leave request (end to end)

Employee submits leave in self-service → appears in their manager's Approvals inbox with balance
check → approve/reject → employee sees status and gets an ITS Connect notification → attendance
and leave balance update (standard HRMS).

## 6. Business rules to respect (confirmed so far)

| # | Rule | Source |
| --- | --- | --- |
| BR1 | A serial number can be in at most one active agreement at a time | Design |
| BR2 | Renewal alert at `renewal_notice_days` before end date, default 60, once per agreement | Design |
| BR3 | Agreement value is hidden from helpdesk agents and field engineers (permlevel 1) | Design |
| BR4 | Sales discounts above 5% need CEO/manager approval | Prototype sample — **confirm** |
| BR5 | Field engineers see only tickets assigned to them | Design |
| BR6 | #announcements: only leadership and HR may post | Design |
| BR7 | Work week Sunday–Thursday; SLA working hours Sun–Thu 09:00–17:00 Africa/Cairo (sample "Standard 8x5") | Design — confirm real SLA hours |

## 7. Non-functional requirements

| Area | Requirement |
| --- | --- |
| Language | English and Arabic, full RTL; Arabic numerals optional per user |
| Accessibility | WCAG 2.1 AA for portal screens: keyboard navigation, labels, 4.5:1 contrast, 44 px targets |
| Responsiveness | Portal usable from 360 px width; side menu collapses; tables scroll inside their box |
| Performance | Portal pages interactive < 2 s on office network with ~200 users; lists paginated server-side |
| Security | SSO-ready login, MFA for admins/finance/HR, least privilege, audit trail on sensitive fields, TLS everywhere |
| Data protection | Egypt PDPL (Law 151/2020): retention schedule, records of processing, hosting decision with legal; no personal data in logs |
| Availability | Business hours SLA to be agreed; daily encrypted backups, monthly restore test |
| Auditability | Track changes on agreements, approvals, permissions, prices, bank details |

## 8. Out of scope until approved

Accounting entries, ETA e-invoicing submission, payroll calculation, data migration from current
tools, client portal, integration with Microsoft 365, production hosting.
