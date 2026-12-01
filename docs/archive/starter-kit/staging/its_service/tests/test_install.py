import frappe
from frappe.tests import IntegrationTestCase

from its_service.setup import install


class TestInstall(IntegrationTestCase):
	def test_setup_is_idempotent(self):
		install.setup()
		second = install.setup()

		self.assertEqual(second["track_sla"], "exists")
		self.assertEqual(second["priorities"], [])
		self.assertEqual(second["holiday_list"], "exists")
		self.assertEqual(second["sla"], "exists")
		self.assertEqual(second["item_group"], "exists")
		self.assertEqual(
			frappe.db.count("Service Level Agreement", {"service_level": install.SLA_NAME}), 1
		)

	def test_sla_configuration(self):
		install.setup()
		self.assertTrue(frappe.db.get_single_value("Support Settings", "track_service_level_agreement"))

		sla = frappe.get_doc(
			"Service Level Agreement", {"document_type": "Issue", "service_level": install.SLA_NAME}
		)
		self.assertFalse(sla.default_service_level_agreement)
		self.assertEqual(sla.default_priority, "Medium")

		times = {p.priority: (p.response_time, p.resolution_time) for p in sla.priorities}
		self.assertEqual(times, install.PRIORITIES)

		days = {d.workday for d in sla.support_and_resolution}
		self.assertEqual(days, set(install.WORKDAYS))

	def test_weekly_offs(self):
		install.setup()
		offs = frappe.get_all(
			"Holiday", filters={"parent": install.HOLIDAY_LIST}, pluck="holiday_date"
		)
		self.assertTrue(offs)
		self.assertTrue(all(d.strftime("%A") in install.WEEKLY_OFF for d in offs))
