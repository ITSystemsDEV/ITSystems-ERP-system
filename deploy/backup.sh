#!/usr/bin/env bash
# Nightly backup (00-technical-plan.md §4.5). Run by root's cron on the ERP server:
#   0 1 * * *  /opt/its-erp/deploy/backup.sh >> /var/log/its-erp-backup.log 2>&1
# 1. bench backup (database + files) inside the backend container
# 2. copy to BACKUP_DIR (NAS mount), keep 14 daily + 8 weekly
# 3. optional encrypted off-site copy with restic (RESTIC_REPOSITORY in .env)
set -euo pipefail
cd "$(dirname "$0")"
set -a; . ./.env; set +a
BACKUP_DIR="${BACKUP_DIR:-/srv/backups/its-erp}"
STAMP="$(date +%Y%m%d-%H%M%S)"
CONTAINER_BACKUPS="/home/frappe/frappe-bench/sites/$SITE_NAME/private/backups"

echo "[$(date -Is)] backup start"
docker compose exec -T backend bench --site "$SITE_NAME" backup --with-files --compress
mkdir -p "$BACKUP_DIR/daily/$STAMP"
docker compose cp "backend:$CONTAINER_BACKUPS/." "$BACKUP_DIR/daily/$STAMP/"
# Bench keeps its own copies inside the site; trim them so the sites volume does not grow.
docker compose exec -T backend find "$CONTAINER_BACKUPS" -type f -mtime +2 -delete

if [ "$(date +%u)" = "7" ]; then
  mkdir -p "$BACKUP_DIR/weekly"
  cp -a "$BACKUP_DIR/daily/$STAMP" "$BACKUP_DIR/weekly/$STAMP"
fi
ls -1dt "$BACKUP_DIR"/daily/*/ | tail -n +15 | xargs -r rm -rf
ls -1dt "$BACKUP_DIR"/weekly/*/ 2>/dev/null | tail -n +9 | xargs -r rm -rf

if [ -n "${RESTIC_REPOSITORY:-}" ]; then
  export RESTIC_REPOSITORY RESTIC_PASSWORD
  restic cat config >/dev/null 2>&1 || restic init
  restic backup "$BACKUP_DIR/daily/$STAMP" --tag its-erp
  restic forget --tag its-erp --keep-daily 30 --prune
fi
echo "[$(date -Is)] backup done: $BACKUP_DIR/daily/$STAMP"
