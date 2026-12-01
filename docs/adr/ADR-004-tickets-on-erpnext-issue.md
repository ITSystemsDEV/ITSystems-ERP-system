# ADR-004 — Tickets stay on ERPNext Issue for Phase 1; Helpdesk app is a spike

Status: Accepted for Phase 1; revisit after the Step 0 spike

## Context
The working prototype implemented the coverage check on ERPNext **Issue**, linked to ERPNext
Customer, Serial No, Contract and Service Level Agreement. Frappe **Helpdesk** offers a better
agent UI and customer portal, but uses its own DocTypes (e.g. HD Ticket, HD Customer, its own
SLA), which would change links and the coverage logic.

## Decision
Phase 1 keeps tickets on Issue (client scope and Internal IT scope). In Step 0, run a short
spike and append the result below: can HD Ticket link to ERPNext Customer and Serial No,
host our custom fields and hooks, and use our SLA rules? What would migration cost?

## Consequences
+ Reuses working prototype code and standard ERPNext reports.
− Agent UX is Desk's Issue form until the portal ticket screen exists.

## Spike result
_To be filled in by Claude Code in Step 0._
