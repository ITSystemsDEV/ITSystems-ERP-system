# CLAUDE.md — ITSystems ERP

Read this file fully at the start of every session. Then read the doc that matches the task:
product questions → `docs/01-product-spec.md`; structure, data, APIs → `docs/02-architecture.md`;
UI → `docs/03-design-system.md` and `docs/04-screens.md`; access → `docs/05-roles-permissions.md`;
what to build next → `docs/06-build-order.md`.

## What we are building

An internal ERP for **IT Systems Egypt** (IT infrastructure, managed services, IT outsourcing;
New Cairo). One platform for ten departments plus a layered team chat, built in approved phases
on **Frappe Framework v16 + ERPNext v16** with official Frappe apps (Frappe HR, Helpdesk, Raven)
and our own custom app. Users work in English and Arabic (right to left).

## Layout

- Bench root: `/workspace/development/frappe-bench` (run Claude Code from here)
- Dev site: `development.localhost` (developer_mode = 1)
- Third-party apps — **READ ONLY**: `apps/frappe`, `apps/erpnext`, `apps/hrms`, `apps/helpdesk`, `apps/raven`
- Our backend app: `apps/its_erp` (all server changes go here)
- Our portal frontend: `apps/its_erp/frontend` (Vue 3 + frappe-ui + Tailwind), built into `its_erp/public`
- Docs and design reference: `docs/`, `design/` at the bench root

## Hard rules

1. **Never edit third-party apps.** Extend with Custom Fields / Property Setters exported as
   fixtures, new DocTypes, `hooks.py` (doc_events, scheduler_events, permission hooks),
   whitelisted APIs. `override_doctype_class` only with written justification in an ADR.
2. **Standard first.** Before adding a DocType, field, report or workflow, check whether Frappe,
   ERPNext, HRMS, Helpdesk or Raven already provides it. State what you checked and where.
3. **Fictional data only.** Seed data uses invented company and person names. Never real names,
   phone numbers, emails, national IDs, salaries or client data. Never commit `site_config.json`.
4. **Permissions are part of every feature.** Every DocType has explicit role permissions (never
   "All" or "Guest"). Every `@frappe.whitelist()` method checks permission (`frappe.has_permission`
   or `doc.check_permission`) before reading or writing. `ignore_permissions=True` only with a
   comment explaining why it is safe. No raw SQL with string formatting — use the query builder
   or parameters.
5. **Bilingual by default.** Every user-facing string is translatable: `_()` in Python, `__()` in
   Desk JS, the frappe-ui translation helper in the portal. Layout uses logical CSS properties
   (`ms-*`, `me-*`, `ps-*`, `pe-*`, `start/end`) so RTL works without special cases.
6. **Small, reviewable steps.** One feature per change. For anything touching more than two
   files, propose a plan first and wait. Stop and ask when a requirement is ambiguous — do not
   invent business rules; use the placeholder in `docs/06-build-order.md` §5, mark it `# PLACEHOLDER Qn`, and report it.
7. **No secrets in the repo.** Credentials go in site config or environment variables.
8. **Money and people data need specialist sign-off.** Do not implement accounting entries,
   tax/e-invoicing, or payroll calculations beyond configuration without an explicit task that
   names the reviewer.

## Commands

```bash
bench --site development.localhost migrate
bench --site development.localhost clear-cache
bench export-fixtures --app its_erp
bench build --app its_erp
bench --site development.localhost run-tests --app its_erp
bench --site development.localhost execute its_erp.setup.demo.seed   # idempotent demo data
bench --site development.localhost console
cd apps/its_erp/frontend && yarn dev      # portal with hot reload, once the frontend exists (Step 3)
bash scripts/test.sh                      # tests (scripts are copied to the bench root)
bash scripts/fresh-site-check.sh          # clean install + seed + tests on a throwaway site
```
`bench start` runs in another terminal; never start a second one.

## Conventions

- Python: Frappe patterns (`frappe.get_doc`, `frappe.get_all` with `fields`, `frappe.throw(_("…"))`).
  Business logic in `its_erp/<module_folder>/services/*.py` (e.g. `its_erp/its_service_delivery/services/coverage.py`); controllers and hooks stay thin.
- DocTypes: Title Case; prefix `ITS ` only where a name could clash with core.
- APIs for the portal live in `its_erp/api/<area>.py`, return plain dicts, and are covered by tests.
- Frontend: Vue 3 `<script setup>`, frappe-ui components first, design tokens from
  `docs/03-design-system.md` (Tailwind theme), no hard-coded colours in components.
- Tests: backend tests next to the code (`test_*.py`, Frappe's v16 test base classes — check the
  installed source for the current names); portal unit tests with Vitest; key flows with Playwright.
- Commits: `feat:`, `fix:`, `test:`, `docs:`, `chore:` — one logical change each, inside `apps/its_erp`.

## Definition of done (every task)

- Migrates on a fresh site: `bench new-site` + install apps + `its_erp` + seed works without manual steps.
- Tests pass; new logic has tests, including at least one permission test (a role that must NOT access it).
- Works in the browser as each relevant role, in English and Arabic.
- Fixtures exported; docs updated if behaviour or design changed.
- Summary to the user: what changed, how to try it, known limitations, follow-ups.
