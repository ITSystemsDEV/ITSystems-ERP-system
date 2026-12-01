# ITSystems ERP — Technical Plan

| | |
| --- | --- |
| **Status** | Proposed for approval |
| **Date** | 2026-12-01 |
| **Scope** | Phase 1 of the internal ERP, its office-network (LAN) deployment, and its connection to the public website |
| **Builds on** | `docs/01`–`07` and ADR-001…005 (the engineering handoff pack). This plan adds what the pack left open; where they differ, this plan and ADR-006…008 win |

---

## 1. Summary

The ERP is a **Frappe v16 / ERPNext v16 modular monolith** (with Frappe HR and Raven) that runs on **one server inside the IT Systems office**, reachable only from the company network. Every request sent from the public website becomes an **ERP ticket** within about a minute, pulled by the ERP over HTTPS, so nothing in the office is ever exposed to the internet. The everyday UI is the **ITS Portal** (Vue 3 + frappe-ui), styled with the **same brand identity as the website**, adapted for a light, dense work tool.

| Decision | Choice | Record |
| --- | --- | --- |
| Platform | Frappe Framework v16 + ERPNext v16 + Frappe HR + Raven; one custom app `its_erp` | ADR-001, ADR-005 |
| UI | ITS Portal (Vue 3, frappe-ui, Tailwind) for employees; Frappe Desk for admins and power users | ADR-002 |
| Team chat | Raven, with layer rules in `its_erp` | ADR-003 |
| Tickets | ERPNext Issue | ADR-004 |
| **Hosting** | **On-premises Linux server on the office LAN, Docker Compose (official `frappe_docker` images + our app), no inbound internet** | **ADR-006** |
| **Website → ERP** | **ERP pulls new website requests from an authenticated website API every minute, then acknowledges them** | **ADR-007** |
| **Visual identity** | **Website identity (logo, Manrope/Cairo, navy + teal), light-first for daily work, token architecture from the `ai-design-skills` rules** | **ADR-008** |
| Cost | Open-source software only; the only spend is the office server hardware (or an existing machine) | — |

---

## 2. Context and constraints

| Constraint | Consequence for the design |
| --- | --- |
| Internal system for IT Systems employees only | No public endpoint; LAN-only access; Frappe login with two-factor for admin, HR and finance |
| Must work locally between employees | Self-hosted on an office server; works even when the internet link is down (except website intake and outbound email) |
| Website is already live on Cloudflare's free plan and stores requests in D1 | Integration reads from the website; the website keeps working if the ERP is offline |
| Office network cannot accept inbound connections safely | **Pull, never push**: the ERP initiates every connection (ADR-007) |
| Free / open source | Frappe stack (MIT/GPL), Docker, Ubuntu LTS, MariaDB, Redis — no licences |
| Small team, Arabic and English | One codebase, one custom app, logical CSS for RTL, all strings translatable |
| Egypt PDPL (Law 151/2020) | Personal data stays on company hardware; encrypted backups; retention schedule (Q7) |

---

## 3. Target architecture

### 3.1 System context

```mermaid
flowchart LR
  subgraph Internet
    V[Website visitors] --> W[itsystems website<br/>Cloudflare Workers]
    W --> D1[(D1: website requests)]
    W --> M[Resend email]
  end
  subgraph Office["IT Systems office LAN"]
    U[Employees<br/>browser / phone on Wi-Fi] -->|HTTPS 443| RP[Reverse proxy<br/>erp.itsystems.lan]
    RP --> ERP[Frappe bench<br/>ERPNext · HR · Raven · its_erp]
    ERP --> DB[(MariaDB)]
    ERP --> R[(Redis)]
    ERP --> BK[Backup target<br/>NAS + off-site copy]
  end
  ERP -- "outbound HTTPS only:<br/>pull + acknowledge" --> W
  ERP -- "SMTP (outbound)" --> MAIL[Company mail]
```

