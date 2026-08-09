#!/usr/bin/env bash
# PreToolUse hook: Block destructive Bash commands.
# Guards against accidental root deletion, force pushes, SQL drops, and cloud resource deletion.
# Complements block_prod_ddl.sh: that hook protects named prod datasets; this one blocks
# whole classes of destructive operations regardless of target.

set -uo pipefail
# Avoid set -e: unhandled non-zero exits (e.g. grep no-match) surface as hook errors in Claude Code.
trap 'exit 0' ERR

TOOL_INPUT=$(cat)

# Extract the command from the tool input
COMMAND=$(echo "$TOOL_INPUT" | jq -r '.tool_input.command // empty' 2>/dev/null)

# If no command found, allow
[ -z "$COMMAND" ] && exit 0

# Lowercase version for case-insensitive checks
COMMAND_LOWER=$(echo "$COMMAND" | tr '[:upper:]' '[:lower:]')

# --- Destructive filesystem operations ---

# Block rm -rf / or rm -rf ~ (root/home wipe) but allow rm -rf on specific subdirs
if echo "$COMMAND" | grep -qE 'rm\s+(-[a-zA-Z]*f[a-zA-Z]*\s+)*-[a-zA-Z]*r[a-zA-Z]*\s+(/|~)\s*$' ||
   echo "$COMMAND" | grep -qE 'rm\s+(-[a-zA-Z]*r[a-zA-Z]*\s+)*-[a-zA-Z]*f[a-zA-Z]*\s+(/|~)\s*$' ||
   echo "$COMMAND" | grep -qE 'rm\s+-rf\s+(/|~)\s*$'; then
  echo "BLOCKED: Refusing to delete root (/) or home (~) directory."
  echo "Command: $COMMAND"
  exit 2
fi

# --- Destructive SQL operations ---

# Check for DROP TABLE, DROP DATABASE, DROP SCHEMA, TRUNCATE TABLE as standalone keywords
# (not inside comments or quoted strings — best effort)
if echo "$COMMAND_LOWER" | grep -qE '\b(drop\s+(table|database|schema)|truncate\s+table)\b'; then
  echo "BLOCKED: Destructive SQL operation detected (DROP/TRUNCATE)."
  echo "Ask the user to confirm and run it themselves."
  echo "Command: $COMMAND"
  exit 2
fi

# --- Destructive git operations ---

# Block git push --force / git push -f (--force-with-lease is allowed)
if echo "$COMMAND" | grep -qE 'git\s+push\s+.*--force(\s|$)' ||
   echo "$COMMAND" | grep -qE 'git\s+push\s+.*\s-f(\s|$)'; then
  echo "BLOCKED: Force push is not allowed. Use a regular push or ask the user to confirm."
  echo "Command: $COMMAND"
  exit 2
fi

# Block git reset --hard
if echo "$COMMAND" | grep -qE 'git\s+reset\s+.*--hard'; then
  echo "BLOCKED: git reset --hard is destructive. Consider a safer alternative."
  echo "Command: $COMMAND"
  exit 2
fi

# Block git clean -f
if echo "$COMMAND" | grep -qE 'git\s+clean\s+.*-[a-zA-Z]*f'; then
  echo "BLOCKED: git clean -f is destructive. Consider a safer alternative."
  echo "Command: $COMMAND"
  exit 2
fi

# --- Destructive cloud operations ---

# Block bq rm (BigQuery delete)
if echo "$COMMAND" | grep -qE '\bbq\s+rm\b'; then
  echo "BLOCKED: bq rm (BigQuery delete) is not allowed without explicit user confirmation."
  echo "Command: $COMMAND"
  exit 2
fi

# Block gsutil rm -r (GCS recursive delete)
if echo "$COMMAND" | grep -qE '\bgsutil\s+.*rm\s+.*-r\b' ||
   echo "$COMMAND" | grep -qE '\bgsutil\s+.*rm\s+-r\b'; then
  echo "BLOCKED: gsutil rm -r (recursive GCS delete) is not allowed."
  echo "Command: $COMMAND"
  exit 2
fi

# Block gcloud ... delete
if echo "$COMMAND" | grep -qE '\bgcloud\s+.*\bdelete\b'; then
  echo "BLOCKED: gcloud delete operations are not allowed without explicit user confirmation."
  echo "Command: $COMMAND"
  exit 2
fi

# All checks passed — allow
exit 0
