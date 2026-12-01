# 05 — Roles and permissions

Implement roles as fixtures. Map our business roles onto standard Frappe/ERPNext/HRMS roles
where they exist, and add custom roles only for the gaps. Verify standard role names in the
installed v16 source before creating anything.

## 1. Role mapping

| Business role (key) | Custom role to create | Standard roles to also grant (verify names) |
| --- | --- | --- |
| CEO (`ceo`) | ITS Executive | — (read across modules via ITS Executive DocPerms; approve via workflows) |
| Department manager (`dept_manager`) | ITS Department Manager | Leave Approver (HRMS), Expense Approver (HRMS) |
| HR officer (`hr_officer`) | — | HR User, HR Manager (HRMS) |
| Finance accountant (`finance_accountant`) | — | Accounts User |
| Service manager (`service_manager`) | ITS Service Manager | Support Team, Maintenance Manager |
| Helpdesk agent (`helpdesk_agent`) | ITS Helpdesk Agent | Support Team |
| Field engineer (`field_engineer`) | ITS Field Engineer | — |
| Employee (`employee`) | — | Employee, Employee Self Service (HRMS) |
| IT admin | — | System Manager |

## 2. Module access matrix (portal navigation and DocPerm intent)

Legend: **F** full (create, edit, submit, approve) · **E** create & edit · **A** approve only ·
**R** read · **O** own records only · **–** no access. Derived from the prototype's role switcher.

| Module | ceo | dept_manager | hr_officer | finance_accountant | service_manager | helpdesk_agent | field_engineer | employee |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Home, Approvals, ITS Connect | F | F | F | F | F | F | F | F |
| Service delivery — agreements | R | R | – | – | F | R | R | – |
| Service delivery — agreement value | R | R | – | – | R | – | – | – |
| Service delivery — tickets | R | R | – | – | F | E | O (assigned) | – |
| IT support (internal requests) | R | R | R | – | F | E | – | O (own) |
| Human resources | R | R (own dept) | F | – | – | – | – | O (self-service) |
| Outsourcing & staffing (P2) | R | R | F | – | – | – | – | – |
| Payroll (P3) | R | – | F | F | – | – | – | O (own payslip) |
| Procurement (P2) | R/A | E/A | – | A | – | – | – | – |
| Spare parts (P2) | R | R | – | – | E | – | R | – |
| Projects (P2) | R | E | – | – | E | – | – | – |
| Sales & CRM (P2) | R/A | E/A | – | – | – | – | – | – |
| Finance (P3) | R | – | – | F | – | – | – | – |
| Roles & permissions | R | – | – | – | – | – | – | – |

## 3. Record-level rules

| Rule | Implementation |
| --- | --- |
| Field engineers see only tickets assigned to them (BR5) | `permission_query_conditions` + `has_permission` hook on Issue (assignment via `_assign` / ToDo) |
| Agreement value hidden from agents/engineers (BR3) | `its_annual_value` at permlevel 1; read granted to ITS Executive, ITS Department Manager, ITS Service Manager; write to ITS Service Manager and Sales roles |
| Managers see HR data for their own department | User Permission on Department for ITS Department Manager users |
| Employees see only their own leave, requests, payslips | Standard HRMS "if owner"/employee user permissions |
| Approvals inbox shows only actions the user can take | Workflow Action records for the user + server re-check of the transition's allowed role |
| Shared ERP record cards in chat | Render details only if `frappe.has_permission(doctype, "read", doc, user)` |

## 4. ITS Connect channels (seed)

| Channel | Layer | Membership rule (ITS Channel Rule) | Posting |
| --- | --- | --- | --- |
| #announcements | Company-wide | All active employees | Restricted: ITS Executive, HR Manager |
| #general | Company-wide | All active employees | Everyone |
| #leadership | Leadership | Role: ITS Executive | Members |
| #managers | Managers | Roles: ITS Executive, ITS Department Manager, ITS Service Manager | Members |
| #hr | Department | Department: Human Resources | Members |
| #finance | Department | Department: Finance | Members |
| #service-delivery | Department | Department: Service Delivery | Members |
| #it | Department | Department: IT Support | Members |
| #proj-… | Project/client | Manual, one per project | Members |
| Direct messages | Direct | Participants (Raven native) | Participants |

Department names above are seeds — confirm IT Systems' real department list at the kickoff (Q2).

## 5. Test users (fictional, created by `its_erp.setup.demo.seed`)

| User | Role | Department |
| --- | --- | --- |
| hany.mostafa@demo.its | CEO | Management |
| nour.samir@demo.its | Service manager | Service Delivery |
| omar.hassan@demo.its | Helpdesk agent | Service Delivery |
| mona.adel@demo.its | Field engineer | Service Delivery |
| rania.fouad@demo.its | HR officer | Human Resources |
| laila.gamal@demo.its | Finance accountant (director) | Finance |
| ahmed.lotfy@demo.its | Employee (IT support) | IT Support |
| salma.tarek@demo.its | Department manager | Sales |

Every permission rule above needs at least one automated test proving a role that must **not**
access something cannot.
