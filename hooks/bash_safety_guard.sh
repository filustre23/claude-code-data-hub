#!/usr/bin/env bash
# PreToolUse hook: Block destructive Bash commands.
# Guards against accidental root deletion, force pushes, SQL drops, and cloud
# resource deletion. Exit 2 blocks the tool call; stderr is fed back to Claude.

set -uo pipefail
# Avoid set -e: unhandled non-zero exits (e.g. grep no-match) surface as hook errors.
trap 'exit 0' ERR

TOOL_INPUT=$(cat)

COMMAND=$(echo "$TOOL_INPUT" | jq -r '.tool_input.command // empty' 2>/dev/null)
[ -z "$COMMAND" ] && exit 0

COMMAND_LOWER=$(echo "$COMMAND" | tr '[:upper:]' '[:lower:]')

block() {
  echo "BLOCKED: $1"
  echo "Command: $COMMAND"
  exit 2
}

# --- Destructive filesystem operations ---
# Block a recursive force delete of / or ~ ; deleting specific subdirs stays allowed.
if echo "$COMMAND" | grep -qE 'rm\s+(-[a-zA-Z]*f[a-zA-Z]*\s+)*-[a-zA-Z]*r[a-zA-Z]*\s+(/|~)\s*$' ||
   echo "$COMMAND" | grep -qE 'rm\s+(-[a-zA-Z]*r[a-zA-Z]*\s+)*-[a-zA-Z]*f[a-zA-Z]*\s+(/|~)\s*$'; then
  block "refusing to delete the root (/) or home (~) directory."
fi

# --- Destructive SQL / DDL operations ---
# Carve-out: allow destructive DDL only when the command explicitly names a
# non-production target. Anything that does not name one stays blocked.
IS_NONPROD=0
if echo "$COMMAND_LOWER" | grep -qE -- '--(target|environment|profile)[= ]+(dev|qa|uat|test|staging|sandbox)\b'; then
  IS_NONPROD=1
fi

if [ "$IS_NONPROD" -eq 0 ] &&
   echo "$COMMAND_LOWER" | grep -qE '\b(drop\s+(table|database|schema)|truncate\s+table)\b'; then
  block "destructive SQL detected (DROP/TRUNCATE). Allowed only when the command explicitly targets a non-prod environment via --target/--environment/--profile of dev|qa|uat|test|staging|sandbox."
fi

# --- Destructive git operations ---
# --force-with-lease is deliberately still allowed.
if echo "$COMMAND" | grep -qE 'git\s+push\s+.*--force(\s|$)' ||
   echo "$COMMAND" | grep -qE 'git\s+push\s+.*\s-f(\s|$)'; then
  block "force push is not allowed. Use a regular push, --force-with-lease, or ask the user to confirm."
fi

if echo "$COMMAND" | grep -qE 'git\s+reset\s+.*--hard'; then
  block "a hard reset discards uncommitted work. Consider a safer alternative."
fi

if echo "$COMMAND" | grep -qE 'git\s+clean\s+.*-[a-zA-Z]*f'; then
  block "a forced git clean deletes untracked files. Consider a safer alternative."
fi

# --- Destructive cloud operations ---
if echo "$COMMAND" | grep -qE '\bbq\s+rm\b'; then
  block "bq rm (BigQuery delete) needs explicit user confirmation."
fi

if echo "$COMMAND" | grep -qE '\bgsutil\s+.*rm\s+.*-r\b' ||
   echo "$COMMAND" | grep -qE '\bgcloud\s+storage\s+rm\s+.*-r\b'; then
  block "recursive object-store delete is not allowed."
fi

if echo "$COMMAND" | grep -qE '\bgcloud\s+.*\bdelete\b'; then
  block "gcloud delete operations need explicit user confirmation."
fi

if echo "$COMMAND" | grep -qE '\baws\s+s3\s+rm\s+.*--recursive\b' ||
   echo "$COMMAND" | grep -qE '\baws\s+s3\s+rb\b'; then
  block "recursive S3 delete / bucket removal is not allowed."
fi

exit 0
