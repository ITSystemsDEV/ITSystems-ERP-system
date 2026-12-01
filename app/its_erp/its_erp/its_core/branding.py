"""IT Systems identity in the desk (ADR-008, docs/03-design-system.md §1).

The stylesheet and images live in its_erp/public; hooks.py points Frappe at them, and
its_erp.setup.branding writes the names and logos into the site settings.
"""

import frappe

from its_erp.setup.roles import ITS_ROLES

APP_TITLE = "IT Systems"
APP_NAME = "IT Systems ERP"
LOGO = "/assets/its_erp/images/its-logo.png"
APP_ICON = "/assets/its_erp/images/its-app-icon.png"
FAVICON = "/assets/its_erp/images/its-favicon.png"

_APP_ROLES = frozenset({"System Manager", *ITS_ROLES})


def has_app_permission() -> bool:
	"""Show the IT Systems tile to staff with an ITS role, and to administrators."""
	if frappe.session.user == "Administrator":
		return True
	return not _APP_ROLES.isdisjoint(frappe.get_roles())
