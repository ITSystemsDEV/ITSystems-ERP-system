"""Website intake: turns website requests into ERPNext Issues (ADR-007, docs/08).

Every minute the scheduler calls `scheduled_pull`. It reads pages of leads the ERP has not
acknowledged, creates or updates one Issue per lead (keyed by `its_web_lead_id`), commits, then
acknowledges the batch so the website stops returning those leads. At-least-once delivery plus
the unique lead id means no duplicates and no losses.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import frappe
from frappe.utils import add_to_date, convert_utc_to_system_timezone, get_datetime, now_datetime

from .web_intake_contract import (
	ContractError,
	backoff_minutes,
	issue_values,
	split_name,
	web_fields,
)
from .website_client import WebsiteAuthError, WebsiteClient, WebsiteError

SETTINGS = "ITS Website Connection"
LOG = "ITS Web Intake Log"
MAX_PAGES_PER_RUN = 10
ALERT_AFTER_FAILURES = 60  # ≈ one hour of one-minute attempts
ALERT_ROLES = ("System Manager", "ITS Service Manager")


@dataclass
class IntakeResult:
	fetched: int = 0
	created: int = 0
	updated: int = 0
	failed: int = 0
	invalid: int = 0
	acknowledged: int = 0
	errors: list[str] = field(default_factory=list)

	@property
	def status(self) -> str:
		if self.errors and not (self.created or self.updated):
			return "Failed"
		if self.errors or self.failed or self.invalid:
			return "Partial"
		return "Success"


# ---------------------------------------------------------------------------
# Entry points
# ---------------------------------------------------------------------------


def scheduled_pull() -> None:
	"""Scheduler job (cron every minute). Skips when disabled or backing off."""
	settings = frappe.get_single(SETTINGS)
	if not settings.enabled:
		return
	if settings.next_attempt_at and get_datetime(settings.next_attempt_at) > now_datetime():
		return
	run_pull(settings)


@frappe.whitelist(methods=["POST"])
def pull_now() -> dict[str, Any]:
	"""Button on the settings form. System Manager only."""
	frappe.only_for("System Manager")
	settings = frappe.get_single(SETTINGS)
	result = run_pull(settings, force=True)
	return {
		"status": result.status,
		"fetched": result.fetched,
		"created": result.created,
		"updated": result.updated,
		"failed": result.failed + result.invalid,
		"acknowledged": result.acknowledged,
		"errors": result.errors[:5],
	}


def run_pull(settings, client: WebsiteClient | None = None, force: bool = False) -> IntakeResult:
	"""One intake run. `client` is injectable for tests."""
	started = now_datetime()
	result = IntakeResult()
	try:
		client = client or WebsiteClient(
			settings.base_url, settings.get_password("api_token", raise_exception=False) or ""
		)
		_pull_pages(settings, client, result)
	except WebsiteAuthError as err:
		result.errors.append(str(err))
		_on_auth_failure(settings, str(err))
		_write_log(started, result)
		return result
	except (WebsiteError, ContractError, ValueError) as err:
		result.errors.append(str(err))

	_record_outcome(settings, result, started)
	if result.fetched or result.errors or force:
		_write_log(started, result)
	return result


# ---------------------------------------------------------------------------
# Pull loop
# ---------------------------------------------------------------------------


def _pull_pages(settings, client: WebsiteClient, result: IntakeResult) -> None:
	cursor: str | None = None
	page_size = min(max(int(settings.page_size or 50), 1), 100)
	for _ in range(MAX_PAGES_PER_RUN):
		page = client.fetch_page(cursor, page_size)
		result.fetched += len(page.leads) + page.invalid
		result.invalid += page.invalid

		acks: list[dict[str, str]] = []
		for lead in page.leads:
			ticket = _import_lead(lead, result)
			if ticket:
				acks.append({"id": lead["id"], "ticket": ticket})

		# Tickets are committed before the website is told, so a crash here only means the
		# same leads come back next minute and update the existing Issues.
		frappe.db.commit()
		if acks:
			result.acknowledged += int(client.acknowledge(acks).get("acknowledged", 0))

		if not page.next_cursor:
			break
		cursor = page.next_cursor


def _import_lead(lead: dict[str, Any], result: IntakeResult) -> str | None:
	"""Creates or updates the Issue for one lead. Returns its name, or None on failure."""
	frappe.db.savepoint("its_web_lead")
	try:
		name, created = upsert_issue(lead)
	except Exception as err:
		frappe.db.rollback(save_point="its_web_lead")
		result.failed += 1
		result.errors.append(f"{lead['ref']}: {type(err).__name__}")
		frappe.log_error(title=f"Website intake failed for {lead['ref']}", reference_doctype="Issue")
		return None
	if created:
		result.created += 1
	else:
		result.updated += 1
	return name


def upsert_issue(lead: dict[str, Any]) -> tuple[str, bool]:
	"""Idempotent on `its_web_lead_id`. Updates only website fields on an existing Issue, so
	status, priority and assignment set by agents are never overwritten."""
	existing = frappe.db.get_value("Issue", {"its_web_lead_id": lead["id"]}, "name")
	if existing:
		issue = frappe.get_doc("Issue", existing)
		issue.update(_localise(web_fields(lead)))
		issue.flags.ignore_permissions = True
		issue.save()
		return issue.name, False

	values = _localise(issue_values(lead))
	meta = frappe.get_meta("Issue")
	if meta.has_field("its_request_scope"):
		values["its_request_scope"] = "Client"
	if frappe.db.exists("Issue Priority", "Medium"):
		values["priority"] = "Medium"
	contact = _ensure_contact(lead)
	if contact:
		values["contact"] = contact

	issue = frappe.get_doc({"doctype": "Issue", **values})
	issue.flags.ignore_permissions = True
	issue.insert()
	return issue.name, True


def _localise(values: dict[str, Any]) -> dict[str, Any]:
	"""Frappe stores datetimes in the system time zone; the website sends UTC."""
	utc = values.get("its_web_submitted_at")
	if utc:
		values["its_web_submitted_at"] = convert_utc_to_system_timezone(get_datetime(utc)).replace(
			tzinfo=None
		)
	return values


def _ensure_contact(lead: dict[str, Any]) -> str | None:
	"""Finds the Contact by email, or creates one. Customers are linked by an agent (Q12)."""
	found = frappe.db.get_value("Contact Email", {"email_id": lead["email"]}, "parent")
	if found:
		return found
	first, last = split_name(lead["fullName"])
	contact = frappe.get_doc(
		{
			"doctype": "Contact",
			"first_name": first,
			"last_name": last,
			"company_name": lead["company"],
			"designation": lead.get("jobTitle"),
		}
	)
	contact.append("email_ids", {"email_id": lead["email"], "is_primary": 1})
	if lead.get("phone"):
		contact.append("phone_nos", {"phone": lead["phone"], "is_primary_mobile_no": 1})
	contact.flags.ignore_permissions = True
	contact.insert()
	return contact.name


# ---------------------------------------------------------------------------
# Health, backoff, alerts, logs
# ---------------------------------------------------------------------------


def _record_outcome(settings, result: IntakeResult, started) -> None:
	healthy = not result.errors or bool(result.created or result.updated)
	failures = 0 if healthy else int(settings.consecutive_failures or 0) + 1
	values: dict[str, Any] = {
		"last_attempt_at": started,
		"consecutive_failures": failures,
		"next_attempt_at": add_to_date(started, minutes=backoff_minutes(failures)) if failures else None,
		"last_error": "; ".join(result.errors)[:500] if result.errors else None,
	}
	if healthy:
		values["last_success_at"] = started
	frappe.db.set_single_value(SETTINGS, values)
	frappe.db.commit()
	if failures == ALERT_AFTER_FAILURES:
		_alert(
			"Website requests are not reaching the ERP",
			f"The last {failures} attempts failed. Latest error: {values['last_error']}",
		)


def _on_auth_failure(settings, error: str) -> None:
	"""A rejected token will not fix itself: stop pulling and tell the admins."""
	frappe.db.set_single_value(
		SETTINGS,
		{"enabled": 0, "last_attempt_at": now_datetime(), "last_error": error[:500], "next_attempt_at": None},
	)
	frappe.db.commit()
	_alert(
		"Website intake stopped: the website rejected the ERP token",
		"Check the API token in ITS Website Connection, then enable it again.",
	)


def _alert(subject: str, message: str) -> None:
	users = frappe.get_all(
		"Has Role",
		filters={"role": ["in", ALERT_ROLES], "parenttype": "User"},
		pluck="parent",
		distinct=True,
	)
	for user in users:
		if user in ("Administrator", "Guest") or not frappe.db.get_value("User", user, "enabled"):
			continue
		frappe.get_doc(
			{
				"doctype": "Notification Log",
				"for_user": user,
				"type": "Alert",
				"subject": subject,
				"email_content": message,
				"document_type": SETTINGS,
				"document_name": SETTINGS,
			}
		).insert(ignore_permissions=True)
	frappe.db.commit()


def _write_log(started, result: IntakeResult) -> None:
	frappe.get_doc(
		{
			"doctype": LOG,
			"started_at": started,
			"finished_at": now_datetime(),
			"status": result.status,
			"fetched": result.fetched,
			"created_count": result.created,
			"updated_count": result.updated,
			"failed_count": result.failed + result.invalid,
			"acknowledged": result.acknowledged,
			"error": "\n".join(result.errors)[:2000] or None,
		}
	).insert(ignore_permissions=True)
	frappe.db.commit()
