# ADR-005 — One custom app `its_erp`; fold in the prototype's `its_service`

Status: Accepted

## Context
The working prototype created `its_service` for the service module only. The ERP now spans
service, approvals, chat rules, HR extensions and a portal. Several small apps would multiply
install order, fixtures and release steps for a small team.

## Decision
Create `its_erp` with modules ITS Core, ITS Service Delivery, ITS Approvals, ITS Connect,
ITS People, ITS Portal. Move `its_service` code, DocTypes and fixtures into
`its_erp/its_service_delivery/`, keeping DocType names and all
`its_*` field names unchanged so existing data and tests carry over. Uninstall `its_service`
only after a fresh-site install of `its_erp` passes all tests.

## Consequences
+ One install, one fixture set, one CI pipeline, one portal build.
− A one-time migration in Step 0; module boundaries must be kept by convention (services
  call each other's public functions only).
