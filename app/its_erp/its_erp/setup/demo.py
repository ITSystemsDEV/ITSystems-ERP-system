"""Fictional demo data for development, tests and demos.

Run:  bench --site development.localhost execute its_erp.setup.demo.seed

Rules (CLAUDE.md):
- Fictional names only — never real people, clients, phone numbers, emails or national IDs.
- Idempotent: running it twice must not create duplicates (look up by a stable key first).
- Must work on a brand-new site where the ERPNext setup wizard was never completed: create the
  company "Demo IT Services" (Egypt, EGP), fiscal year and defaults programmatically if missing.
- Never run on production: refuse unless developer_mode is on or the site name ends in ".localhost".
"""

import frappe


def seed():
	"""Create or refresh all demo data. Extended at each build step."""
	_guard_environment()
	# Step 1: company, departments, test users and employees (docs/05-roles-permissions.md §5)
	# Step 2: customers, sites, serial numbers, agreements, tickets (docs/07 Step 2 volumes)
	# Step 5: sample leave, purchase, expense and discount requests in workflow
	# Step 6: channel memberships and a few messages per channel
	frappe.db.commit()
	print("its_erp demo seed: complete")


def _guard_environment():
	site = frappe.local.site or ""
	if not (frappe.conf.get("developer_mode") or site.endswith(".localhost")):
		frappe.throw("Demo seed is only allowed on development sites.")
