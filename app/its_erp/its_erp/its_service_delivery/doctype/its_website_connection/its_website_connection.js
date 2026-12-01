// Copyright (c) 2026, IT Systems Egypt

frappe.ui.form.on("ITS Website Connection", {
	refresh(frm) {
		if (frm.is_dirty() || !frm.doc.base_url) return;
		frm.add_custom_button(__("Pull now"), () => {
			frappe.call({
				method: "its_erp.its_service_delivery.services.web_intake.pull_now",
				type: "POST",
				freeze: true,
				freeze_message: __("Pulling website requests…"),
				callback: ({ message: r }) => {
					if (!r) return;
					const summary = __("{0}: fetched {1}, created {2}, updated {3}, failed {4}", [
						__(r.status), r.fetched, r.created, r.updated, r.failed,
					]);
					frappe.msgprint({
						title: __("Website intake"),
						message: r.errors.length ? `${summary}<br>${r.errors.map(frappe.utils.escape_html).join("<br>")}` : summary,
						indicator: r.status === "Success" ? "green" : r.status === "Partial" ? "orange" : "red",
					});
					frm.reload_doc();
				},
			});
		});
	},
});
