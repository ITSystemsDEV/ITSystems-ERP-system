# CLAUDE.md — ITS Service ERP prototype

## What this project is
A **prototype** on ERPNext v16 (Frappe Framework v16) for IT Systems Egypt, an IT infrastructure,
managed-services and outsourcing company. It demonstrates one workflow:
service agreements → covered customer assets → support issues with SLA → renewal alerts.
It will be shown to management to decide MVP scope. It is not production.

## Layout
- Bench root: `/workspace/development/frappe-bench` (run Claude Code from here)
- Site: `development.localhost` (developer_mode = 1)
- Core apps (READ ONLY): `apps/frappe`, `apps/erpnext`
- Our app (all changes go here): `apps/its_service`
- Design: `docs/design.md`. Read it before any change.

## Hard rules
1. **Never edit `apps/frappe` or `apps/erpnext`.** Extend through `its_service`:
   Custom Fields / Property Setters exported as fixtures, new DocTypes, `hooks.py` doc_events,
   scheduler events, overrides only if unavoidable (explain why first).
2. **Standard first.** Before creating a DocType or field, check whether ERPNext already has it
   (e.g. Customer, Contract, Serial No, Issue, Service Level Agreement, Maintenance Visit).
   State what you checked.
3. **Synthetic data only.** Fake Egyptian-style company and person names; no real people,
   phone numbers, emails or national IDs.
4. **Small steps.** One feature per change; propose a plan first for anything touching more than
   two files; stop and ask when requirements are ambiguous.
5. **Permissions are part of every feature.** Every new DocType gets explicit role permissions;
   never grant to "All" or "Guest". Server code must not use `ignore_permissions=True`
   unless justified in a comment.
6. **No secrets in the repo.** Use site config for credentials.
7. Bilingual readiness: user-facing strings wrapped with `_()` / `__()` for Arabic translation.

## Commands
```bash
bench --site development.localhost migrate          # after DocType / fixture changes
bench --site development.localhost clear-cache
bench export-fixtures --app its_service
bench build --app its_service                      # after JS/CSS changes
bench --site development.localhost run-tests --app its_service
bench --site development.localhost console          # Python REPL with frappe loaded
```
`bench start` is running in another terminal; do not start a second one.

## Conventions
- Python: follow Frappe patterns (`frappe.get_doc`, `frappe.db.get_value`, `frappe.throw(_("..."))`).
- DocType names in Title Case with "ITS " prefix only when it could clash with core
  (e.g. `ITS Agreement Asset`).
- Business logic in `its_service/service/*.py`, hooked via `hooks.py`; keep controllers thin.
- Every feature: at least one test in `its_service/tests/` or the DocType's `test_*.py`.
- Commit messages: `feat: …`, `fix: …`, `test: …`, `docs: …`. Commit inside `apps/its_service`.

## Definition of done for each step
- Migrates cleanly; tests pass; works in the browser as the relevant role.
- Fixtures exported if fields/permissions changed.
- `docs/design.md` updated if the design changed.
- Short summary: what changed, how to try it, known limitations.
