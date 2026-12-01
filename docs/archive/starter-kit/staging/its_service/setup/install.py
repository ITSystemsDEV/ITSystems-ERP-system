"""Idempotent setup of the standard ERPNext masters the prototype relies on.

Runs from `after_install` and can be re-run at any time:
    bench --site development.localhost execute its_service.setup.install.setup

Every step is create-if-missing; existing records are never overwritten.
"""

from datetime import date, timedelta

import frappe
from frappe import _
from frappe.utils import getdate, nowdate
from frappe.utils.nestedset import get_root_of

SLA_NAME = "Standard 8x5"
HOLIDAY_LIST = "ITS Egypt Working Week"
ITEM_GROUP = "Customer Hardware"
TIME_ZONE = "Africa/Cairo"

HOUR = 60 * 60
# priority: (response, resolution) in working seconds; 1 working day = 8 h
PRIORITIES = {
	"High": (4 * HOUR, 8 * HOUR),
	"Medium": (8 * HOUR, 24 * HOUR),
	"Low": (8 * HOUR, 40 * HOUR),
}
DEFAULT_PRIORITY = "Medium"
WORKDAYS = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday")
WEEKLY_OFF = ("Friday", "Saturday")


def after_install():
	setup()


def setup():
	result = {
		"track_sla": enable_sla_tracking(),
		"priorities": ensure_issue_priorities(),
		"holiday_list": ensure_holiday_list(),
		"sla": ensure_sla(),
		"item_group": ensure_item_group(),
	}
	time_zone = frappe.db.get_single_value("System Settings", "time_zone")
	if time_zone != TIME_ZONE:
		result["warning"] = _("System time zone is {0}; SLA times assume {1}.").format(time_zone, TIME_ZONE)
	return result


def enable_sla_tracking():
	settings = frappe.get_single("Support Settings")
	if settings.track_service_level_agreement:
		return "exists"
	settings.track_service_level_agreement = 1
	settings.save()
	return "created"


def ensure_issue_priorities():
	created = []
	for priority in PRIORITIES:
		if not frappe.db.exists("Issue Priority", priority):
			frappe.get_doc({"doctype": "Issue Priority", "name": priority}).insert()
			created.append(priority)
	return created


def ensure_holiday_list():
	if frappe.db.exists("Holiday List", HOLIDAY_LIST):
		return "exists"

	year = getdate(nowdate()).year
	from_date, to_date = date(year, 1, 1), date(year + 1, 12, 31)
	holidays = []
	day = from_date
	while day <= to_date:
		weekday = day.strftime("%A")
		if weekday in WEEKLY_OFF:
			holidays.append({"holiday_date": day, "description": _(weekday), "weekly_off": 1})
		day += timedelta(days=1)

	frappe.get_doc(
		{
			"doctype": "Holiday List",
			"holiday_list_name": HOLIDAY_LIST,
			"from_date": from_date,
			"to_date": to_date,
			"holidays": holidays,
		}
	).insert()
	return "created"


def ensure_sla():
	if frappe.db.exists("Service Level Agreement", {"document_type": "Issue", "service_level": SLA_NAME}):
		return "exists"

	frappe.get_doc(
		{
			"doctype": "Service Level Agreement",
			"service_level": SLA_NAME,
			"document_type": "Issue",
			"enabled": 1,
			# Not default: only issues covered by an agreement get an SLA (design.md §5)
			"default_service_level_agreement": 0,
			"apply_sla_for_resolution": 1,
			"holiday_list": HOLIDAY_LIST,
			"priorities": [
				{
					"priority": priority,
					"response_time": response,
					"resolution_time": resolution,
					"default_priority": int(priority == DEFAULT_PRIORITY),
				}
				for priority, (response, resolution) in PRIORITIES.items()
			],
			"support_and_resolution": [
				{"workday": day, "start_time": "09:00:00", "end_time": "17:00:00"} for day in WORKDAYS
			],
			"sla_fulfilled_on": [{"status": "Resolved"}, {"status": "Closed"}],
			"pause_sla_on": [{"status": "On Hold"}],
		}
	).insert()
	return "created"


def ensure_item_group():
	if frappe.db.exists("Item Group", ITEM_GROUP):
		return "exists"
	# Serial tracking is per Item (has_serial_no); Item Group has no such flag.
	frappe.get_doc(
		{
			"doctype": "Item Group",
			"item_group_name": ITEM_GROUP,
			"parent_item_group": get_root_of("Item Group"),
			"is_group": 0,
		}
	).insert()
	return "created"
