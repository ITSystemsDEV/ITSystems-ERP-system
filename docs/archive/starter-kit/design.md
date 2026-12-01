# Prototype design — Service operations (Scenario A)

Status: DRAFT, based on assumptions (assessment report §3.3, §7.2). Discovery interviews will
change it. Prototype only.

## 1. Workflow to demonstrate
1. Sales creates a **service agreement** for a customer: type (with / without spare parts),
   start and end dates, SLA, covered hardware.
2. Covered hardware is registered as **assets at customer sites** (serial numbers).
3. Customer reports a fault → helpdesk logs an **Issue**, selects the serial number.
4. System checks coverage automatically: covered by an active agreement → SLA applied,
   not billable; not covered → flagged **billable per-call**.
5. Engineer resolves; SLA met / breached is recorded.
6. 60 days before an agreement ends, the service manager is notified to renew.
7. Manager sees a dashboard: open issues, SLA compliance, expiring agreements, billable calls.

## 2. Standard ERPNext first (configure, don't code)

| Need | Standard ERPNext v16 object | Notes (checked in v16 source) |
| --- | --- | --- |
| Customers, contacts, sites | Customer, Contact, Address | Address per site |
| Hardware under service | Item (`has_serial_no`) + Serial No | Item Group "Customer Hardware". Serial No `customer` is read-only (set by deliveries) and it has no site field. Its `amc_expiry_date` / `maintenance_status` are left untouched for now (§5) |
| Agreement header | Contract (submittable) | Customer = `party_type` "Customer" + `party_name`. `contract_terms` is required. **Active** = submitted + `is_signed` + today within start–end (status is "Unsigned" otherwise) |
| Tickets | Issue | Support module. SLA met / breached is the standard `agreement_status` field |
| Response / resolution targets | Service Level Agreement (+ priorities, working hours, holiday list) | Needs Support Settings → Track SLA. Uses the site timezone (no per-SLA timezone) |
| Planned maintenance | Maintenance Schedule / Maintenance Visit | Optional for prototype |
| (not used) | Warranty Claim | Has serial / customer / AMC status but no SLA engine, so Issue is used instead |

Prototype SLA (created by `its_service/setup/install.py`, not default): **Standard 8x5**,
Sun–Thu 09:00–17:00, holiday list "ITS Egypt Working Week" (Fri/Sat off, no public holidays yet).
Times are working time (1 day = 8 h): High 4 h / 8 h, Medium 8 h / 24 h, Low 8 h / 40 h
(response / resolution).

Alternative to evaluate later: Frappe **Helpdesk** app (better agent UI, customer portal).
Not in the first prototype to limit moving parts.

## 3. Custom app `its_service` — only the gaps

### 3.1 Custom fields on Contract (fixtures)
| Field | Type | Purpose |
| --- | --- | --- |
| `its_agreement_type` | Select: Maintenance incl. parts / Maintenance excl. parts / Per-call / Outsourcing | Matches published service lines |
| `its_service_level_agreement` | Link → Service Level Agreement | SLA applied to covered issues |
| `its_renewal_notice_days` | Int, default 60 | Renewal alert lead time |
| `its_covered_assets` | Table → ITS Agreement Asset | Covered serial numbers |
| `its_annual_value` | Currency, restricted (permlevel 1) | Visible only to managers/sales |

`its_covered_assets` and `its_renewal_notice_days` are `allow_on_submit` (editable without amending).

### 3.2 New child DocType `ITS Agreement Asset`
`serial_no` (Link Serial No, required) · `item_code` (fetched) · `site_address` (Link Address) ·
`coverage_notes` (Small Text)

### 3.3 Custom fields on Issue
| Field | Type | Purpose |
| --- | --- | --- |
| `its_serial_no` | Link → Serial No | Asset reported |
| `its_service_contract` | Link → Contract, read-only | Set by coverage check (not named `its_agreement`, to avoid confusion with the standard `agreement_status`) |
| `its_coverage_status` | Select: Covered / Not covered / Expired, read-only | Result |
| `its_billable` | Check, read-only | True when not covered |

### 3.4 Logic (`its_service/service/coverage.py`, hooked in `hooks.py`)
- `Issue.validate`: if `its_serial_no` set → find an active Contract (see §2) whose
  `party_name` = Issue `customer` and that lists the serial in `its_covered_assets`.
  Set contract, status, billable, and the Issue's SLA from the agreement.
  Multiple matches → pick latest end date and add a comment.
  Caution: ERPNext's own SLA hook re-selects the SLA on every Issue validate (first match among
  the Issue's SLA, customer/group/territory SLAs and entity-less SLAs). Prompt 3 must make sure
  the agreement's SLA is the only possible match; that approach is still to be decided.
- Contract validate: a serial may not be covered by two overlapping active agreements.
- Daily scheduler: agreements whose end date is within `its_renewal_notice_days` →
  one notification per agreement per threshold (no duplicates) to role Service Manager.

### 3.5 Roles (prototype)
| Role | Contract | Issue | Agreement value |
| --- | --- | --- | --- |
| Service Manager | read/write/submit | all | read |
| Sales User (existing) | create/write | read | read/write |
| Helpdesk Agent (new) | read | create/write | no access |
| Service Engineer (new) | read | read/write own assigned | no access |

Standard v16 permissions: Contract is open only to Sales/Purchase/HR/System Manager, so Sales User
needs new permission rows. Issue belongs to Support Team; Helpdesk Agent gets the same Issue rights.
Service Manager is a new role. All new roles get read on Serial No, Customer and Address so links resolve.

### 3.6 Reports / dashboard
- Script report **Agreements Expiring** (next N days).
- Script report **SLA Compliance by Customer** (period, issues, met %, breached).
- Number cards: open issues, breached this month, billable calls this month, expiring in 60 days.

### 3.7 Demo data (`its_service/demo/seed.py`, idempotent)
~8 fictional customers (bank, hospital, university, factory), 40 serial numbers,
10 agreements (some expiring soon, one expired), 60 issues over 3 months with a mix of
covered / not covered and met / breached SLA.

## 4. Out of scope for the prototype
Accounting entries, ETA e-invoicing, payroll/HR, inventory valuation, real data migration,
production hosting, SSO.

## 5. Open questions (feed into discovery)
- Is coverage per serial number, per site, or per contract line?
- Do spare parts used on covered calls need stock tracking now?
- Who approves agreement creation and renewals?
- Real SLA targets and working hours (24/7 vs business hours)?
- Do uncovered (billable) calls get an SLA? Prototype: none.
- Should agreements update Serial No `amc_expiry_date`, or is that field ignored?
- Which Egyptian public holidays belong in the SLA holiday list?
