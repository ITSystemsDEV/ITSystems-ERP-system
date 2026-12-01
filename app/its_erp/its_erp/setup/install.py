"""Install-time setup for its_erp.

Everything here must be idempotent: it runs after install and after every migrate, so a fresh
site and an existing site end in the same state. Configuration belongs here or in fixtures —
never in manual clicks.
"""

import frappe

from its_erp.setup.branding import ensure_branding
from its_erp.setup.roles import ensure_roles
from its_erp.setup.web_intake import ensure_web_intake_setup


def after_install():
	"""Runs once when its_erp is installed on a site."""
	_ensure_setup()


def after_migrate():
	"""Runs after every `bench migrate`."""
	_ensure_setup()


def _ensure_setup():
	"""Create or update configuration that fixtures cannot express.

	Filled in step by step (docs/06-build-order.md), for example:
	- Step 1: departments and role defaults
	- Step 2: Item Group "Customer Hardware", Service Level Agreement "Standard 8x5" (PLACEHOLDER Q3)
	- Step 6: Raven channels from ITS Channel Rule records, the "ITS Bot" user
	"""
	ensure_roles()
	ensure_web_intake_setup()
	ensure_branding()
	frappe.logger("its_erp").info("its_erp setup check complete")
