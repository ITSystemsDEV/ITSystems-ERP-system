# Claude Code prompts — paste one at a time

Run Claude Code from `/workspace/development/frappe-bench`. Wait for each step to finish,
check it in the browser, commit, then move on. For prompts marked **[plan]**, switch to plan
mode first (Shift+Tab) and approve the plan only after reading it.

---

## Prompt 0 — Orient (no changes)
```
Read CLAUDE.md and docs/design.md. Then, without changing anything:
1. Confirm frappe and erpnext versions (bench version) and that the site development.localhost works.
2. Check the frappe_docker / bench docs or the installed source for any setup command in README.md that is wrong for this version, and tell me.
3. Look in apps/erpnext and confirm which standard DocTypes from design.md section 2 exist, and list
   the relevant fields on Serial No, Contract, Issue and Service Level Agreement.
4. Tell me anything in design.md that conflicts with what ERPNext v16 already does.
Reply with a short report. Do not edit files.
```

## Prompt 1 — Configure masters and agree the design [plan]
```
Based on your report, propose updates to docs/design.md (keep it short). Then configure the
standard parts only: enable Service Level Agreements for Issue, create one demo SLA
("Standard 8x5": High 4h response / 1 day resolution, Medium 8h / 3 days, Low 1 day / 5 days,
Sun–Thu 09:00–17:00 Africa/Cairo), and create a serialized Item group "Customer Hardware".
Do it through an idempotent setup function in its_service (its_service/setup/install.py, called
from after_install and runnable from bench execute) — not by hand in the UI. No custom fields yet.
```

## Prompt 2 — Agreement fields and covered assets [plan]
```
Implement design.md 3.1 and 3.2: the custom fields on Contract and the child DocType
ITS Agreement Asset. Use fixtures for Custom Fields and put its_annual_value at permlevel 1.
Add the validation that one serial number cannot be in two overlapping active agreements
(its_service/service/agreements.py, hooked in hooks.py). Write tests for the overlap rule.
Migrate, export fixtures, run tests, then tell me how to try it in the browser.
```

## Prompt 3 — Coverage check on Issue [plan]
```
Implement design.md 3.3 and 3.4 (Issue fields + coverage logic in its_service/service/coverage.py).
Cases to handle and test: covered and active; serial not in any agreement; agreement expired;
serial belongs to a different customer; two matching agreements; no serial entered.
When covered, apply the agreement's SLA to the Issue using ERPNext's standard SLA mechanism —
read how ERPNext sets SLA on Issue before writing code and tell me what you found.
```

## Prompt 4 — Review step
```
Review everything in apps/its_service so far as a senior Frappe developer and a security reviewer:
permissions, ignore_permissions usage, SQL injection risks, N+1 queries, missing translations,
missing tests, anything that edits core. List problems by severity, then fix the high ones only.
```

## Prompt 5 — Renewal alerts [plan]
```
Implement the daily renewal reminder from design.md 3.4: notify users with role Service Manager
for agreements ending within its_renewal_notice_days, once per agreement (track that it was sent,
e.g. a hidden custom field or a log), using Frappe's Notification Log / email queue.
Add a test with frozen dates. Show me how to trigger it manually with bench execute.
```

## Prompt 6 — Roles and permissions [plan]
```
Implement design.md 3.5. Create roles Helpdesk Agent and Service Engineer via fixtures, set
DocType permissions (and permlevel 1 for its_annual_value), and a user permission or query
condition so Service Engineers only see issues assigned to them. Create one fake test user per
role in the setup function. Write tests that each role cannot do what it should not.
Then give me a checklist to verify by logging in as each user.
```

## Prompt 7 — Reports, dashboard and demo data [plan]
```
Implement design.md 3.6 and 3.7: the two script reports, number cards and a workspace
"Service Operations" that shows them, plus the idempotent demo seed script with fictional data
only. Run the seed and confirm the reports show sensible numbers.
```

## Prompt 8 — Test pass
```
Run the full its_service test suite, fix failures, and add tests for any logic without one.
Then report test count and anything not tested.
```

## Prompt 9 — Security and quality review
```
Do a final review against the checklist in CLAUDE.md and OWASP basics: permissions per role,
guest access, whitelisted methods (@frappe.whitelist) and their permission checks, fixtures
completeness (would a fresh site install reproduce everything?). Prove the last point by creating
a second site, installing erpnext + its_service, running the seed, and checking the reports.
```

## Prompt 10 — Demo pack
```
Write docs/demo-script.md: a 15-minute walkthrough for management (which user to log in as,
which screens, what to say at each step), plus docs/prototype-findings.md: what was standard,
what needed custom code (with line counts), gaps and open questions for discovery, and effort
spent. Keep both short and factual.
```

---

### Tips
- If Claude Code gets something wrong, say what you saw and paste the error; don't start over.
- `/clear` between big steps keeps context focused; CLAUDE.md is reloaded automatically.
- Never paste real customer data, passwords or company secrets into prompts.
