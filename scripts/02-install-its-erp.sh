#!/usr/bin/env bash
# Installs the its_erp app skeleton (from app/its_erp in this pack) into the bench and the site.
# Never overwrites an existing apps/its_erp, so it is safe to rerun after development has started.
set -euo pipefail

HANDOFF_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BENCH_DIR="${BENCH_DIR:-/workspace/development/frappe-bench}"
SITE="${SITE:-development.localhost}"

step() { printf '\n\033[1;34m==> %s\033[0m\n' "$*"; }
die()  { printf '\n\033[1;31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }

[ -d "$BENCH_DIR/apps/frappe" ] || die "No bench at $BENCH_DIR. Run 01-setup-bench.sh first."
cd "$BENCH_DIR"

step "Copying app skeleton"
if [ -d apps/its_erp ]; then
  echo "apps/its_erp already exists, leaving it untouched"
else
  cp -R "$HANDOFF_DIR/app/its_erp" apps/its_erp
  (
    cd apps/its_erp
    git init -q
    git config user.name  >/dev/null 2>&1 || git config user.name  "ITS ERP Developer"
    git config user.email >/dev/null 2>&1 || git config user.email "erp-dev@example.com"
    git add -A
    git commit -qm "chore: its_erp app skeleton"
  )
  echo "created apps/its_erp (git initialised)"
fi

step "Installing Python package into the bench environment"
./env/bin/python -m pip install -q -e apps/its_erp

step "Registering app in sites/apps.txt"
if grep -qx "its_erp" sites/apps.txt; then
  echo "already registered"
else
  [ -n "$(tail -c1 sites/apps.txt)" ] && echo >> sites/apps.txt
  echo "its_erp" >> sites/apps.txt
fi

step "Installing its_erp on $SITE"
if bench --site "$SITE" list-apps 2>/dev/null | grep -qw its_erp; then
  echo "already installed"
else
  bench --site "$SITE" install-app its_erp
fi
bench --site "$SITE" migrate

step "Smoke test"
bench --site "$SITE" set-config allow_tests true
bench --site "$SITE" run-tests --app its_erp

echo
echo "its_erp is installed. Next: bash $HANDOFF_DIR/scripts/03-load-handoff.sh"
