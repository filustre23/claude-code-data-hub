#!/usr/bin/env bash
# SessionStart hook: count available project memory files and prompt the user.
# Scans both shared (memory/) and personal ($PERSONAL_MEMORY_DIR). Memory is
# opt-in — this hook counts files, it never loads them.

set -uo pipefail
# Avoid set -e: unhandled non-zero exits (e.g. grep no-match) surface as hook errors.
trap 'exit 0' ERR

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SHARED_DIR="$REPO_DIR/memory"

# Personal memory directory from env (set via settings.local.json "env")
PERSONAL_DIR=""
if [ -n "${PERSONAL_MEMORY_DIR:-}" ]; then
  PERSONAL_DIR="${PERSONAL_MEMORY_DIR/#\~/$HOME}"
fi

count=0

if [ -d "$SHARED_DIR" ]; then
  for d in "$SHARED_DIR"/*/; do
    [ -f "$d/PROJECT.md" ] && count=$((count + 1))
  done
fi

if [ -n "$PERSONAL_DIR" ] && [ -d "$PERSONAL_DIR" ]; then
  for d in "$PERSONAL_DIR"/*/; do
    [ -f "$d/PROJECT.md" ] && count=$((count + 1))
  done
fi

if [ "$count" -gt 0 ]; then
  echo "$count project memories available. Start fresh or /load-memory to load."
else
  echo "No project memories found. Use /load-memory after creating some."
fi
