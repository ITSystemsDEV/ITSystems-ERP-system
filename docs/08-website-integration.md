# 08 — Website integration (website requests → ERP tickets)

| | |
| --- | --- |
| **Decision** | ADR-007 (ERP pulls); website side ADR 0008 in `ITSystems-Website` |
| **Website code** | `apps/web/src/app/api/erp/**`, `apps/web/src/server/erp/**`, contract `packages/shared/src/erp` |
| **ERP code** | `its_erp/its_service_delivery/services/{web_intake,web_intake_contract,website_client}.py`, DocTypes `ITS Website Connection`, `ITS Web Intake Log`, setup `its_erp/setup/web_intake.py` |
| **API version** | 1 |

## 1. Flow

1. A visitor submits the request or quote form. The website stores the lead in D1, shows the reference (`REQ-2026-000123`) and emails `LEAD_NOTIFY_TO` through its queue. Nothing about the ERP is involved yet.
2. Every minute the ERP scheduler calls `GET /api/erp/leads`, page by page (up to 10 pages of 50 per run).
3. For each lead the ERP creates an **Issue** (or updates it if `its_web_lead_id` already exists), plus a **Contact** found or created by email. Each lead runs inside a savepoint, so one bad lead never blocks the rest.
4. The ERP commits, then calls `POST /api/erp/leads/ack` with `{id, ticket}` for every imported lead. The website sets `erp_synced_at` and `erp_ticket_ref` and stops returning them.

## 2. API

Base URL: the website origin (staging `https://itsystems-web-staging.itsystems-site.workers.dev`, production `https://itsystems-eg.com` once the domain exists). All calls need:

```
Authorization: Bearer <ERP_PULL_TOKEN>
```

| Status | Meaning | ERP behaviour |
| --- | --- | --- |
| 200 | OK | — |
| 400 | Invalid query or body | Bug: logged as an error |
| 401 | Wrong token | Stops intake (`enabled = 0`) and alerts admins |
| 404 | API disabled (no token on the website) | Same as 401 |
| 413 | Body too large | Bug |
| 429 | Too many failed attempts from this IP | Backoff |
| 503 | Website database unavailable | Backoff 1 → 2 → 4 → 8 → 15 minutes; alert after ~1 hour |

### `GET /api/erp/leads?after=<lead id>&limit=<1-100, default 50>`

Leads not yet acknowledged, oldest first (lead ids are UUIDv7, so id order is arrival order).

```json
{
  "apiVersion": 1,
  "leads": [
    {
      "id": "0193a1b2-…", "ref": "REQ-2026-000123", "kind": "request", "source": "web",
      "locale": "ar", "createdAt": "2026-12-01T10:00:00.000Z",
      "fullName": "…", "company": "…", "jobTitle": null, "email": "…",
      "emailVerified": false, "authProvider": null, "phone": "+20…",
      "serviceSlug": "managed-services", "serviceLabel": "Managed Services",
      "productSlug": null, "productLabel": null, "quantity": null,
      "cityCountry": null, "message": "…", "preferredContact": "email",
      "pagePath": "/ar/contact", "visitorCountry": "EG"
    }
  ],
  "nextCursor": null
}
```

`nextCursor` is the last id of the page when more remain; pass it as `after`.

### `POST /api/erp/leads/ack`

```json
{ "items": [ { "id": "0193a1b2-…", "ticket": "ISS-2026-00042" } ] }
```

1–100 items; `ticket` matches `^[A-Za-z0-9][A-Za-z0-9._/-]*$` (≤ 64). Response:

```json
{ "acknowledged": 1, "unknown": [] }
```

Acknowledging again overwrites the ticket reference with the same value (harmless). Unknown ids are reported, not errors.

## 3. Mapping

| Website | ERP | Notes |
| --- | --- | --- |
| `id` | `Issue.its_web_lead_id` (unique, hidden) | Idempotency key |
| `ref` | `Issue.its_web_ref` | Searchable; customers quote it |
| `kind` | `Issue.issue_type` = "Website request" / "Website quote"; `its_web_kind` | Issue Types created by setup |
| `serviceLabel` / `productLabel` + `company` | `Issue.subject` | "Managed Services — Acme Bank" (≤ 140 chars) |
| `message` + all details | `Issue.description` | HTML-escaped message, then a details table |
| `email` | `Issue.raised_by`; Contact (by email) | Contact created with name, company, job title, phone |
| `emailVerified`, `authProvider` | `its_email_verified`, `its_auth_provider` | "Verified" / "Not verified" pill in the portal |
| `quantity`, `preferredContact`, `locale`, `pagePath`, `visitorCountry`, `createdAt` | `its_web_*` | Read-only, "Website request" section on the Issue form |
| — | `priority = Medium` (if it exists), `its_request_scope = Client` (once Step 2 adds it), `status = Open` | Agents triage from there |

On re-import only the `its_web_*` fields are refreshed; status, priority, assignment and the description edited by agents are never overwritten. Customer is **not** set automatically; the helpdesk agent links or creates it (Q12).

## 4. Configuration

### Website (once per environment)

```bash
# Generate a 256-bit token (any machine)
python -c "import secrets; print(secrets.token_urlsafe(32))"
# In ITSystems-Website/apps/web (you paste the token at the prompt; never in chat or git)
pnpm exec wrangler secret put ERP_PULL_TOKEN --env staging
```

Without the secret the API answers 404, so it is off by default.

### ERP

Desk → **ITS Website Connection**: Website URL, API token (same value), Enabled. Use **Pull now** to test; results appear in **ITS Web Intake Log** (only runs that fetched something or failed are logged; kept 30 days).

### One command (machine with wrangler and docker access to the ERP)

`python deploy/connect-website.py --web-dir <ITSystems-Website/apps/web> --env staging --url <website URL>` makes a new token, saves it on the website and in the ERP, enables the connection and runs one pull. The token is never printed. Used on 2026-12-01 to connect the test ERP to staging.

### Rotation (every 90 days, and when an admin leaves)

1. Generate a new token. 2. `wrangler secret put ERP_PULL_TOKEN --env production` (the old token stops working). 3. Paste it into ITS Website Connection and enable it again if a 401 disabled it. Requests that arrive in between simply wait in D1.

## 5. Monitoring

| Signal | Where |
| --- | --- |
| Last success, failures, next attempt, last error | ITS Website Connection → Status |
| Per-run counts | ITS Web Intake Log |
| Per-lead stack traces | Error Log (title "Website intake failed for REQ-…") |
| Alerts | Notification bell for System Manager / ITS Service Manager: token rejected, or ~1 hour of failures |
| Website side | `erp_synced_at IS NULL AND created_at < now − 1 hour` in D1 = leads the ERP has not picked up |

## 6. Testing

- Website: `apps/web/test/erp-api.test.ts` (auth, paging, validation, idempotent ack).
- ERP, no bench needed: `python -m unittest discover -s app/its_erp -p "test_web_intake_contract.py" -t app/its_erp`.
- ERP, on a bench: `bash scripts/test.sh --module its_erp.its_service_delivery.services.test_web_intake` (creates Issues through a fake website client).
- End to end: local website (`pnpm dev`, `ERP_PULL_TOKEN` in `.dev.vars`) + dev bench with Website URL `http://host.docker.internal:3000`; submit the form, click Pull now, open the Issue.
