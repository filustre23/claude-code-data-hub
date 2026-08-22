#!/usr/bin/env bash
# Referential integrity tests for the Data Claude Hub.
# Validates that skills, hooks, and config files are internally consistent.

set -euo pipefail

PASS=0
FAIL=0

pass() { echo "  PASS: $1"; PASS=$((PASS + 1)); }
fail() { echo "  FAIL: $1"; FAIL=$((FAIL + 1)); }

echo "=== Hub Integrity Tests ==="
echo ""

# --- No custom sub-agent definitions ---
echo "Architecture:"
if [ -d ".claude/agents" ]; then
  fail ".claude/agents/ exists — this hub uses skills plus Claude Code's built-in sub-agents"
else
  pass "no custom sub-agent definitions"
fi
echo ""

# --- Skill directories ---
echo "Skills:"
SKILL_COUNT=0
for dir in .claude/skills/*/; do
  name=$(basename "$dir")
  SKILL_COUNT=$((SKILL_COUNT + 1))
  if [ -f "$dir/SKILL.md" ] && [ -s "$dir/SKILL.md" ]; then
    pass "$name has SKILL.md"
  else
    fail "$name missing or empty SKILL.md"
  fi
done
echo "  ($SKILL_COUNT skills)"
echo ""

# --- Declared services must be known ---
# Every value in a skill's `requires:` list must appear here. Adding a service means
# adding it to this list and documenting its auth in docs/services.md.
echo "Service references:"
KNOWN_SERVICES="atlassian|bigquery|fhir|github|gitlab|langfuse|linear|looker|outlook|powerbi|s3|sharepoint|smartsheet|snowflake|sqlserver|teams|zephyr"
for file in .claude/skills/*/SKILL.md; do
  name=$(basename "$(dirname "$file")")
  if grep -qE '^requires:' "$file"; then
    services=$(grep -oE '^requires:[[:space:]]*\[.*\]' "$file" | grep -oE '\[.*\]' | tr -d '[]' | tr ',' '\n' | tr -d ' ')
    for svc in $services; do
      if echo "$svc" | grep -qE "^($KNOWN_SERVICES)$"; then
        pass "$name requires '$svc' (known service)"
      else
        fail "$name requires '$svc' (UNKNOWN service — add it to KNOWN_SERVICES and docs/services.md)"
      fi
    done
  fi
done
echo ""

# --- Hooks referenced by settings.json must exist ---
echo "Hook wiring:"
HOOK_REFS=$(grep -oE 'hooks/[a-z_]+\.sh' .claude/settings.json | sort -u)
for hook in $HOOK_REFS; do
  if [ -f "$hook" ]; then
    pass "settings.json references $hook (exists)"
  else
    fail "settings.json references $hook (MISSING)"
  fi
done
echo ""

# --- Skills must not reference scripts that don't exist ---
echo "Script references:"
MISSING_SCRIPTS=0
while IFS= read -r script; do
  if [ ! -f "$script" ]; then
    fail "a skill references $script, which does not exist"
    MISSING_SCRIPTS=1
  fi
done < <(grep -rhoE 'scripts/[a-z_]+\.(py|sh)' .claude/skills/ | sort -u)
if [ "$MISSING_SCRIPTS" -eq 0 ]; then
  pass "all referenced helper scripts exist"
fi
echo ""

# --- No company-identifying content (this repo is public) ---
echo "Scrub check:"
# Real infrastructure endpoints and internal names must never land here. Placeholder
# hosts under example.com / example.* are fine, hence the `example` exclusion.
LEAK_PATTERN='equiscript|eq-use1|data-eq-[0-9]|[a-z0-9]{10,}\.[a-z0-9-]+\.rds\.amazonaws\.com'
if grep -rniE "$LEAK_PATTERN" \
     --include='*.md' --include='*.py' --include='*.sh' --include='*.json' \
     .claude/ config/ docs/ hooks/ scripts/ memory/ README.md CLAUDE.md 2>/dev/null \
     | grep -viE 'example|LEAK_PATTERN'; then
  fail "company-identifying content found (see matches above)"
else
  pass "no company-identifying content"
fi
echo ""

# --- JSON validity ---
echo "Config files:"
if python3 -c "import json; json.load(open('.claude/settings.json'))" 2>/dev/null; then
  pass "settings.json is valid JSON"
else
  fail "settings.json is invalid JSON"
fi

if python3 -c "import json; json.load(open('.claude/settings.local.json.example'))" 2>/dev/null; then
  pass "settings.local.json.example is valid JSON"
else
  fail "settings.local.json.example is invalid JSON"
fi

if python3 -c "import json; json.load(open('config/sqlserver_hosts.example.json'))" 2>/dev/null; then
  pass "config/sqlserver_hosts.example.json is valid JSON"
else
  fail "config/sqlserver_hosts.example.json is invalid JSON"
fi
echo ""

# --- Memory template ---
echo "Memory:"
if [ -f "memory/TEMPLATE.md" ] && [ -s "memory/TEMPLATE.md" ]; then
  pass "memory/TEMPLATE.md exists"
else
  fail "memory/TEMPLATE.md missing or empty"
fi
echo ""

# --- Summary ---
echo "=== Results: $PASS passed, $FAIL failed ==="
if [ "$FAIL" -gt 0 ]; then
  exit 1
fi