- **Two independent systems.** The website accepts requests 24/7 and emails the team (already live). The ERP turns the same requests into tickets. Either can be down without losing data: requests wait in D1 until the ERP collects them.
- **One direction of trust.** The ERP holds a token for the website's ERP API; the website holds nothing about the office.

### 3.2 Inside the ERP

Unchanged from `02-architecture.md` §2–§8, with one addition: the **web intake** service (§5).

| Layer | What runs | Notes |
| --- | --- | --- |
| Reverse proxy | nginx (frappe_docker `frontend`) behind Caddy for TLS | Single hostname, HTTPS with an internal certificate |
| App | gunicorn (Frappe web), Socket.IO (realtime), workers `short`/`long`, scheduler | One bench, one site: `erp.itsystems.lan` |
| Data | MariaDB 11, Redis cache + queue | Volumes on the server's SSD |
| UI | ITS Portal at `/its`, Desk at `/app`, Raven at `/raven` | Same login and permissions |

---

## 4. LAN deployment (ADR-006)

### 4.1 Server

| Item | Phase 1 specification | Why |
| --- | --- | --- |
| Hardware | 4 cores, 16 GB RAM, 2 × 512 GB SSD in RAID 1, gigabit NIC, on a UPS | ERPNext + HR + Raven + workers for ~200 users; RAID 1 survives a disk failure |
| OS | Ubuntu Server 24.04 LTS | Long-term support to 2029; the platform `frappe_docker` targets |
| Runtime | Docker Engine + Compose plugin | Official Frappe images; the same stack in dev, test and production |
| Address | Static LAN IP, DNS name `erp.itsystems.lan` on the office router/DNS | Employees open `https://erp.itsystems.lan` |
| Existing machine? | Any spare PC/server meeting the spec works for a pilot | No purchase needed to start (confirm with IT, Q10) |

### 4.2 Network and firewall

| Direction | Allowed | Everything else |
| --- | --- | --- |
| LAN → server | TCP 443 (HTTPS); TCP 22 (SSH) from the IT admin's machine only | Blocked |
| Internet → server | **Nothing** (no port forwarding on the router) | Blocked |
| Server → internet | HTTPS to the website API, OS/Docker updates, the mail server (SMTP 587), off-site backup target | Blocked where the firewall allows egress rules |

Remote work is out of scope for Phase 1. If needed later: a WireGuard VPN into the office, never a public port (Q11).

### 4.3 Containers (Compose project `its-erp`)

`backend`, `frontend`, `websocket`, `queue-short`, `queue-long`, `scheduler`, `db` (MariaDB), `redis-cache`, `redis-queue`, `caddy` (TLS), `backup` (cron). The image is built from `frappe_docker` with an `apps.json` listing erpnext, hrms, raven and `its_erp` pinned to versions recorded in `06-build-order.md` §4. Files: `deploy/` (Compose file, `.env.example`, `apps.json`, Caddyfile, backup script, runbook).

### 4.4 TLS on a private network

Caddy issues certificates from its **internal CA**; IT installs Caddy's root certificate on company devices once (group policy or a short how-to). This gives real HTTPS (needed for secure cookies and two-factor) without a public domain. When the company domain exists, `erp.itsystems-eg.com` can use a DNS-challenge certificate while still resolving only inside the LAN.

### 4.5 Backup and recovery

| What | How | When | Kept |
| --- | --- | --- | --- |
| Database + files | `bench backup --with-files --compress` inside the backend container | Nightly 01:00 Cairo | 14 daily, 8 weekly on the NAS |
| Off-site copy | `restic` (encrypted) to an off-site disk or object store chosen with legal (PDPL) | Nightly after the local backup | 30 days |
| Restore test | Restore the latest backup into a throwaway site and run `fresh-site-check.sh` | Monthly | Logged in the runbook |

Targets: lose at most one day of data (RPO 24 h); back in service within four hours on spare hardware (RTO 4 h). Both to be confirmed with management.

### 4.6 Environments

