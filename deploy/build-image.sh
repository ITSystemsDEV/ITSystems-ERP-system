#!/usr/bin/env bash
# Builds the ERP image and tags it with the git commit.
#   bash deploy/build-image.sh     → its-erp:<commit> and its-erp:latest
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TAG="${TAG:-$(git -C "$ROOT" rev-parse --short HEAD)}"
FRAPPE_BRANCH="${FRAPPE_BRANCH:-version-16}"
docker build \
  --build-arg FRAPPE_BRANCH="$FRAPPE_BRANCH" \
  -f "$ROOT/deploy/Containerfile" \
  -t "its-erp:$TAG" -t "its-erp:latest" \
  "$ROOT"
echo "Built its-erp:$TAG. Set ERP_IMAGE_TAG=$TAG in deploy/.env to run it."
