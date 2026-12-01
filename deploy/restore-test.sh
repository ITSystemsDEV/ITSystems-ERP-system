#!/usr/bin/env bash
# Monthly restore test (00-technical-plan.md §4.5): restores the newest local backup into a
# throwaway site, migrates it, counts Issues, then drops the site.
#   sudo bash deploy/restore-test.sh
set -euo pipefail
cd "$(dirname "$0")"
set -a; . ./.env; set +a
BACKUP_DIR="${BACKUP_DIR:-/srv/backups/its-erp}"
TEST_SITE="restore-test.localhost"
LATEST="$(ls -1dt "$BACKUP_DIR"/daily/*/ | head -1)"
DB_FILE="$(basename "$(ls "$LATEST"/*-database.sql.gz | head -1)")"
PUB_FILE="$(ls "$LATEST"/*-files.tar* 2>/dev/null | grep -v private | head -1 || true)"
PRIV_FILE="$(ls "$LATEST"/*-private-files.tar* 2>/dev/null | head -1 || true)"

run() { docker compose exec -T backend "$@"; }

docker compose cp "$LATEST." backend:/tmp/restore
run bench new-site "$TEST_SITE" --mariadb-user-host-login-scope="%" \
  --db-root-password "$DB_ROOT_PASSWORD" --admin-password "$ADMIN_PASSWORD" --force
args=(--db-root-password "$DB_ROOT_PASSWORD" --force)
[ -n "$PUB_FILE" ] && args+=(--with-public-files "/tmp/restore/$(basename "$PUB_FILE")")
[ -n "$PRIV_FILE" ] && args+=(--with-private-files "/tmp/restore/$(basename "$PRIV_FILE")")
run bench --site "$TEST_SITE" restore "/tmp/restore/$DB_FILE" "${args[@]}"
run bench --site "$TEST_SITE" migrate
run bench --site "$TEST_SITE" execute frappe.db.count --args '["Issue"]'
run bench drop-site "$TEST_SITE" --db-root-password "$DB_ROOT_PASSWORD" --force --no-backup
run rm -rf /tmp/restore
echo "Restore test passed using $LATEST"
