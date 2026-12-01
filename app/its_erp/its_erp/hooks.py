app_name = "its_erp"
app_title = "ITSystems ERP"
app_publisher = "IT Systems Egypt"
app_description = "Internal ERP for IT Systems Egypt"
app_email = "erp-dev@example.com"
app_license = "Proprietary"

# ---------------------------------------------------------------------------
# Identity (ADR-008, docs/03-design-system.md). Site settings: its_erp.setup.branding
# ---------------------------------------------------------------------------
app_home = "/desk/it-systems"
app_logo_url = "/assets/its_erp/images/its-app-icon.png"

add_to_apps_screen = [
	{
		"name": app_name,
		"logo": "/assets/its_erp/images/its-app-icon.png",
		"title": "IT Systems",
		"route": app_home,
		"has_permission": "its_erp.its_core.branding.has_app_permission",
		"sequence_id": 0,
	}
]

# Plain files, not bundles: the assets volume keeps old bundle manifests across image updates,
# while /assets/its_erp links straight into the image (deploy/RUNBOOK.md, "Update").
app_include_css = ["/assets/its_erp/css/its_brand.css"]
web_include_css = ["/assets/its_erp/css/its_brand.css"]

website_context = {
	"favicon": "/assets/its_erp/images/its-favicon.png",
	"splash_image": "/assets/its_erp/images/its-app-icon.png",
}

# Installed before its_erp; install-app fails clearly if one is missing.
required_apps = ["erpnext", "hrms", "raven"]

# ---------------------------------------------------------------------------
# Install / setup
# ---------------------------------------------------------------------------
after_install = "its_erp.setup.install.after_install"
after_migrate = "its_erp.setup.install.after_migrate"

# ---------------------------------------------------------------------------
# Fixtures — exported with `bench export-fixtures --app its_erp`.
# Add entries as each build step needs them. Keep filters tight so only our records export.
# ---------------------------------------------------------------------------
fixtures = [
	# {"dt": "Custom Field", "filters": [["fieldname", "like", "its\\_%"]]},
	# {"dt": "Property Setter", "filters": [["name", "like", "%-its\\_%"]]},
	# {"dt": "Role", "filters": [["name", "like", "ITS %"]]},
	# {"dt": "Workflow", "filters": [["name", "like", "ITS %"]]},
	# {"dt": "Workspace", "filters": [["name", "in", ["Service Operations"]]]},
]

# ---------------------------------------------------------------------------
# Document events — handlers stay thin and call services (see docs/02-architecture.md §6).
# ---------------------------------------------------------------------------
doc_events = {
	# "Issue": {"validate": "its_erp.its_service_delivery.services.coverage.apply_coverage"},
	# "Contract": {"validate": "its_erp.its_service_delivery.services.agreements.validate_unique_coverage"},
	# "Employee": {"on_update": "its_erp.its_connect.services.membership.sync_employee"},
}

# ---------------------------------------------------------------------------
# Scheduled jobs
# ---------------------------------------------------------------------------
scheduler_events = {
	"cron": {
		# Website requests → Issues (ADR-007). Skips itself when disabled or backing off.
		"* * * * *": ["its_erp.its_service_delivery.services.web_intake.scheduled_pull"],
	},
	# "daily": ["its_erp.its_service_delivery.services.renewals.send_renewal_alerts"],
	# "hourly": ["its_erp.its_connect.services.membership.reconcile_all"],
}

# Log Settings clears old intake logs (days).
default_log_clearing_doctypes = {"ITS Web Intake Log": 30}

# ---------------------------------------------------------------------------
# Record-level permissions (docs/05-roles-permissions.md §3)
# ---------------------------------------------------------------------------
permission_query_conditions = {
	"Issue": "its_erp.its_core.permissions.issue_query_conditions",
}
has_permission = {
	"Issue": "its_erp.its_core.permissions.issue_has_permission",
}

# ---------------------------------------------------------------------------
# Portal SPA at /its (docs/02-architecture.md §8) — enabled in Step 3
# ---------------------------------------------------------------------------
# website_route_rules = [{"from_route": "/its/<path:app_path>", "to_route": "its"}]
