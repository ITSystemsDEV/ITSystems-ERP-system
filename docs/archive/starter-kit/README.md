# ERP Prototype Starter Kit — IT Systems Egypt

Goal: in 2–4 weeks, build a **demonstrable prototype** of the service-operations workflow
(contracts → covered assets → support tickets with SLA → renewal alerts) on **ERPNext v16**,
using VS Code + Claude Code. This is the prototype the assessment report recommends before
management approves scope (Gate 1). It is not a production system.

Ground rules (from the assessment report):
- Synthetic data only. No real customer, employee or financial data until approved.
- Run on your own laptop. No company servers, purchases or paid hosting without approval.
- Configure standard ERPNext first; write custom code only for real gaps.

---

## Kit contents

| File | Purpose |
| --- | --- |
| `README.md` | This plan: setup steps and the 4-week schedule |
| `CLAUDE.md` | Project rules Claude Code reads automatically at the start of every session |
| `docs/design.md` | Prototype design: what is standard ERPNext, what is custom |
| `docs/claude-code-prompts.md` | Ordered prompts to paste into Claude Code, one step at a time |

---

## Part 1 — Set up the environment (day 1–2)

### 1.1 Install on your laptop
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (WSL2 backend on Windows; give it 8 GB RAM or more)
- [VS Code](https://code.visualstudio.com/) + the **Dev Containers** extension
- Git
- [Claude Code](https://docs.claude.com/en/docs/claude-code/setup) — follow the official setup page;
  you can also install the Claude Code extension for VS Code

### 1.2 Get the official Frappe dev container
```bash
git clone https://github.com/frappe/frappe_docker.git
cd frappe_docker
cp -R devcontainer-example .devcontainer
cp -R development/vscode-example development/.vscode
code .
```
In VS Code: Command Palette → **Dev Containers: Reopen in Container**. First build takes a while.

### 1.3 Create the bench, site and ERPNext (inside the container terminal)
> Commands follow the frappe_docker development guide. Flags change between versions —
> if one fails, check `docs/development.md` in the frappe_docker repo (or ask Claude Code, prompt 0).

```bash
cd /workspace/development
bench init --skip-redis-config-generation --frappe-branch version-16 frappe-bench
cd frappe-bench

bench set-config -g db_host mariadb
bench set-config -g redis_cache redis://redis-cache:6379
bench set-config -g redis_queue redis://redis-queue:6379
bench set-config -g redis_socketio redis://redis-queue:6379

bench new-site development.localhost \
  --db-root-password 123 --admin-password admin \
  --mariadb-user-host-login-scope=%
bench --site development.localhost set-config developer_mode 1

bench get-app --branch version-16 erpnext
bench --site development.localhost install-app erpnext

bench start
```
Open http://development.localhost:8000 → log in as `Administrator` / `admin` → finish the setup
wizard with a **fictional** company (e.g. "Demo IT Services", Egypt, EGP).

### 1.4 Create the custom app and start Claude Code
In a second terminal (leave `bench start` running):
```bash
cd /workspace/development/frappe-bench
bench new-app its_service          # title: ITS Service, publisher: your name
bench --site development.localhost install-app its_service
cd apps/its_service && git init && git add . && git commit -m "Initial app" && cd ../..
cp /path/to/erp-starter-kit/CLAUDE.md .
mkdir -p docs && cp /path/to/erp-starter-kit/docs/*.md docs/
claude
```
Run Claude Code from the `frappe-bench` folder so it can read ERPNext's source and run bench commands.
Then paste **prompt 0** from `docs/claude-code-prompts.md`.

---

## Part 2 — Four-week plan

| Week | Focus | Claude Code prompts | Output you can show |
| --- | --- | --- | --- |
| 1 | Environment, explore standard ERPNext, configure masters | 0, 1 | Running ERPNext with demo company; design notes approved by you |
| 2 | Agreements, covered assets, ticket coverage check | 2, 3, 4 | Create agreement → log ticket → system flags covered / billable |
| 3 | Renewal alerts, roles, reports, demo data | 5, 6, 7 | Dashboard of SLA and expiring agreements on realistic fake data |
| 4 | Tests, security review, demo script, Odoo comparison | 8, 9, 10 | 15-minute demo to sponsor + short comparison note for Gate 1 |

Parallel to the build, keep doing discovery (report section 6): interviews will change the design,
so treat everything here as a draft.

### Same-week Odoo comparison (recommended)
Spend half a day in week 4 recreating the same workflow on an Odoo trial (Helpdesk + Contracts/
Subscriptions + Field Service apps) with the same fake data. Record time taken, gaps and user
reactions — that is the evidence for the platform decision.

---

## Part 3 — Daily routine with Claude Code
1. Start in **plan mode** for anything non-trivial; read the plan before approving.
2. One prompt = one small, testable change. Commit after each working step.
3. Ask Claude Code to run `bench --site development.localhost migrate` and the tests after changes.
4. Check the result in the browser yourself before moving on.
5. Log decisions in the decision log (report Appendix A1).
