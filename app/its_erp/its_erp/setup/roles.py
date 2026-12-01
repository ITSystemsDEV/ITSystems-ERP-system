"""Idempotent role setup (docs/05-roles-permissions.md §1–§3, build Step 1).

Custom roles fill the gaps between our business roles and the standard Frappe / ERPNext / HRMS
roles. DocPerms are added as Custom DocPerm records so standard DocTypes stay untouched.
"""

import frappe
from frappe.permissions import add_permission, update_permission_property

ITS_EXECUTIVE = "ITS Executive"
ITS_DEPARTMENT_MANAGER = "ITS Department Manager"
ITS_SERVICE_MANAGER = "ITS Service Manager"
ITS_HELPDESK_AGENT = "ITS Helpdesk Agent"
ITS_FIELD_ENGINEER = "ITS Field Engineer"

ITS_ROLES = (
	ITS_EXECUTIVE,
	ITS_DEPARTMENT_MANAGER,
	ITS_SERVICE_MANAGER,
	ITS_HELPDESK_AGENT,
	ITS_FIELD_ENGINEER,
)

# docs/05 §2 "Service delivery — tickets": F full · E create & edit · R read · O own (assigned)
ISSUE_PERMISSIONS = {
	ITS_EXECUTIVE: ("read", "report", "export", "print"),
	ITS_DEPARTMENT_MANAGER: ("read", "report", "print"),
	ITS_SERVICE_MANAGER: ("read", "write", "create", "delete", "report", "export", "print", "email", "share"),
	ITS_HELPDESK_AGENT: ("read", "write", "create", "report", "print", "email"),
	# Field engineers: only tickets assigned to them (its_core.permissions, BR5)
	ITS_FIELD_ENGINEER: ("read", "write", "print", "email"),
}

# Settings and logs of the website intake (docs/08 §4)
INTAKE_PERMISSIONS = {
	"ITS Website Connection": {ITS_SERVICE_MANAGER: ("read", "write")},
	"ITS Web Intake Log": {ITS_SERVICE_MANAGER: ("read", "report")},
}


def ensure_roles():
	for name in ITS_ROLES:
		if not frappe.db.exists("Role", name):
			frappe.get_doc({"doctype": "Role", "role_name": name, "desk_access": 1}).insert(
				ignore_permissions=True
			)
	_grant("Issue", ISSUE_PERMISSIONS)
	for doctype, grants in INTAKE_PERMISSIONS.items():
		if frappe.db.exists("DocType", doctype):
			_grant(doctype, grants)


def _grant(doctype: str, grants: dict[str, tuple[str, ...]]):
	for role, ptypes in grants.items():
		add_permission(doctype, role, 0)
		for ptype in ptypes:
			update_permission_property(doctype, role, 0, ptype, 1, validate=False)
