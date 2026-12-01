"""Idempotent setup for the website intake (ADR-007): Issue custom fields and Issue Types."""

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

from its_erp.its_service_delivery.services.web_intake_contract import ISSUE_TYPE_QUOTE, ISSUE_TYPE_REQUEST

RO = {"read_only": 1, "no_copy": 1}

ISSUE_FIELDS = [
	{
		"fieldname": "its_web_section",
		"fieldtype": "Section Break",
		"label": "Website request",
		"insert_after": "description",
		"collapsible": 1,
		"depends_on": "eval:doc.its_web_lead_id",
	},
	{
		"fieldname": "its_web_ref",
		"fieldtype": "Data",
		"label": "Website reference",
		"insert_after": "its_web_section",
		"in_standard_filter": 1,
		"search_index": 1,
		**RO,
	},
	{
		"fieldname": "its_email_verified",
		"fieldtype": "Check",
		"label": "Email verified by sign-in",
		"insert_after": "its_web_ref",
		**RO,
	},
	{
		"fieldname": "its_auth_provider",
		"fieldtype": "Data",
		"label": "Signed in with",
		"insert_after": "its_email_verified",
		"depends_on": "eval:doc.its_email_verified",
		**RO,
	},
	{
		"fieldname": "its_web_kind",
		"fieldtype": "Select",
		"label": "Request kind",
		"options": "\nrequest\nquote",
		"insert_after": "its_auth_provider",
		**RO,
	},
	{
		"fieldname": "its_web_preferred_contact",
		"fieldtype": "Data",
		"label": "Preferred contact",
		"insert_after": "its_web_kind",
		**RO,
	},
	{
		"fieldname": "its_web_submitted_at",
		"fieldtype": "Datetime",
		"label": "Submitted on website",
		"insert_after": "its_web_preferred_contact",
		**RO,
	},
	{"fieldname": "its_web_column", "fieldtype": "Column Break", "insert_after": "its_web_submitted_at"},
	{
		"fieldname": "its_web_service",
		"fieldtype": "Data",
		"label": "Service",
		"insert_after": "its_web_column",
		**RO,
	},
	{
		"fieldname": "its_web_product",
		"fieldtype": "Data",
		"label": "Product",
		"insert_after": "its_web_service",
		**RO,
	},
	{
		"fieldname": "its_web_quantity",
		"fieldtype": "Int",
		"label": "Quantity",
		"insert_after": "its_web_product",
		**RO,
	},
	{
		"fieldname": "its_web_locale",
		"fieldtype": "Data",
		"label": "Language",
		"insert_after": "its_web_quantity",
		**RO,
	},
	{
		"fieldname": "its_web_page",
		"fieldtype": "Data",
		"label": "Sent from page",
		"insert_after": "its_web_locale",
		**RO,
	},
	{
		"fieldname": "its_web_country",
		"fieldtype": "Data",
		"label": "Visitor country",
		"insert_after": "its_web_page",
		**RO,
	},
	{
		"fieldname": "its_web_lead_id",
		"fieldtype": "Data",
		"label": "Website lead ID",
		"insert_after": "its_web_country",
		"unique": 1,
		"hidden": 1,
		**RO,
	},
]


def ensure_web_intake_setup():
	create_custom_fields({"Issue": ISSUE_FIELDS}, ignore_validate=True, update=True)
	for name, description in (
		(ISSUE_TYPE_REQUEST, "Request sent from the public website"),
		(ISSUE_TYPE_QUOTE, "Quote request sent from the public website"),
	):
		if not frappe.db.exists("Issue Type", name):
			frappe.get_doc({"doctype": "Issue Type", "name": name, "description": description}).insert(
				ignore_permissions=True
			)
