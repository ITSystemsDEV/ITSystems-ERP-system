# Copyright (c) 2026, IT Systems Egypt

import frappe
from frappe import _
from frappe.model.document import Document

from its_erp.its_service_delivery.services.website_client import normalise_base_url


class ITSWebsiteConnection(Document):
	def validate(self):
		if self.base_url:
			try:
				self.base_url = normalise_base_url(self.base_url)
			except ValueError as err:
				frappe.throw(_(str(err)))
		if self.page_size and not 1 <= int(self.page_size) <= 100:
			frappe.throw(_("Leads per request must be between 1 and 100"))
		if self.has_value_changed("enabled") and self.enabled:
			# A fresh start after an admin fixed the token or the URL.
			self.consecutive_failures = 0
			self.next_attempt_at = None
