"""Smoke tests proving the app is installed correctly. Real feature tests live next to their code."""

import frappe

try:  # Frappe v16 test base classes
	from frappe.tests import IntegrationTestCase as BaseTestCase
except ImportError:  # older Frappe
	from frappe.tests.utils import FrappeTestCase as BaseTestCase


class TestInstall(BaseTestCase):
	def test_app_installed(self):
		self.assertIn("its_erp", frappe.get_installed_apps())

	def test_required_apps_installed(self):
		installed = frappe.get_installed_apps()
		for app in ("erpnext", "hrms", "raven"):
			self.assertIn(app, installed, f"{app} must be installed before its_erp")

	def test_module_defs_exist(self):
		for module in (
			"ITS Core",
			"ITS Service Delivery",
			"ITS Approvals",
			"ITS Connect",
			"ITS People",
			"ITS Portal",
		):
			self.assertTrue(frappe.db.exists("Module Def", module), f"Module Def {module} missing")