| Env | Where | Data |
| --- | --- | --- |
| Development | Developer PC: Docker Desktop with WSL 2, `frappe_docker` devcontainer | Fictional seed |
| CI | GitHub Actions (bench in a container) | Fixtures + seed |
| Staging | Same office server, second Compose project on another port, or a second small machine | Masked copy |
| Production | Office server | Real |

---

## 5. Website → ERP integration (ADR-007)

### 5.1 Flow

```mermaid
sequenceDiagram
  participant V as Visitor
  participant W as Website (Cloudflare)
  participant D as D1 (website)
  participant E as ERP scheduler (office)
  participant I as ERPNext Issue
  V->>W: submits request / quote
  W->>D: store lead (status received)
  W-->>V: reference REQ-2026-000123
  loop every minute
    E->>W: GET /api/erp/leads?after=<cursor> (Bearer token)
    W->>D: leads not yet acknowledged
    W-->>E: up to 50 leads + next cursor
    E->>I: create or update Issue (idempotent on web ref)
    E->>W: POST /api/erp/leads/ack {items:[{id, ticket}]}
    W->>D: mark erp_synced_at, erp_ticket_ref
  end
```

### 5.2 Contract (full detail: `docs/08-website-integration.md`)

| Endpoint | Purpose | Auth |
| --- | --- | --- |
| `GET /api/erp/leads?after=<cursor>&limit=50` | Leads the ERP has not acknowledged, oldest first, with every form field | `Authorization: Bearer <ERP_PULL_TOKEN>` |
| `POST /api/erp/leads/ack` | Body `{"items":[{"id":"<leadId>","ticket":"ISS-2026-00042"}]}`; records the ERP ticket per lead | Same token |

- **Idempotent both ways.** The ERP stores the website lead ID on the Issue (`its_web_lead_id`, unique). Pulling the same lead twice updates, never duplicates. Acknowledging twice is harmless.
- **At-least-once.** If the ERP crashes after creating a ticket but before acknowledging, the next pull returns the lead again and the unique ID prevents a second ticket.
- **Verified email.** Each lead carries `emailVerified` and `authProvider` (Google / Microsoft) once website sign-in ships; until then `false`. The Issue shows a "Verified" or "Not verified" pill.
- **Security.** A 256-bit random token, stored as a Cloudflare secret on the website and as a Password field in the ERP. Compared in constant time. Rotated every 90 days or when staff leave. Rate limited. No personal data in URLs or logs.

### 5.3 Mapping to ERPNext

| Website field | ERP field | Rule |
| --- | --- | --- |
| `ref` | `Issue.its_web_ref` | Shown on the ticket; customers quote it |
| `id` | `Issue.its_web_lead_id` (unique) | Idempotency key |
| `kind` | `Issue.issue_type` | "Website request" or "Website quote" |
| `fullName`, `email`, `phone`, `company`, `jobTitle` | `Issue.raised_by` (email) + Contact (upsert by email) + Customer (match by name, else "Website prospects" placeholder customer) | No customer is created automatically; the helpdesk agent confirms it (Q12) |
| `serviceLabel` / `productLabel`, `quantity` | `Issue.subject` + `its_web_service` / `its_web_product` / `its_web_quantity` | Subject: "{service or product} — {company}" |
| `message` | `Issue.description` | Stored as plain text (escaped) |
| `preferredContact`, `locale`, `pagePath`, `visitorCountry` | `its_web_*` fields | For the agent's context |
| `emailVerified`, `authProvider` | `its_email_verified`, `its_auth_provider` | Pill on the ticket |
| — | `its_request_scope = Client`, `priority = Medium`, `status = Open` | Default triage values (Q3 SLA applies) |

### 5.4 Failure handling

| Failure | Behaviour |
| --- | --- |
| Internet down at the office | Pull fails, logged; next minute retries. Requests stay safe in D1. |
| Website returns an error | Exponential backoff up to 15 minutes; an alert after 1 hour of failures (Notification Log + ITS Bot message to the service manager) |
| One lead fails to import (bad data) | That lead is skipped and logged as an `ITS Web Intake Log` error; others continue; the lead is not acknowledged, so it is retried, and repeated failures alert |
| Token rejected (401) | Pull stops and alerts immediately; no retry storm |

