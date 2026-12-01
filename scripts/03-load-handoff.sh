#!/usr/bin/env bash
# Copies CLAUDE.md, docs/, design/ and scripts/ into the bench root, where Claude Code runs.
# Existing files in the bench are kept (Claude Code may have updated them); use FORCE=1 to overwrite.
set -euo pipefail

HANDOFF_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BENCH_DIR="${BENCH_DIR:-/workspace/development/frappe-bench}"
FORCE="${FORCE:-0}"

[ -d "$BENCH_DIR/apps/frappe" ] || { echo "No bench at $BENCH_DIR" >&2; exit 1; }

copy() {  # relative path
  local src="$HANDOFF_DIR/$1" dst="$BENCH_DIR/$1"
  if [ -d "$src" ]; then
    mkdir -p "$dst"
    if [ "$FORCE" = "1" ]; then cp -R "$src/." "$dst/"; else cp -Rn "$src/." "$dst/"; fi
  else
    if [ "$FORCE" = "1" ] || [ ! -e "$dst" ]; then cp "$src" "$dst"; else echo "kept existing $1"; fi
  fi
}

copy CLAUDE.md
copy README.md
copy docs
copy design
copy scripts
chmod +x "$BENCH_DIR"/scripts/*.sh

cat <<EOF

Loaded into $BENCH_DIR. Now:
  Terminal 1:  cd $BENCH_DIR && bench start
  Terminal 2:  cd $BENCH_DIR && claude
Then paste the master prompt from docs/07-claude-code-prompts.md (Option A).
EOF
