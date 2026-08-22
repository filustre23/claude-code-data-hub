#!/usr/bin/env bash
# Smoke test: every skill's SKILL.md opens with YAML frontmatter carrying a `name`
# matching its directory and a non-empty single-line `description`.
#
# The description is the only part of a skill the model sees before the skill is
# invoked, so it is load-bearing: a missing or unusable one breaks discovery.
#
# Usage: bash tests/test_frontmatter.sh

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILLS_DIR="$REPO_ROOT/.claude/skills"

PASS=0
FAIL=0

pass() { PASS=$((PASS + 1)); echo "  PASS: $1"; }
fail() { FAIL=$((FAIL + 1)); echo "  FAIL: $1"; }

echo "=== Skill frontmatter validation ==="

for dir in "$SKILLS_DIR"/*/; do
  name=$(basename "$dir")
  f="$dir/SKILL.md"

  if [[ ! -s "$f" ]]; then
    fail "$name — missing or empty SKILL.md"
    continue
  fi

  if [[ "$(head -1 "$f")" != "---" ]]; then
    fail "$name — SKILL.md must open with YAML frontmatter ('---')"
    continue
  fi

  closing_line=$(awk 'NR>1 && /^---$/{print NR; exit}' "$f")
  if [[ -z "$closing_line" ]]; then
    fail "$name — missing closing '---'"
    continue
  fi

  frontmatter=$(sed -n "2,$((closing_line - 1))p" "$f")

  fm_name=$(echo "$frontmatter" | grep -E '^name:' | head -1 | sed 's/^name:[[:space:]]*//')
  if [[ -z "$fm_name" ]]; then
    fail "$name — missing required field 'name'"
    continue
  fi
  if [[ "$fm_name" != "$name" ]]; then
    fail "$name — frontmatter name '$fm_name' does not match directory name"
    continue
  fi

  description=$(echo "$frontmatter" | grep -E '^description:' | head -1 | sed 's/^description:[[:space:]]*//')
  description="${description%\"}"
  description="${description#\"}"
  if [[ -z "$description" ]]; then
    fail "$name — missing required field 'description'"
    continue
  fi
  if [[ ${#description} -lt 20 ]]; then
    fail "$name — description too short to be useful for discovery"
    continue
  fi

  # requires: must be an inline list so test_integrity.sh can parse it
  if echo "$frontmatter" | grep -qE '^requires:' &&
     ! echo "$frontmatter" | grep -qE '^requires:[[:space:]]*\[[^]]*\]'; then
    fail "$name — 'requires' must be an inline list, e.g. requires: [bigquery]"
    continue
  fi

  # The body must actually say something — a title or an instructions section
  if ! grep -qE '^## (Instructions|Usage)' "$f" && ! grep -qE '^# ' "$f"; then
    fail "$name — body has no heading; expected '## Instructions' or a title"
    continue
  fi

  pass "$name"
done

echo ""
echo "=== Results: $PASS passed, $FAIL failed ==="
[[ $FAIL -eq 0 ]] && exit 0 || exit 1