---

## 6. Application architecture deltas

The app layout in `02-architecture.md` §4 stands. Additions in `its_erp`:

| Item | Type | Purpose |
| --- | --- | --- |
| `ITS Website Connection` | Single DocType | Base URL, API token (Password), enabled, page size, last cursor, last success, consecutive failures |
| `ITS Web Intake Log` | DocType (log) | One row per pull: started, finished, fetched, created, updated, failed, error summary (no personal data) |
| `its_service_delivery/services/web_intake.py` | Service | `pull()`: fetch → upsert Issues → acknowledge; pure functions for mapping, unit-tested without a network |
| Custom fields on Issue | Fixture | `its_web_lead_id` (unique), `its_web_ref`, `its_web_kind`, `its_web_service`, `its_web_product`, `its_web_quantity`, `its_web_preferred_contact`, `its_web_locale`, `its_web_page`, `its_web_country`, `its_email_verified`, `its_auth_provider` |
| Scheduler | `cron "* * * * *"` | `its_erp.its_service_delivery.services.web_intake.scheduled_pull` (skips when disabled or in backoff) |
| Permissions | DocPerm | Settings and logs: System Manager and ITS Service Manager only; website tickets follow the Issue rules in `05` |

On the website (repository `ITSystems-Website`): D1 migration adding `erp_synced_at` and `erp_ticket_ref` to `leads`, the two route handlers, a Worker secret `ERP_PULL_TOKEN`, and tests.

---

## 7. Visual identity (ADR-008)

The ERP is recognisably the same company as the website, tuned for long working sessions: light by default, denser, calmer.

| Aspect | Website | ERP |
| --- | --- | --- |
| Logo | ITSystems mountains (dark/light variants) | Same files; header height 32 px |
| Typeface | Manrope (EN), Cairo (AR), IBM Plex Mono for codes | **Same** — and Manrope is one of the design skills' approved faces (they ban Inter, which the handoff had chosen) |
| Default theme | Dark (`#050C15`) | **Light** (`#FFFFFF` / `#F4F7FA`); dark theme uses the website's dark tokens |
| Primary action | Accent cyan `#3FCBD8` (dark) / teal `#0E7C8A` (light) | Teal `#0E7C8A` (hover `#0B6A76`), white text; cyan in dark mode |
| Headings / brand surface | White on navy gradients | Navy `#0B2447` for page titles and the active nav item, flat (no gradients, per the skills) |
| Status colours | — | Success / warning / danger / people from `03-design-system.md`, unchanged (they pass AA) |
| Density | Marketing spacing | Skill spacing scale 2–96 px; table rows 12 px vertical padding; 14 px body |

**Design-skill rules adopted:** two-layer tokens (Core palettes → semantic Light/Dark tokens named by role), spacing scale `0 2 4 8 12 16 24 32 40 48 64 80 96`, nested-radius rule (inner = outer − gap), flat surfaces, no single-side card borders, one accent below 80 % saturation, sentence case, full state set for every control (hover, pressed, focus ring, disabled, loading skeleton, empty, inline error), motion only on transform/opacity with `cubic-bezier(0.22, 1, 0.36, 1)`.

