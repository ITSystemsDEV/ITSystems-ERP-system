> **Start here (2026-12-01):** [`docs/00-technical-plan.md`](docs/00-technical-plan.md) is the technical plan (LAN deployment, website intake, identity). Website intake: [`docs/08-website-integration.md`](docs/08-website-integration.md). Server install: [`deploy/RUNBOOK.md`](deploy/RUNBOOK.md). Progress: [`docs/06-build-order.md`](docs/06-build-order.md) §0 (steps 0–1, website intake and Desk branding done; next: the portal, step 3).

# ITSystems ERP — Engineering Handoff Pack

Everything needed to build the ITSystems ERP with **Claude Code**: the specification, the
architecture, the design system and screens from the design prototype, roles and permissions,
the build order, runnable setup scripts, a ready-to-install custom app skeleton, and the prompts.

---

## 1. Contents

```text
its-erp-handoff/
├── README.md                       ← start here
├── CLAUDE.md                       ← project rules Claude Code loads every session
├── scripts/                        ← run these, in order
│   ├── 01-setup-bench.sh           ← bench + site + ERPNext + Frappe HR + Raven (idempotent)
│   ├── 02-install-its-erp.sh       ← installs the its_erp app skeleton from app/its_erp
│   ├── 03-load-handoff.sh          ← copies CLAUDE.md, docs/, design/ into the bench
│   ├── fresh-site-check.sh         ← proves a clean install works (definition of done)
│   └── test.sh                     ← runs the its_erp test suite
├── app/its_erp/                    ← installable Frappe app skeleton (hooks, modules, setup stubs)
├── docs/
│   ├── 01-product-spec.md          ← what the ERP is, users, modules, workflows, business rules
│   ├── 02-architecture.md          ← stack, app layout, data model, hooks, APIs, security
│   ├── 03-design-system.md         ← colours, type, components, RTL, accessibility, Tailwind theme
│   ├── 04-screens.md               ← each screen: data, states, interactions, acceptance criteria
│   ├── 05-roles-permissions.md     ← roles, access matrix, record rules, chat channels, test users
│   ├── 06-build-order.md           ← build steps, user stories, open questions
│   ├── 07-claude-code-prompts.md   ← master prompt + step prompts
│   └── adr/                        ← architecture decision records
└── design/
    ├── prototype/                  ← the design prototype source (*.dc.html) + how to read it
    └── assets/itsystems-logo.png
```

## 2. Run it

Prerequisites on your computer: Docker Desktop (8 GB RAM or more for Docker), VS Code with the
Dev Containers extension, Git, and Claude Code.

```bash
# 1) Get the official Frappe dev container and open it
git clone https://github.com/frappe/frappe_docker.git
cd frappe_docker
cp -R devcontainer-example .devcontainer
cp -R development/vscode-example development/.vscode
code .        # VS Code → "Dev Containers: Reopen in Container"

# 2) Inside the container terminal (put this pack somewhere the container can see,
#    e.g. frappe_docker/development/its-erp-handoff)
cd /workspace/development/its-erp-handoff
bash scripts/01-setup-bench.sh        # first run takes a while
bash scripts/02-install-its-erp.sh
bash scripts/03-load-handoff.sh

# 3) Start the site in one terminal …
cd /workspace/development/frappe-bench && bench start
#    … and Claude Code in a second terminal, from the bench root
cd /workspace/development/frappe-bench && claude
```

Open http://development.localhost:8000 (user `Administrator`, password `admin` — development
only). Then paste the **master prompt** from `docs/07-claude-code-prompts.md`.

Settings you can override when running the scripts (environment variables): `SITE`,
`ADMIN_PASSWORD`, `DB_ROOT_PASSWORD`, `FRAPPE_BRANCH`, `ERPNEXT_BRANCH`, `HRMS_BRANCH`,
`RAVEN_BRANCH`, `BENCH_DIR`.

## 3. Assumptions to confirm before building

Claude Code follows these files literally. If any assumption is wrong, change the docs first.

| Assumption | Where it is used |
| --- | --- |
| Platform is Frappe Framework v16 + ERPNext v16 | ADR-001, everywhere |
| First build covers Service delivery, IT support, HR core, Approvals, ITS Connect, Home dashboard | 06-build-order |
| Team chat is Raven, not Microsoft Teams | ADR-003 |
| Development runs locally in Docker; hosting is decided separately | 02-architecture §9 |
| All development data is fictional | CLAUDE.md |

> Claude Code cannot open claude.ai links, so everything it needs is inside this pack.
