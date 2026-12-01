# ADR-001 — Build on Frappe Framework v16 + ERPNext v16

Status: Accepted (from the assessment recommendation — confirm with management, Q1)

## Context
A small team must cover ten departments. Building accounting, HR, stock,
workflow, permissions and auditing from scratch is the slowest and riskiest option. The
assessment compared configure/extend Odoo, configure/extend ERPNext, and custom build; ERPNext
and Odoo scored nearly equal, ERPNext ahead on licence cost, open-source control and self-hosting
(relevant to Egypt's data-protection rules).

## Decision
Use Frappe Framework v16 with ERPNext v16, Frappe HR and Raven. All custom work lives in one
custom app (`its_erp`). Standard features first; extend via fixtures and hooks; new DocTypes only
for proven gaps.

## Consequences
+ No per-user licence; full source access; mature permissions, workflow, audit, REST.
+ Upgrades stay possible because core apps are never edited.
− Team needs Python/Frappe skills; fewer local ERPNext partners than Odoo.
− Some UX must be built in our portal to match the design.
Revisit if management chose Odoo or custom build.
