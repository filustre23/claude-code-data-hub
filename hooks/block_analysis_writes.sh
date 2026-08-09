#!/usr/bin/env bash
# PreToolUse hook: Block analysis/validation/report files from being written to this repo.
# Analysis output should go to the user's personal directory (~/ or additionalDirectories).

set -uo pipefail
# Avoid set -e: unhandled non-zero exits (e.g. grep no-match) surface as hook errors in Claude Code.
trap 'exit 0' ERR

TOOL_INPUT=$(cat)
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Extract the file path from the tool input
FILE_PATH=$(echo "$TOOL_INPUT" | jq -r '.tool_input.file_path // .tool_input.command // empty' 2>/dev/null)

# If no file path found, allow
[ -z "$FILE_PATH" ] && exit 0

# Resolve to absolute path
if [[ "$FILE_PATH" == /* ]]; then
  ABS_PATH="$FILE_PATH"
else
  ABS_PATH="$REPO_DIR/$FILE_PATH"
fi

# Only check files inside this repo
case "$ABS_PATH" in
  "$REPO_DIR"/*) ;;
  *) exit 0 ;;
esac

# Get the relative path within the repo
REL_PATH="${ABS_PATH#$REPO_DIR/}"

# Allow known repo directories (hooks, .claude, memory, catalog, docs, etc.)
case "$REL_PATH" in
  hooks/*|.claude/*|memory/*|catalog/*|docs/*|mcp_servers/*|tests/*|pyproject.toml|CLAUDE.md|README.md|.gitignore) exit 0 ;;
esac

# Block analysis/validation/report files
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
  # Use bash pattern matching
  if [[ "$BASENAME" == $pattern ]]; then
    echo "BLOCKED: Analysis/report files should not be written to this repo."
    echo "Write to your personal directory instead (e.g., ~/Documents/analysis/ or a project-specific folder)."
    echo "File: $REL_PATH"
    echo "Pattern matched: $pattern"
    exit 2
  fi
done

exit 0
