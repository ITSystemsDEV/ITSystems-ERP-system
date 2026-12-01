# 07 — Claude Code prompts

Run Claude Code from the bench root (`/workspace/development/frappe-bench`) after the three setup
scripts. Two ways to work:

- **Option A — master prompt.** One prompt that builds Phase 1 step by step, testing and
  committing as it goes, and stops only for real blockers. Fastest.
- **Option B — step prompts.** One prompt per step with your review in between. Most control.

Tip: use plan mode (Shift+Tab) when Claude Code proposes a plan, and "accept edits" mode while it
executes an approved plan. Keep `bench start` running in another terminal.

---

## Option A — Master prompt

```
You are the senior engineer building the ITSystems ERP. Read CLAUDE.md, README.md, every file in
docs/ and docs/adr/, and design/prototype/README.md plus the four design/prototype/*.dc.html files.

Goal: deliver Phase 1 exactly as specified in docs/06-build-order.md §2, steps 0 to 8, in order.

How to work:
1. Before writing code, give me a short plan for the whole build: per step, the files you will
   create or change and how you will verify it. Also report installed app versions (bench
   version), whether apps/its_service exists, and any conflict between the docs and Frappe v16.
   Wait for my approval of this plan.
2. Then execute step by step. For each step:
   a. Check the standard Frappe/ERPNext/HRMS/Raven feature first and say what you found.
   b. Implement in apps/its_erp only. Never edit other apps.
   c. Write tests, including at least one negative permission test.
   d. Run: bench --site development.localhost migrate, bench export-fixtures --app its_erp,
      and scripts/test.sh. Fix failures before moving on.
   e. Commit inside apps/its_erp with a conventional message.
   f. Append a section to docs/PROGRESS.md: what was built, how to try it in the browser
      (which test user, which screen), placeholders used, follow-ups.
3. Open questions: use the placeholders in docs/06-build-order.md §5, mark them
   "# PLACEHOLDER Qn" in code, and continue. Stop and ask me only if a step cannot be done
   safely with a placeholder.
4. After step 2 and after step 8, run scripts/fresh-site-check.sh and fix anything it finds.
5. Do not build Phase 2 or Phase 3 modules. Do not implement accounting, tax or payroll logic.
6. When finished: give me a final summary, the demo script (which user, which screens, in what
   order), and the list of placeholders that need real answers.
```

---

## Option B — Step prompts

### Step 0 — Onboard and foundation [plan]
```
Read CLAUDE.md, README.md, all of docs/ and docs/adr/, and design/prototype/. Report: installed
apps and versions; whether apps/its_service exists and what it holds; whether every standard
DocType we rely on exists in v16 (Contract, Issue, Service Level Agreement, Serial No, Workflow
Action, Employee, Leave Application, Material Request, Expense Claim, Quotation, Raven Channel,
Raven Channel Member) with the fields we use; conflicts between docs and v16. Then plan Step 0
(docs/06-build-order.md): CI workflow, migrating its_service into
its_erp/its_service_delivery per ADR-005, and the Helpdesk spike for ADR-004. Wait for approval,
then execute, run scripts/fresh-site-check.sh, and fill in docs/06-build-order.md §4.
```

### Step 1 — Roles, permissions, seed [plan]
```
Implement Step 1 from docs/05-roles-permissions.md: roles (§1), DocPerms for Contract, Issue and
ITS Agreement Asset per the matrix (§2), record rules (§3), departments and fictional test users
(§5) in the idempotent seed its_erp.setup.demo.seed. Add a permission test helper and one negative
test per role. Export fixtures.
```

### Step 2 — Service delivery [plan]
```
Implement user stories E2-1 to E2-4 (docs/06-build-order.md §3) and the Desk behaviour in
docs/04-screens.md §5 (coverage banner on Issue; renewal banner and hidden value on Contract).
First read how ERPNext v16 applies SLA to Issue and tell me what you found. Test all six coverage
cases and the renewal job with frozen time. Then build the "Service Operations" workspace and the
two script reports, and extend the seed with fictional data (8 customers, 40 serials, 10
agreements incl. 2 expiring and 1 expired, 60 tickets) so every number card is meaningful.
```

### Step 3 — Portal shell [plan]
```
Scaffold the ITS Portal (docs/02-architecture.md §8) in apps/its_erp/frontend with frappe-ui,
served at /its. First read how Frappe's helpdesk or crm app wires its Vue frontend in v16 (hooks,
www, build) and follow the same pattern. Implement the Tailwind theme from
docs/03-design-system.md §10, AppHeader and SideNav, its_erp.api.me.get_context, role-based nav
per docs/05-roles-permissions.md §2, and English/Arabic with RTL. Match
design/prototype/Home.dc.html. Add a Playwright smoke test that logs in as two roles and checks
the nav.
```

### Step 4 — Home dashboard
```
Implement the Home dashboard (docs/04-screens.md §2): its_erp.api.home.get_dashboard using the KPI
table (counts must respect permissions), KPI cards linking to their lists, and the three panels.
Tests: each role gets its KPI set; one KPI count equals its list count.
```

### Step 5 — Approvals [plan]
```
Implement Step 5: workflows as fixtures for Leave Application, Material Request (purchase),
Expense Claim and Quotation discount (limits from docs/06-build-order.md §5 Q5 as placeholders),
the approvals API (docs/02-architecture.md §7) on Workflow Action, the per-doctype "check" line,
and the inbox screen matching design/prototype/Approvals.dc.html, with realtime updates, requester
notification and permission tests for decide().
```

### Step 6 — ITS Connect [plan]
```
Implement Step 6 per ADR-003 and docs/05-roles-permissions.md §4: Raven branding, the ITS Channel
Rule DocType, membership sync on Employee changes plus hourly reconcile, posting restriction for
#announcements (check Raven's native options first), an "ITS Bot" user for approval and renewal
notifications, and permission-aware record cards for Issue. Use
design/prototype/Connect.dc.html for structure and copy.
```

### Step 7 — HR core and IT support
```
Implement Step 7: configure Frappe HR for the fictional company (leave types, holiday list with a
Sunday–Thursday work week, leave approvers per department), internal IT requests as Issue with
its_request_scope = Internal IT, and company asset assignment with ERPNext Assets. Configuration
goes in fixtures or the idempotent setup, not manual clicks.
```

### Step 8 — Hardening and review
```
Review everything as a senior reviewer: permissions on every whitelisted method,
ignore_permissions usage, SQL injection, N+1 queries, missing translations, RTL issues, missing
negative permission tests, fixtures completeness, drift from docs/. Fix high-severity findings.
Run scripts/fresh-site-check.sh. Write docs/USER-GUIDE.md (short, per role) and docs/DEMO.md
(15-minute demo script).
```

### Working tips
- Paste errors and what you saw in the browser; don't restart from scratch.
- Never paste real company data, passwords or client names into prompts.
- If a doc is wrong, have Claude Code propose the doc change first, then the code.
