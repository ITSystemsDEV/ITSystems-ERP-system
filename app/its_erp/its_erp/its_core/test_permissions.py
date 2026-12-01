"""Roles and record-level rules (docs/05 §3). Each rule has a test proving a role is kept out."""

import frappe

from its_erp.setup.roles import ITS_FIELD_ENGINEER, ITS_HELPDESK_AGENT, ITS_ROLES

try:  # Frappe v16 test base classes
	from frappe.tests import IntegrationTestCase as BaseTestCase
except ImportError:  # older Frappe
	from frappe.tests.utils import FrappeTestCase as BaseTestCase

ENGINEER = "perm-test-engineer@demo.its"
AGENT = "perm-test-agent@demo.its"
NOBODY = "perm-test-employee@demo.its"


def make_user(email, roles):
	if not frappe.db.exists("User", email):
		user = frappe.get_doc(
			{"doctype": "User", "email": email, "first_name": email.split("@")[0], "send_welcome_email": 0}
		)
		user.insert(ignore_permissions=True)
	user = frappe.get_doc("User", email)
	user.set("roles", [])
	user.add_roles(*roles)
	return user


class TestTicketPermissions(BaseTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		# Created per test: tearDown rolls back, which would also remove users made once per class.
		make_user(ENGINEER, [ITS_FIELD_ENGINEER])
		make_user(AGENT, [ITS_HELPDESK_AGENT])
		make_user(NOBODY, ["Employee"] if frappe.db.exists("Role", "Employee") else [])
		self.mine = frappe.get_doc({"doctype": "Issue", "subject": "perm test: assigned"}).insert()
		self.other = frappe.get_doc({"doctype": "Issue", "subject": "perm test: not assigned"}).insert()
		from frappe.desk.form.assign_to import add

		add({"assign_to": [ENGINEER], "doctype": "Issue", "name": self.mine.name})

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_roles_exist(self):
		for role in ITS_ROLES:
			self.assertTrue(frappe.db.exists("Role", role), role)

	def test_field_engineer_sees_only_assigned_tickets(self):
		frappe.set_user(ENGINEER)
		visible = frappe.get_list("Issue", filters={"subject": ["like", "perm test:%"]}, pluck="name")
		self.assertIn(self.mine.name, visible)
		self.assertNotIn(self.other.name, visible)
		self.assertTrue(frappe.has_permission("Issue", "read", self.mine.name))
		self.assertFalse(frappe.has_permission("Issue", "read", self.other.name))

	def test_helpdesk_agent_sees_all_tickets(self):
		frappe.set_user(AGENT)
		visible = frappe.get_list("Issue", filters={"subject": ["like", "perm test:%"]}, pluck="name")
		self.assertIn(self.mine.name, visible)
		self.assertIn(self.other.name, visible)

	def test_employee_cannot_read_tickets(self):
		frappe.set_user(NOBODY)
		self.assertFalse(frappe.has_permission("Issue", "read", self.other.name))

	def test_engineer_cannot_open_intake_settings(self):
		frappe.set_user(ENGINEER)
		self.assertFalse(frappe.has_permission("ITS Website Connection", "read"))
