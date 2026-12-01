"""Integration tests for the website intake against a real site (bench run-tests)."""

import frappe

from its_erp.its_service_delivery.services import web_intake
from its_erp.its_service_delivery.services.test_web_intake_contract import make_lead
from its_erp.its_service_delivery.services.web_intake_contract import LeadPage, validate_lead
from its_erp.its_service_delivery.services.website_client import WebsiteAuthError, WebsiteUnavailable

try:  # Frappe v16 test base classes
	from frappe.tests import IntegrationTestCase as BaseTestCase
except ImportError:  # older Frappe
	from frappe.tests.utils import FrappeTestCase as BaseTestCase


def lead_id(n: int) -> str:
	return f"0190f3a4-7b2c-7d1e-8f00-{n:012d}"


def lead(n: int, **overrides):
	return validate_lead(
		make_lead(
			id=lead_id(n),
			ref=f"REQ-2099-{n:06d}",
			email=f"intake-test-{n}@example.com",
			**overrides,
		)
	)


class FakeClient:
	"""Serves pages of leads and records acknowledgements, like the website API."""

	def __init__(self, leads, page_size=2, fail_with=None):
		self.leads = leads
		self.page_size = page_size
		self.fail_with = fail_with
		self.acked: dict[str, str] = {}

	def fetch_page(self, after, limit):
		if self.fail_with:
			raise self.fail_with
		pending = [x for x in self.leads if x["id"] not in self.acked and (not after or x["id"] > after)]
		page = pending[: self.page_size]
		more = len(pending) > self.page_size
		return LeadPage(leads=page, next_cursor=page[-1]["id"] if more else None, invalid=0)

	def acknowledge(self, items):
		for item in items:
			self.acked[item["id"]] = item["ticket"]
		return {"acknowledged": len(items), "unknown": []}


class TestWebIntake(BaseTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		# The service commits between steps; keep everything inside the test transaction.
		self._commit = frappe.db.commit
		frappe.db.commit = lambda *args, **kwargs: None
		self.settings = frappe.get_single("ITS Website Connection")
		self.settings.db_set({"enabled": 1, "consecutive_failures": 0, "next_attempt_at": None})

	def tearDown(self):
		frappe.db.commit = self._commit
		frappe.db.rollback()

	def issues_for(self, n):
		return frappe.get_all("Issue", filters={"its_web_lead_id": lead_id(n)}, pluck="name")

	def test_creates_one_issue_per_lead_and_acknowledges(self):
		client = FakeClient([lead(1), lead(2), lead(3, kind="quote", productLabel="Servers")])
		result = web_intake.run_pull(self.settings, client=client)

		self.assertEqual((result.fetched, result.created, result.acknowledged), (3, 3, 3))
		self.assertEqual(result.status, "Success")
		name = self.issues_for(1)[0]
		issue = frappe.get_doc("Issue", name)
		self.assertEqual(issue.raised_by, "intake-test-1@example.com")
		self.assertEqual(issue.issue_type, "Website request")
		self.assertEqual(issue.its_web_ref, "REQ-2099-000001")
		self.assertEqual(issue.its_email_verified, 0)
		self.assertTrue(issue.contact)
		self.assertEqual(client.acked[lead_id(1)], name)
		self.assertEqual(frappe.db.get_value("Issue", self.issues_for(3)[0], "issue_type"), "Website quote")

	def test_is_idempotent_and_keeps_agent_changes(self):
		first = FakeClient([lead(10)])
		web_intake.run_pull(self.settings, client=first)
		name = self.issues_for(10)[0]
		frappe.db.set_value("Issue", name, "status", "Replied")

		# The website sends the same lead again (e.g. the acknowledgement was lost).
		again = web_intake.run_pull(self.settings, client=FakeClient([lead(10)]))
		self.assertEqual((again.created, again.updated), (0, 1))
		self.assertEqual(self.issues_for(10), [name])
		self.assertEqual(frappe.db.get_value("Issue", name, "status"), "Replied")

	def test_one_bad_lead_does_not_block_the_rest(self):
		original = web_intake.upsert_issue

		def flaky(item):
			if item["id"] == lead_id(21):
				raise frappe.ValidationError("boom")
			return original(item)

		web_intake.upsert_issue = flaky
		try:
			client = FakeClient([lead(20), lead(21), lead(22)])
			result = web_intake.run_pull(self.settings, client=client)
		finally:
			web_intake.upsert_issue = original
		self.assertEqual((result.created, result.failed), (2, 1))
		self.assertEqual(result.status, "Partial")
		self.assertNotIn(lead_id(21), client.acked)  # retried next run

	def test_outage_backs_off(self):
		web_intake.run_pull(self.settings, client=FakeClient([], fail_with=WebsiteUnavailable("down")))
		self.settings.reload()
		self.assertEqual(self.settings.consecutive_failures, 1)
		self.assertIsNotNone(self.settings.next_attempt_at)

	def test_rejected_token_disables_the_connection(self):
		web_intake.run_pull(self.settings, client=FakeClient([], fail_with=WebsiteAuthError("401")))
		self.settings.reload()
		self.assertEqual(self.settings.enabled, 0)
		self.assertIn("401", self.settings.last_error)

	def test_scheduled_pull_skips_when_disabled(self):
		self.settings.db_set("enabled", 0)
		before = frappe.db.count("ITS Web Intake Log")
		web_intake.scheduled_pull()
		self.assertEqual(frappe.db.count("ITS Web Intake Log"), before)
