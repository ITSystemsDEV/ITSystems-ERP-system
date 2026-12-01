# Copyright (c) 2026, IT Systems Egypt

from frappe.model.document import Document


class ITSWebIntakeLog(Document):
	"""Written by the website intake service only (services/web_intake.py)."""

	@staticmethod
	def clear_old_logs(days: int = 30):
		"""Called by Log Settings (hooks.default_log_clearing_doctypes)."""
		import frappe
		from frappe.query_builder import Interval
		from frappe.query_builder.functions import Now

		table = frappe.qb.DocType("ITS Web Intake Log")
		frappe.db.delete(table, filters=(table.creation < (Now() - Interval(days=days))))
