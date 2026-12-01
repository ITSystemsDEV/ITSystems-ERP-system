"""Record-level rules (docs/05-roles-permissions.md §3).

BR5: a field engineer sees only the tickets assigned to them. Anyone who also holds a broader
ticket role (agent, service manager, manager, executive, System Manager) keeps their wider view.
"""

import json

import frappe

from its_erp.setup.roles import (
	ITS_DEPARTMENT_MANAGER,
	ITS_EXECUTIVE,
	ITS_FIELD_ENGINEER,
	ITS_HELPDESK_AGENT,
	ITS_SERVICE_MANAGER,
)

BROAD_TICKET_ROLES = {
	ITS_EXECUTIVE,
	ITS_DEPARTMENT_MANAGER,
	ITS_SERVICE_MANAGER,
	ITS_HELPDESK_AGENT,
	"Support Team",
	"System Manager",
}


def is_assigned_only(user: str) -> bool:
	if user == "Administrator":
		return False
	roles = set(frappe.get_roles(user))
	return ITS_FIELD_ENGINEER in roles and not (roles & BROAD_TICKET_ROLES)


def issue_query_conditions(user: str | None = None) -> str:
	user = user or frappe.session.user
	if not is_assigned_only(user):
		return ""
	return f"`tabIssue`.`_assign` like {frappe.db.escape('%' + json.dumps(user) + '%')}"


def issue_has_permission(doc, ptype: str | None = None, user: str | None = None) -> bool | None:
	user = user or frappe.session.user
	if not is_assigned_only(user):
		return None  # defer to standard DocPerms
	assigned = json.loads(doc.get("_assign") or "[]")
	return user in assigned
