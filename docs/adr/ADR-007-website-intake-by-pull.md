# ADR-007 — Website requests reach the ERP by pull, not push

Status: Proposed (2026-12-01)

## Context
Every request sent from the public website (Cloudflare Workers + D1) must become an ERP ticket with the customer's email, and say whether that email was verified by sign-in. The ERP runs on the office LAN with no inbound internet access (ADR-006). The website must keep accepting requests when the ERP or the office link is down.

## Options
1. **Website pushes a webhook to the ERP** — instant, but needs a public endpoint into the office (port forwarding or a tunnel), which widens the attack surface and fails while the office is offline.
2. **Shared queue or database both sides use** — extra service and credentials; the ERP would need direct database credentials for the website.
3. **ERP pulls from an authenticated website API and acknowledges what it imported** — outbound HTTPS only; the website remains the durable inbox.

## Decision
Option 3. The website exposes `GET /api/erp/leads` (leads not yet acknowledged, cursor-paginated, oldest first) and `POST /api/erp/leads/ack` (records the ERP ticket per lead), both protected by a bearer token (`ERP_PULL_TOKEN`, a Cloudflare secret). The ERP scheduler pulls every minute, creates or updates an ERPNext Issue keyed by the website lead ID (unique custom field), commits, then acknowledges. Contract: `docs/08-website-integration.md`.

## Consequences
+ No inbound connection to the office; outages on either side lose nothing.
+ Idempotent and at-least-once: duplicates are prevented by the unique lead ID.
+ The website team can see per lead whether the ERP has it (`erp_synced_at`, `erp_ticket_ref`).
− Up to about a minute of delay before a ticket appears (the email notification is immediate).
− A long-lived token must be guarded and rotated (90 days, and on staff changes).
