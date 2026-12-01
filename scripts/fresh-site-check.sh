#!/usr/bin/env bash
# Definition-of-done check: a brand-new site must install every app plus its_erp, seed demo data
# and pass all its_erp tests with no manual steps. The temporary site is always removed.
set -euo pipefail
BENCH_DIR="${BENCH_DIR:-/workspace/development/frappe-bench}"
DB_ROOT_PASSWORD="${DB_ROOT_PASSWORD:-123}"
CHECK_SITE="check-$(date +%s).localhost"

cd "$BENCH_DIR"
cleanup() {
  echo "Removing $CHECK_SITE"
  bench drop-site "$CHECK_SITE" --force --no-backup --db-root-password "$DB_ROOT_PASSWORD" >/dev/null 2>&1 || true
}
trap cleanup EXIT

echo "==> Creating $CHECK_SITE"
bench new-site "$CHECK_SITE" --db-root-password "$DB_ROOT_PASSWORD" --admin-password admin \
  --mariadb-user-host-login-scope=%
bench --site "$CHECK_SITE" set-config allow_tests true

for app in erpnext hrms raven its_erp; do
  echo "==> install-app $app"
  bench --site "$CHECK_SITE" install-app "$app"
done

echo "==> Seeding fictional demo data"
bench --site "$CHECK_SITE" execute its_erp.setup.demo.seed

echo "==> Running its_erp tests"
bench --site "$CHECK_SITE" run-tests --app its_erp

echo
echo "PASS: fresh install, seed and tests all succeeded."
