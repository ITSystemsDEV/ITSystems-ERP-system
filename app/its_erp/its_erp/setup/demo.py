"""Fictional demo data for development, tests and demos.

Run:  bench --site erp.localhost execute its_erp.setup.demo.seed

Rules (CLAUDE.md):
- Fictional names only — never real people, clients, phone numbers, emails or national IDs.
- Idempotent: running it twice must not create duplicates (look up by a stable key first).
- Never run on production: refuse unless developer_mode is on or the site name ends in ".localhost".

Passwords: new demo users get the password from site config `its_demo_password` if set,
otherwise one random password that is printed once in the terminal. Existing users keep theirs.
"""

import frappe
from frappe.desk.form.assign_to import add as assign_to

from its_erp.setup.roles import (
	ITS_DEPARTMENT_MANAGER,
	ITS_EXECUTIVE,
	ITS_FIELD_ENGINEER,
	ITS_HELPDESK_AGENT,
	ITS_SERVICE_MANAGER,
)

# docs/05-roles-permissions.md §5. Standard roles are granted only if installed.
DEMO_USERS = (
	("hany.mostafa@demo.its", "Hany", "Mostafa", "CEO", (ITS_EXECUTIVE,)),
	(
		"nour.samir@demo.its",
		"Nour",
		"Samir",
		"Service manager",
		(ITS_SERVICE_MANAGER, "Support Team", "Maintenance Manager"),
	),
	("omar.hassan@demo.its", "Omar", "Hassan", "Helpdesk agent", (ITS_HELPDESK_AGENT, "Support Team")),
	("mona.adel@demo.its", "Mona", "Adel", "Field engineer", (ITS_FIELD_ENGINEER,)),
	("rania.fouad@demo.its", "Rania", "Fouad", "HR officer", ("HR User", "HR Manager")),
	("laila.gamal@demo.its", "Laila", "Gamal", "Finance accountant", ("Accounts User",)),
	("ahmed.lotfy@demo.its", "Ahmed", "Lotfy", "Employee", ("Employee", "Employee Self Service")),
	(
		"salma.tarek@demo.its",
		"Salma",
		"Tarek",
		"Department manager",
		(ITS_DEPARTMENT_MANAGER, "Leave Approver", "Expense Approver"),
	),
)

# Fictional tickets so every role has something to look at. Keyed by subject.
DEMO_ISSUES = (
	("[Demo] Core switch fan noise — Delta Clinics", "it.admin@deltaclinics.example", "mona.adel@demo.its"),
	(
		"[Demo] Backup job failing on file server — Nile Freight Co.",
		"ops@nilefreight.example",
		"omar.hassan@demo.its",
	),
	("[Demo] New printer on floor 3 — Sinai Resorts Group", "helpdesk@sinairesorts.example", None),
)


def seed(password: str | None = None):
	"""Create or refresh demo users and tickets. Extended at each build step."""
	_guard_environment()
	password = password or frappe.conf.get("its_demo_password")
	generated = None
	if not password:
		password = generated = frappe.generate_hash(length=14)

	created = [row[0] for row in DEMO_USERS if _ensure_user(*row, password=password)]
	for subject, raised_by, assignee in DEMO_ISSUES:
		_ensure_issue(subject, raised_by, assignee)
	frappe.db.commit()

	print("its_erp demo seed: complete")
	for email, _first, _last, label, _roles in DEMO_USERS:
		print(f"  {label:<20} {email}")
	if created and generated:
		print(f"\n  Password for the {len(created)} new demo users: {generated}")
		print("  (shown once; set its_demo_password in site_config.json to choose your own)")


def _ensure_user(email, first, last, label, roles, password) -> bool:
	"""Creates the user if missing and adds any missing roles. Returns True when created."""
	existing = frappe.db.exists("User", email)
	user = frappe.get_doc("User", email) if existing else frappe.new_doc("User")
	if not existing:
		user.update(
			{
				"email": email,
				"first_name": first,
				"last_name": last,
				"bio": f"Demo {label}",
				"user_type": "System User",
				"send_welcome_email": 0,
				"new_password": password,
			}
		)
	have = {r.role for r in user.roles}
	for role in roles:
		if role not in have and frappe.db.exists("Role", role):
			user.append("roles", {"role": role})
	user.flags.ignore_permissions = True
	user.flags.ignore_password_policy = True
	if existing:
		user.save()
	else:
		user.insert()
	return not existing


def _ensure_issue(subject, raised_by, assignee):
	name = frappe.db.get_value("Issue", {"subject": subject}, "name")
	if not name:
		issue = frappe.get_doc({"doctype": "Issue", "subject": subject, "raised_by": raised_by})
		issue.insert(ignore_permissions=True)
		name = issue.name
	if assignee and frappe.db.exists("User", assignee):
		assigned = frappe.parse_json(frappe.db.get_value("Issue", name, "_assign") or "[]")
		if assignee not in assigned:
			assign_to({"assign_to": [assignee], "doctype": "Issue", "name": name})


def _guard_environment():
	site = frappe.local.site or ""
	if not (frappe.conf.get("developer_mode") or site.endswith(".localhost")):
		frappe.throw("Demo seed is only allowed on development sites.")
