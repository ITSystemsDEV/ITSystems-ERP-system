#!/usr/bin/env bash
# Runs the its_erp test suite on the dev site. Extra arguments go to `bench run-tests`,
# e.g.  bash scripts/test.sh --module its_erp.its_service_delivery.services.test_coverage
set -euo pipefail
BENCH_DIR="${BENCH_DIR:-/workspace/development/frappe-bench}"
SITE="${SITE:-development.localhost}"
cd "$BENCH_DIR"
bench --site "$SITE" set-config allow_tests true >/dev/null
bench --site "$SITE" run-tests --app its_erp "$@"
