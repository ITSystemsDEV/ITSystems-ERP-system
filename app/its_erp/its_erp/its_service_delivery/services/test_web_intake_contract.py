"""Unit tests for the intake contract and HTTP client. No Frappe needed:

    python -m unittest discover -s app/its_erp -p "test_web_intake_contract.py" -t app/its_erp

They also run under `bench run-tests --app its_erp`.
"""

import unittest

from its_erp.its_service_delivery.services.web_intake_contract import (
	ContractError,
	backoff_minutes,
	description_html,
	issue_values,
	parse_page,
	split_name,
	subject_for,
	utc_naive,
	validate_lead,
)
from its_erp.its_service_delivery.services.website_client import (
	WebsiteAuthError,
	WebsiteClient,
	WebsiteError,
	WebsiteUnavailable,
	normalise_base_url,
)

LEAD_ID = "0190f3a4-7b2c-7d1e-8f00-000000000001"


def make_lead(**overrides):
	lead = {
		"id": LEAD_ID,
		"ref": "REQ-2026-000001",
		"kind": "request",
		"source": "web",
		"locale": "en",
		"createdAt": "2026-12-01T10:00:00.000Z",
		"fullName": "Jane Q Doe",
		"company": "Acme Bank",
		"jobTitle": None,
		"email": "Jane@Example.com",
		"emailVerified": False,
		"authProvider": None,
		"phone": "+201000000000",
		"serviceSlug": "managed-services",
		"serviceLabel": "Managed services",
		"productSlug": None,
		"productLabel": None,
		"quantity": None,
		"cityCountry": None,
		"message": "Line one\n<script>alert(1)</script>",
		"preferredContact": "email",
		"pagePath": "/en/contact",
		"visitorCountry": "EG",
	}
	lead.update(overrides)
	return lead


class TestContract(unittest.TestCase):
	def test_validate_normalises(self):
		lead = validate_lead(make_lead())
		self.assertEqual(lead["email"], "jane@example.com")
		self.assertFalse(lead["emailVerified"])
		self.assertIsNone(lead["jobTitle"])

	def test_validate_rejects_bad_leads_without_leaking_data(self):
		for bad in (
			make_lead(id="nope"),
			make_lead(ref="X-1"),
			make_lead(kind="spam"),
			make_lead(locale="fr"),
			make_lead(email="not-an-email"),
			make_lead(company=""),
		):
			with self.assertRaises(ContractError) as ctx:
				validate_lead(bad)
			self.assertNotIn("jane", str(ctx.exception).lower())

	def test_parse_page_counts_invalid_leads(self):
		page = parse_page(
			{"apiVersion": 1, "leads": [make_lead(), make_lead(email="x")], "nextCursor": LEAD_ID}
		)
		self.assertEqual(len(page.leads), 1)
		self.assertEqual(page.invalid, 1)
		self.assertEqual(page.next_cursor, LEAD_ID)

	def test_parse_page_rejects_unknown_versions(self):
		with self.assertRaises(ContractError):
			parse_page({"apiVersion": 2, "leads": [], "nextCursor": None})
		with self.assertRaises(ContractError):
			parse_page({"apiVersion": 1, "leads": [], "nextCursor": "1; DROP"})

	def test_subject(self):
		self.assertEqual(subject_for(validate_lead(make_lead())), "Managed services — Acme Bank")
		quote = validate_lead(make_lead(kind="quote", serviceLabel=None, productLabel="Servers"))
		self.assertEqual(subject_for(quote), "Servers — Acme Bank")
		general = validate_lead(make_lead(serviceLabel=None))
		self.assertEqual(subject_for(general), "Website request — Acme Bank")
		long = validate_lead(make_lead(company="A" * 300))
		self.assertLessEqual(len(subject_for(long)), 140)

	def test_description_escapes_html(self):
		html = description_html(validate_lead(make_lead()))
		self.assertNotIn("<script>", html)
		self.assertIn("&lt;script&gt;", html)
		self.assertIn("Line one<br>", html)
		self.assertIn("(not verified)", html)

	def test_issue_values(self):
		values = issue_values(validate_lead(make_lead(kind="quote", quantity=3, emailVerified=True)))
		self.assertEqual(values["raised_by"], "jane@example.com")
		self.assertEqual(values["issue_type"], "Website quote")
		self.assertEqual(values["its_web_lead_id"], LEAD_ID)
		self.assertEqual(values["its_web_quantity"], 3)
		self.assertEqual(values["its_email_verified"], 1)
		self.assertEqual(values["its_web_submitted_at"], "2026-12-01 10:00:00")

	def test_helpers(self):
		self.assertEqual(split_name("Jane Q Doe"), ("Jane", "Q Doe"))
		self.assertEqual(split_name("Cher"), ("Cher", None))
		self.assertEqual([backoff_minutes(n) for n in range(7)], [0, 1, 2, 4, 8, 15, 15])
		self.assertEqual(utc_naive("2026-12-01T12:30:00+02:00"), "2026-12-01 10:30:00")
		self.assertIsNone(utc_naive("yesterday"))


