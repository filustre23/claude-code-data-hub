#!/usr/bin/env bash
# PreToolUse hook: keep analysis/validation/report output out of this repo.
# The hub is a launchpad, not a scratch directory — analysis artifacts belong in
# the user's own project or analysis folder (see CLAUDE.md "Output Policy").

set -uo pipefail
# Avoid set -e: unhandled non-zero exits (e.g. grep no-match) surface as hook errors.
trap 'exit 0' ERR

TOOL_INPUT=$(cat)
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

FILE_PATH=$(echo "$TOOL_INPUT" | jq -r '.tool_input.file_path // empty' 2>/dev/null)
[ -z "$FILE_PATH" ] && exit 0

if [[ "$FILE_PATH" == /* ]]; then
  ABS_PATH="$FILE_PATH"
else
  ABS_PATH="$REPO_DIR/$FILE_PATH"
fi

# Only police files inside this repo; anywhere else is the user's business.
case "$ABS_PATH" in
  "$REPO_DIR"/*) ;;
  *) exit 0 ;;
esac

REL_PATH="${ABS_PATH#"$REPO_DIR"/}"

# Repo content directories are always writable.
case "$REL_PATH" in
  hooks/*|.claude/*|memory/*|catalog/*|docs/*|mcp_servers/*|tests/*|pyproject.toml|CLAUDE.md|README.md|.gitignore) exit 0 ;;
esac

BLOCKED_PATTERNS=(
  'validation_*'
  'VALIDATION_*'
  'MIGRATION_*'
  '*_report.md'
  '*_report.csv'
  '*_results.*'
  '*_comparison.*'
  '*_summary.*'
  'analysis_*'
  '*.log'
  'discover_*.py'
  'find_*.py'
  'compare_*.py'
  'validate_*.py'
)

BASENAME=$(basename "$REL_PATH")

for pattern in "${BLOCKED_PATTERNS[@]}"; do
  # shellcheck disable=SC2053  # intentional glob match, not a string compare
  if [[ "$BASENAME" == $pattern ]]; then
    echo "BLOCKED: analysis/report files should not be written to the hub repo."
    echo "Write to your own project or analysis directory instead (e.g. ~/Documents/analysis/)."
    echo "File: $REL_PATH"
    echo "Pattern matched: $pattern"
    exit 2
  fi
done

exit 0
