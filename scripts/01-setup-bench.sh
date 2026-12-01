#!/usr/bin/env bash
# Creates (or completes) the Frappe bench, the dev site, and installs ERPNext, Frappe HR and Raven.
# Run INSIDE the frappe_docker devcontainer. Safe to run again: finished steps are skipped.
set -euo pipefail

DEV_ROOT="${DEV_ROOT:-/workspace/development}"
BENCH_DIR="${BENCH_DIR:-$DEV_ROOT/frappe-bench}"
SITE="${SITE:-development.localhost}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:-admin}"        # development only
DB_ROOT_PASSWORD="${DB_ROOT_PASSWORD:-123}"      # frappe_docker devcontainer default
FRAPPE_BRANCH="${FRAPPE_BRANCH:-version-16}"
ERPNEXT_BRANCH="${ERPNEXT_BRANCH:-version-16}"
HRMS_BRANCH="${HRMS_BRANCH:-version-16}"
RAVEN_BRANCH="${RAVEN_BRANCH:-main}"             # check Raven's README for the Frappe v16 branch

step() { printf '\n\033[1;34m==> %s\033[0m\n' "$*"; }
die()  { printf '\n\033[1;31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }

command -v bench >/dev/null || die "bench not found. Run this inside the frappe_docker devcontainer."

step "Bench at $BENCH_DIR (frappe $FRAPPE_BRANCH)"
if [ ! -d "$BENCH_DIR/apps/frappe" ]; then
  cd "$(dirname "$BENCH_DIR")"
  bench init --skip-redis-config-generation --frappe-branch "$FRAPPE_BRANCH" "$(basename "$BENCH_DIR")"
else
  echo "exists, skipping"
fi
cd "$BENCH_DIR"

step "Bench config for the devcontainer services"
bench set-config -g db_host mariadb
bench set-config -g redis_cache redis://redis-cache:6379
bench set-config -g redis_queue redis://redis-queue:6379
bench set-config -g redis_socketio redis://redis-queue:6379

get_app() {  # name url branch
  local name="$1" url="$2" branch="$3"
  if [ -d "apps/$name" ]; then
    echo "$name already in apps/, skipping download"
  else
    bench get-app --branch "$branch" "$url" \
      || die "could not get $name on branch '$branch'. Set ${name^^}_BRANCH to a branch compatible with Frappe $FRAPPE_BRANCH and rerun."
  fi
}

step "Downloading apps"
get_app erpnext https://github.com/frappe/erpnext "$ERPNEXT_BRANCH"
get_app hrms    https://github.com/frappe/hrms "$HRMS_BRANCH"
get_app raven   https://github.com/The-Commit-Company/raven "$RAVEN_BRANCH"

step "Site $SITE"
if [ ! -d "sites/$SITE" ]; then
  bench new-site "$SITE" \
    --db-root-password "$DB_ROOT_PASSWORD" \
    --admin-password "$ADMIN_PASSWORD" \
    --mariadb-user-host-login-scope=%
else
  echo "exists, skipping"
fi
bench --site "$SITE" set-config developer_mode 1
bench --site "$SITE" set-config allow_tests true
bench use "$SITE"

install_app() {
  if bench --site "$SITE" list-apps 2>/dev/null | grep -qw "$1"; then
    echo "$1 already installed on $SITE"
  else
    bench --site "$SITE" install-app "$1"
  fi
}

step "Installing apps on $SITE (erpnext → hrms → raven)"
install_app erpnext
install_app hrms
install_app raven

step "Migrate and build"
bench --site "$SITE" migrate
bench build

step "Done"
bench version
cat <<EOF

Next:
  bash $(dirname "$0")/02-install-its-erp.sh
Then in a separate terminal:  cd $BENCH_DIR && bench start
Open http://$SITE:8000  (Administrator / $ADMIN_PASSWORD) and complete the setup wizard with a
FICTIONAL company, e.g. "Demo IT Services", country Egypt, currency EGP.
EOF
