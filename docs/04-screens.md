# 04 — Screens

Each built screen below exists in `design/prototype/`. The prototype uses hard-coded sample data
and a "View as" role switcher for demos; production replaces both with real data and the
logged-in user's roles. Match layout, copy and behaviour; adapt pixel details to frappe-ui
components where they differ slightly.

Common states for every screen: **loading** (skeletons, no layout shift) · **empty** (one sentence
+ next action) · **error** (toast + retry) · **no permission** (403 page with a link Home).

---

## 1. Site map — `Main.dc.html`

Purpose: design overview for stakeholders. **Not a production screen.** Use its module list,
descriptions and phase labels as the source for the portal's navigation config and for an
optional "All modules" page (`/its/modules`) showing modules the user can access.

## 2. Home dashboard — `Home.dc.html` → route `/its`

| Aspect | Spec |
| --- | --- |
| Data | `api.me.get_context` (nav groups, roles, language) + `api.home.get_dashboard` |
| Header | Logo → `/its`; search (Phase 1: searches DocTypes the user can read via Frappe's search; Phase 2: command palette); env badge "Sample data" only on non-production; language toggle; chat icon → Connect; bell → Notification Log |
| Greeting | "Good morning" / time-of-day variants + "Dashboard for {role} · week of {date}" |
| Side nav | Groups and items filtered by role exactly as the matrix in `05-roles-permissions.md` §2; active item highlighted |
| KPI cards | Role-dependent set (below); each card links to the filtered list behind the number |
| Panels | "Waiting for your approval" (top 3, link to inbox) · "Agreements expiring soon" (top 2 within notice period, link to report) · "Latest in ITS Connect" (3 latest messages from channels the user can see) |
| Arabic | Toggle switches `lang`/`dir`, persists to `User.language` |

KPI definitions (counts respect permissions):

| KPI | Definition | Roles that see it | Colour |
| --- | --- | --- | --- |
| Open tickets | Issues with status Open/Replied, scope Client | ceo, dept_manager, service_manager, helpdesk_agent, field_engineer (own) | link |
| SLA breaches this month | Issues with `agreement_status = Failed` (or resolution after due), created this month | ceo, dept_manager, service_manager, helpdesk_agent | danger |
| Agreements expiring in 60 days | Active Contracts with end date within their notice days | ceo, dept_manager, service_manager | warning |
| Waiting for your approval | Open Workflow Actions for the user | ceo, dept_manager, hr_officer, finance_accountant, service_manager | navy |
| On leave today | Approved Leave Applications covering today (department-scoped for managers) | ceo, dept_manager, hr_officer | people |
| Open purchase requests | Material Requests (Purchase) not completed | ceo, dept_manager, finance_accountant | link |
| My open tickets | Issues raised by me | employee | link |
| My leave balance (days) | HRMS leave balance, main leave type | employee, field_engineer, helpdesk_agent | navy |

Acceptance criteria
- [ ] Each of the 8 roles sees exactly the nav items and KPIs in the matrix; a test user per role proves it.
- [ ] Every KPI number equals the count of the list it links to.
- [ ] Arabic mode renders RTL with no clipped or mirrored-wrong elements; preference persists after reload.
- [ ] Page usable at 360 px width.

## 3. Approvals inbox — `Approvals.dc.html` → routes `/its/approvals`, `/its/approvals/:id`

| Aspect | Spec |
| --- | --- |
| Data | `api.approvals.list_pending(filter, page)`, `get_detail`, `decide` |
| Header line | "Everything waiting for your decision… {n} still pending." |
| Filters | All · Leave · Purchases · Expenses · Discounts (map to Leave Application, Material Request, Expense Claim, Quotation) |
| List item | Type chip · title · "requester · age" · amount/duration · status pill (Pending/Approved/Rejected) |
| Detail | Requested by, Department, Amount or length, Details, **Check** (server-computed hint: leave balance / budget fit / limit exceeded / receipt attached), optional comment, Approve / Reject |
| After decision | Result box "Approved. {requester} gets a notification in ITS Connect." + comment echo; list item pill updates; pending count decrements |
| Undo | Show only if the workflow allows reverting (Q4); otherwise hide |
| Realtime | New actions appear without reload (Frappe realtime) |

Acceptance criteria
- [ ] Only actions where the user is a permitted approver appear (Workflow Action + role check), across all four doctypes.
- [ ] Approve/Reject calls `apply_workflow`; the document's workflow state changes; comment saved on the document; requester notified (Notification Log + Raven DM).
- [ ] A user without the approver role calling `decide` gets a permission error (test).
- [ ] Keyboard: list items and buttons reachable and operable by Tab/Enter.

## 4. ITS Connect — `Connect.dc.html` → route `/its/connect`

Phase 1 decision (ADR-003): use **Raven's own UI** for chatting, configured to match this
design (channel names, layers, branding), and implement the layer logic server-side. The
prototype screen defines:

- Channel list grouped by layer, lock icon on private channels, only channels the user may see.
- Read-only notice in #announcements for users who may not post: "This channel is read-only for you. Only Leadership and HR can post announcements. Reply in #general."
- "Who can see this" panel (layer, visible to, who can post) — Phase 1: show as the channel description in Raven; custom panel only if Raven supports extension.
- Shared record card for an Issue (ticket number, title, customer, priority, coverage pill, SLA pill, "Open ticket →"); details hidden if the viewer lacks read permission.
- The demo "View as" switcher is **prototype only**.

Acceptance criteria
- [ ] Seeded channel structure from `05-roles-permissions.md` §4 exists after install.
- [ ] Membership follows HR data: changing an employee's department moves them between department channels within one minute (hook) and the hourly reconcile fixes drift.
- [ ] A non-leadership, non-HR user cannot post in #announcements (server-enforced, test).
- [ ] Approval decisions and renewal alerts arrive as messages from an "ITS Bot" user.

## 5. Ticket and agreement screens (from the action plan's "Prototype screens" mock-ups)

Not in `design/prototype/` but specified in the action plan's screen mock-ups; implement in Desk first
(form customisations), portal views after the portal shell exists.

- **Ticket (Issue) form**: `CoverageBanner` under the title — green "Covered by agreement AGR-0007 · SLA Standard 8x5 · Not billable", amber "Not covered — billable call, default SLA" or "Agreement expired — billable"; fields Customer, Serial number, Agreement (read-only, set automatically), Priority, Coverage status, Billable; SLA panel with response/resolution due and assignee.
- **Agreement (Contract) form**: amber renewal banner inside the notice period ("Renewal due: this agreement ends in N days (date)"); fields type, SLA, start/end, renewal notice days, annual value (hidden without permlevel 1: show "Hidden for your role"); covered-assets table (serial, item, site).
- **Manager dashboard (Desk workspace "Service Operations")**: number cards Open tickets, SLA breaches this month, Billable calls this month, Expiring in 60 days; "Agreements expiring soon" list; "SLA met this month" by customer; recent tickets with coverage and SLA pills.

## 6. Screens still to design (Claude Design rounds 2–3)

Do **not** invent these UIs. Build backend + Desk configuration first; portal screens wait for designs.

| Screen | Phase | Brief |
| --- | --- | --- |
| HR: directory, org chart, leave request (employee) & approval (manager), attendance today, onboarding checklist | 1 | Standard HRMS in Desk until designed |
| IT support: employee request (laptop, access), asset assignment | 1 | Issue (scope Internal IT) + Asset Movement |
| Employee self-service (mobile-first): home, leave, my requests, payslip (Phase 3) | 1 | Portal, responsive |
| Field engineer mobile: my tickets, update with photo, parts used | 1–2 | Portal, responsive |
| Admin: roles × modules matrix view, users | 1 | Read-only matrix page from DocPerm |
| Outsourcing, Procurement, Spare parts, Projects, Sales & CRM | 2 | Desk first |
| Finance (invoices with ETA status), Payroll summary | 3 | After specialist review |