**Exceptions, on purpose:** Arabic uses Cairo with `dir="rtl"` and logical properties (the skills don't cover RTL); identifiers such as `ISS-2026-00042` keep their hyphens; dark mode keeps the website's navy blacks for brand continuity instead of the skills' neutral greys; 44 px targets apply to the mobile layouts.

Tokens: `docs/03-design-system.md` (updated). Screens (Home in English/light and Arabic/dark RTL, website ticket, token sheet): Claude Design canvas https://claude.ai/artifact/WtqbAVqE2rGKja7UD2vTNU (private; share it from its Share menu).

---

## 8. Security and data protection

Everything in `02-architecture.md` §10 and `05-roles-permissions.md`, plus:

- **Network:** LAN only; no inbound internet; SSH by key from the admin machine; automatic security updates (`unattended-upgrades`).
- **Accounts:** two-factor for System Manager, HR and finance roles; password policy from Frappe's System Settings; leavers disabled via the HR record (also removes them from Raven channels).
- **Secrets:** website token and SMTP password in the ERP's encrypted Password fields; Compose `.env` readable by root only; nothing in git.
- **Website API:** token auth, constant-time compare, rate limiting, HTTPS only, minimal fields, every call logged without personal data.
- **Data protection:** personal data stays on the office server and encrypted backups; retention: website leads anonymised after 12 months on the website side; ERP retention per the schedule legal approves (Q7).
- **Audit:** Track Changes on Issue (website fields), Contract, settings and roles.

---

## 9. Quality and delivery

- **Tests:** unit tests for the mapping and pull logic (no network, fake HTTP client), Frappe integration tests for Issue upsert and permissions, website route tests for auth/cursor/ack, Playwright smoke on the portal.
- **CI:** GitHub Actions: ruff + eslint → portal build → bench in a container → `run-tests --app its_erp` → Playwright smoke. `fresh-site-check.sh` stays the definition of done.
- **Releases:** tag `its_erp`, rebuild the image, `docker compose pull && up -d`, `bench migrate`; roll back by redeploying the previous image tag and restoring the pre-upgrade backup.

---

## 10. Delivery plan

| Milestone | Outcome | Depends on |
| --- | --- | --- |
| **M0 — Plan and contract (today)** | This plan, ADR-006…008, integration contract, design identity, Claude Design screens | — |
| **M1 — Website ERP API (today)** | `/api/erp/leads` + ack live on staging with tests | Website repo |
| **M2 — Web intake in `its_erp` (code today, verified on a bench)** | Settings, log, custom fields, pull service, scheduler, tests | Bench to run tests (M3) |
| **M3 — Environment** | Docker Desktop + WSL 2 on the developer PC, bench via `scripts/01–03`, CI green | IT approval to install Docker (Q13) |
| M4 — Roles and seed | Build-order Step 1 | M3 |
| M5 — Service delivery | Step 2 (coverage, renewals, SLA) incl. website tickets | M4 |
| M6 — Portal shell + Home | Steps 3–4 with the new identity | M5 |
| M7 — Approvals, Connect, HR/IT | Steps 5–7 | M6 |
| M8 — LAN pilot | Office server, Compose stack, TLS, backups, restore test, 10-user pilot | Server (Q10) |
| M9 — Hardening and go-live | Step 8, security review, training | Pilot sign-off |

---

## 11. Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| No Docker/WSL on the development PC yet | Frappe code cannot be run or tested locally | M3 first; CI runs the bench tests on GitHub meanwhile |
| Single office server | Outage stops internal work | RAID 1, UPS, nightly backups, documented four-hour rebuild |
| Office internet outage | Website requests reach the ERP late | They wait in D1 and still email the team; the ERP catches up automatically |
| Token leak | Someone could read website leads | Rotation procedure, rate limiting, access logs; token only on the server |
| Frappe v16 / Raven version drift | Upgrade breaks | Pin versions; upgrade on staging first; CI on every change |
| Scope growth (ten departments) | Delay | Phase gates in `06-build-order.md`; portal screens only after approved designs |

## 12. Open questions (new; Q1–Q9 remain in `06-build-order.md`)

| # | Question | Placeholder |
| --- | --- | --- |
| Q10 | Which machine hosts the ERP, and who administers it? | A spare PC meeting §4.1 for the pilot |
| Q11 | Do staff need access from outside the office in Phase 1? | No; VPN later |
| Q12 | Should website requests from unknown companies create ERPNext Leads (CRM) as well as tickets? | Ticket only, under a "Website prospects" customer |
| Q13 | Approval to install Docker Desktop + WSL 2 on the development PC | Needed for M3 |
