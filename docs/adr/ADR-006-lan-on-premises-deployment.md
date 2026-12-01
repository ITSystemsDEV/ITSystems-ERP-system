# ADR-006 — On-premises LAN deployment with Docker Compose

Status: Proposed (2026-12-01)

## Context
The ERP is used only by IT Systems employees inside the office. Management wants it to run locally between employees, on free software, with personal data kept on company hardware (Egypt PDPL). The office has no reason to accept connections from the internet. The public website already runs separately on Cloudflare.

## Options
1. **Frappe Cloud / any VPS** — easy operations, but a monthly cost, data leaves the company, and the ERP becomes internet-facing.
2. **Bare-metal bench on the office server** (`bench setup production`) — no containers, but upgrades and rebuilds are manual and differ from development.
3. **Office server running the official `frappe_docker` images with Docker Compose** — same images in development, CI and production; one-command rebuild; free.

## Decision
Option 3. One Ubuntu Server 24.04 LTS machine on the office LAN (spec in `00-technical-plan.md` §4.1) runs a Compose project with the Frappe services, MariaDB, Redis, Caddy (internal-CA TLS) and a backup job. The router forwards no ports to it. Employees reach it at `https://erp.itsystems.lan`. Outbound internet is used only to pull website requests (ADR-007), send email, fetch updates and copy encrypted backups off-site.

## Consequences
+ No hosting bill; data stays on company hardware; nothing exposed to the internet.
+ The image built in CI is the one that runs in the office; rollback is redeploying the previous tag.
− The office server is a single point of failure: mitigated by RAID 1, a UPS, nightly local + off-site backups, a monthly restore test, and a four-hour rebuild runbook.
− Staff cannot use the ERP from outside the office until a VPN is added (Q11).
− Company devices must trust Caddy's internal root certificate once.
