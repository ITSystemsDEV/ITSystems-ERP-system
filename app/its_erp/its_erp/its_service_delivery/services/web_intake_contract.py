"""Website → ERP intake contract: validation and mapping, with no Frappe dependency.

Mirrors the website's `packages/shared/src/erp` (API version 1) and
docs/08-website-integration.md. Kept free of `frappe` imports so it can be unit-tested with
plain `python -m unittest` and reused by any client.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

API_VERSION = 1

ISSUE_TYPE_REQUEST = "Website request"
ISSUE_TYPE_QUOTE = "Website quote"

_UUID = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
_REF = re.compile(r"^REQ-\d{4}-\d{6}$")
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

REQUIRED_TEXT = ("id", "ref", "kind", "locale", "createdAt", "fullName", "company", "email")
OPTIONAL_TEXT = (
	"jobTitle",
	"phone",
	"serviceSlug",
	"serviceLabel",
	"productSlug",
	"productLabel",
	"cityCountry",
	"message",
	"preferredContact",
	"pagePath",
	"visitorCountry",
	"authProvider",
	"source",
)

SUBJECT_MAX = 140


class ContractError(ValueError):
	"""The website sent data that does not match the contract. Never contains personal data."""


@dataclass(frozen=True)
class LeadPage:
	leads: list[dict[str, Any]]
	next_cursor: str | None
	invalid: int


def parse_page(payload: Any) -> LeadPage:
	"""Validates a `GET /api/erp/leads` response. Invalid leads are counted and dropped."""
	if not isinstance(payload, dict):
		raise ContractError("response is not an object")
	if payload.get("apiVersion") != API_VERSION:
		raise ContractError(f"unsupported apiVersion {payload.get('apiVersion')!r}")
	raw = payload.get("leads")
	if not isinstance(raw, list):
		raise ContractError("leads is not a list")
	cursor = payload.get("nextCursor")
	if cursor is not None and (not isinstance(cursor, str) or not _UUID.match(cursor)):
		raise ContractError("nextCursor is not a lead id")

	leads, invalid = [], 0
	for item in raw:
		try:
			leads.append(validate_lead(item))
		except ContractError:
			invalid += 1
	return LeadPage(leads=leads, next_cursor=cursor, invalid=invalid)


def validate_lead(item: Any) -> dict[str, Any]:
	"""Returns a normalised copy of one lead or raises ContractError (message has no personal data)."""
	if not isinstance(item, dict):
		raise ContractError("lead is not an object")
	lead: dict[str, Any] = {}
	for key in REQUIRED_TEXT:
		value = item.get(key)
		if not isinstance(value, str) or not value.strip():
			raise ContractError(f"lead field {key} is missing")
		lead[key] = value.strip()
	for key in OPTIONAL_TEXT:
		value = item.get(key)
		lead[key] = value.strip() if isinstance(value, str) and value.strip() else None

	if not _UUID.match(lead["id"]):
		raise ContractError("lead id is not a UUID")
	if not _REF.match(lead["ref"]):
		raise ContractError("lead ref has the wrong format")
	if lead["kind"] not in ("request", "quote"):
		raise ContractError("lead kind is unknown")
	if lead["locale"] not in ("en", "ar"):
		raise ContractError("lead locale is unknown")
	if not _EMAIL.match(lead["email"]) or len(lead["email"]) > 254:
		raise ContractError("lead email is invalid")
	lead["email"] = lead["email"].lower()

	quantity = item.get("quantity")
	lead["quantity"] = quantity if isinstance(quantity, int) and quantity > 0 else None
	lead["emailVerified"] = item.get("emailVerified") is True
	lead["message"] = lead["message"] or ""
	return lead


def subject_for(lead: dict[str, Any]) -> str:
	"""`{service or product} — {company}`, or `Website request — {company}`."""
	topic = lead.get("serviceLabel") or lead.get("productLabel")
	if not topic:
		topic = "Website quote" if lead["kind"] == "quote" else "Website request"
	subject = f"{topic} — {lead['company']}"
	return subject if len(subject) <= SUBJECT_MAX else subject[: SUBJECT_MAX - 1] + "…"


def description_html(lead: dict[str, Any]) -> str:
	"""The customer's message as safe HTML, followed by the request details."""
	message = html.escape(lead.get("message") or "").replace("\n", "<br>")
	rows = [
		("Reference", lead["ref"]),
		("Name", lead["fullName"]),
		("Company", lead["company"]),
		("Job title", lead.get("jobTitle")),
		("Email", lead["email"] + (" (verified)" if lead["emailVerified"] else " (not verified)")),
		("Phone", lead.get("phone")),
		("Preferred contact", lead.get("preferredContact")),
		("Service", lead.get("serviceLabel")),
		("Product", lead.get("productLabel")),
		("Quantity", str(lead["quantity"]) if lead.get("quantity") else None),
		("City / country", lead.get("cityCountry")),
		("Language", lead["locale"]),
		("Page", lead.get("pagePath")),
		("Submitted", lead["createdAt"]),
	]
	table = "".join(
		f"<tr><th>{html.escape(label)}</th><td>{html.escape(value)}</td></tr>"
		for label, value in rows
		if value
	)
	body = f"<p>{message}</p>" if message else "<p><em>No message.</em></p>"
	return f"{body}<table>{table}</table>"


def issue_type_for(lead: dict[str, Any]) -> str:
	return ISSUE_TYPE_QUOTE if lead["kind"] == "quote" else ISSUE_TYPE_REQUEST


def web_fields(lead: dict[str, Any]) -> dict[str, Any]:
	"""Values for the `its_web_*` custom fields on Issue (refreshed on every import)."""
	return {
		"its_web_lead_id": lead["id"],
		"its_web_ref": lead["ref"],
		"its_web_kind": lead["kind"],
		"its_web_service": lead.get("serviceLabel"),
		"its_web_product": lead.get("productLabel"),
		"its_web_quantity": lead.get("quantity"),
		"its_web_preferred_contact": lead.get("preferredContact"),
		"its_web_locale": lead["locale"],
		"its_web_page": lead.get("pagePath"),
		"its_web_country": lead.get("visitorCountry"),
		"its_web_submitted_at": utc_naive(lead["createdAt"]),
		"its_email_verified": 1 if lead["emailVerified"] else 0,
		"its_auth_provider": lead.get("authProvider"),
	}


def issue_values(lead: dict[str, Any]) -> dict[str, Any]:
	"""All values for a new Issue created from a website lead."""
	return {
		"subject": subject_for(lead),
		"raised_by": lead["email"],
		"issue_type": issue_type_for(lead),
		"description": description_html(lead),
		**web_fields(lead),
	}


def utc_naive(iso: str) -> str | None:
	"""`2026-12-01T10:00:00.000Z` → `2026-12-01 10:00:00` (UTC). None when unparseable."""
	try:
		value = datetime.fromisoformat(iso.replace("Z", "+00:00"))
	except ValueError:
		return None
	if value.tzinfo is not None:
		value = value.astimezone(timezone.utc).replace(tzinfo=None)
	return value.strftime("%Y-%m-%d %H:%M:%S")


def split_name(full_name: str) -> tuple[str, str | None]:
	"""First name and the rest, for the Contact record."""
	parts = full_name.split(None, 1)
	return parts[0], (parts[1] if len(parts) > 1 else None)


def backoff_minutes(consecutive_failures: int) -> int:
	"""1, 2, 4, 8, then 15 minutes between attempts after repeated failures."""
	if consecutive_failures <= 0:
		return 0
	return min(15, 2 ** (consecutive_failures - 1))