class FakeResponse:
	def __init__(self, status, body=None, bad_json=False):
		self.status_code = status
		self._body = body
		self._bad = bad_json

	def json(self):
		if self._bad:
			raise ValueError("bad json")
		return self._body


class FakeSession:
	def __init__(self, *responses):
		self.responses = list(responses)
		self.calls = []

	def request(self, method, url, **kwargs):
		self.calls.append((method, url, kwargs))
		item = self.responses.pop(0)
		if isinstance(item, Exception):
			raise item
		return item


class TestClient(unittest.TestCase):
	def client(self, *responses):
		session = FakeSession(*responses)
		return WebsiteClient("https://site.test/", "secret-token", session=session), session

	def test_base_url_rules(self):
		self.assertEqual(normalise_base_url("https://site.test/"), "https://site.test")
		self.assertEqual(normalise_base_url("http://localhost:3000"), "http://localhost:3000")
		for bad in ("http://site.test", "ftp://site.test", "https://site.test/?a=1", ""):
			with self.assertRaises(ValueError):
				normalise_base_url(bad)

	def test_fetch_page_sends_token_and_cursor(self):
		client, session = self.client(
			FakeResponse(200, {"apiVersion": 1, "leads": [make_lead()], "nextCursor": None})
		)
		page = client.fetch_page(LEAD_ID, 25)
		self.assertEqual(len(page.leads), 1)
		method, url, kwargs = session.calls[0]
		self.assertEqual((method, url), ("GET", "https://site.test/api/erp/leads"))
		self.assertEqual(kwargs["params"], {"limit": 25, "after": LEAD_ID})
		self.assertEqual(kwargs["headers"]["Authorization"], "Bearer secret-token")
		self.assertFalse(kwargs["allow_redirects"])

	def test_acknowledge(self):
		client, session = self.client(FakeResponse(200, {"acknowledged": 1, "unknown": []}))
		result = client.acknowledge([{"id": LEAD_ID, "ticket": "ISS-2026-00001"}])
		self.assertEqual(result["acknowledged"], 1)
		self.assertEqual(
			session.calls[0][2]["json"], {"items": [{"id": LEAD_ID, "ticket": "ISS-2026-00001"}]}
		)
		self.assertEqual(client.acknowledge([]), {"acknowledged": 0, "unknown": []})

	def test_error_classes(self):
		for response, error in (
			(FakeResponse(401), WebsiteAuthError),
			(FakeResponse(404), WebsiteAuthError),
			(FakeResponse(429), WebsiteUnavailable),
			(FakeResponse(503), WebsiteUnavailable),
			(ConnectionError("down"), WebsiteUnavailable),
			(FakeResponse(302), WebsiteError),
			(FakeResponse(200, bad_json=True), WebsiteError),
		):
			client, _ = self.client(response)
			with self.assertRaises(error) as ctx:
				client.fetch_page(None, 10)
			self.assertNotIn("secret-token", str(ctx.exception))

	def test_requires_token(self):
		with self.assertRaises(WebsiteAuthError):
			WebsiteClient("https://site.test", "", session=FakeSession())


if __name__ == "__main__":
	unittest.main()
