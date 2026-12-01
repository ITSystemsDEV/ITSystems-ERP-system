"""Write the IT Systems name, logos and default app into the site settings (ADR-008).

Idempotent. A setting is only replaced while it is empty or still at a Frappe / ERPNext / HRMS
default, so a choice made later in the settings screens survives every migrate.
"""

import frappe

from its_erp.its_core.branding import APP_ICON, APP_NAME, FAVICON, LOGO

_DEFAULT_NAMES = frozenset({"", "Frappe", "Frappe Framework", "ERPNext"})
_DEFAULT_IMAGE_PREFIXES = ("/assets/frappe/", "/assets/erpnext/", "/assets/hrms/")

# (doctype, field, value, what counts as "still at the default")
BRANDING_SETTINGS = (
	("System Settings", "app_name", APP_NAME, "name"),
	("Website Settings", "app_name", APP_NAME, "name"),
	# Website Settings' logo is used on the login page and in the desk; the wordmark fits there.
	("Website Settings", "app_logo", LOGO, "image"),
	("Website Settings", "favicon", FAVICON, "image"),
	# Navbar Settings' logo is the small square on the apps screen.
	("Navbar Settings", "app_logo", APP_ICON, "image"),
	# Everyone lands on the IT Systems home after login unless a user picked another app.
	("System Settings", "default_app", "its_erp", "empty"),
)


def ensure_branding():
	for doctype, fieldname, value, kind in BRANDING_SETTINGS:
		if not frappe.get_meta(doctype).has_field(fieldname):
			continue
		current = frappe.db.get_single_value(doctype, fieldname) or ""
		if current != value and is_default(current, kind):
			frappe.db.set_single_value(doctype, fieldname, value)


def is_default(current: str, kind: str) -> bool:
	if kind == "name":
		return current in _DEFAULT_NAMES
	if kind == "image":
		return not current or current.startswith(_DEFAULT_IMAGE_PREFIXES)
	return not current
