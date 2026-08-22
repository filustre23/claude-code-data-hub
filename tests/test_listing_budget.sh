#!/usr/bin/env bash
# Guard the skill-listing context budget.
#
# Claude Code loads every skill's name + description at startup so the model knows
# what exists. That listing is budgeted at ~1% of the context window (default), and
# when it overflows Claude Code SILENTLY DROPS descriptions — starting with the
# skills you invoke least. A skill with no description in the listing is a skill the
# model can't match a request against, so the failure is invisible: nothing errors,
# the skill just stops getting picked.
#
# This test estimates the listing size and fails before that happens.
#
# Skills with `disable-model-invocation: true` contribute their name only — they are
# never model-matched, so Claude Code doesn't need their description in the listing.
#
# Usage: bash tests/test_listing_budget.sh

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILLS_DIR="$REPO_ROOT/.claude/skills"

# Budget for the smallest context window we expect people to run: 1% of 200k tokens.
BUDGET_TOKENS=2000
# Warn well before the cliff, since overflow is silent.
WARN_FRACTION=85
# Rough chars-per-token for English prose.
CHARS_PER_TOKEN=4
# Per-description ceiling (see .claude/rules/skills.md).
MAX_DESC_CHARS=180

total_chars=0
skill_count=0
manual_count=0
over_long=()

for dir in "$SKILLS_DIR"/*/; do
  name=$(basename "$dir")
  f="$dir/SKILL.md"
  [ -f "$f" ] || continue
  skill_count=$((skill_count + 1))

  desc=$(grep -m1 '^description:' "$f" | sed 's/^description:[[:space:]]*//')
  desc="${desc%\"}"
  desc="${desc#\"}"

  if grep -q '^disable-model-invocation:[[:space:]]*true' "$f"; then
    manual_count=$((manual_count + 1))
    total_chars=$((total_chars + ${#name}))
    continue
  fi

  total_chars=$((total_chars + ${#name} + ${#desc}))
  if [ ${#desc} -gt "$MAX_DESC_CHARS" ]; then
    over_long+=("$name (${#desc} chars)")
  fi
done

est_tokens=$((total_chars / CHARS_PER_TOKEN))
pct=$((est_tokens * 100 / BUDGET_TOKENS))

echo "=== Skill listing budget ==="
echo "  skills            : $skill_count ($manual_count manual-only, name in listing without description)"
echo "  listing size      : $total_chars chars ~= $est_tokens tokens"
echo "  budget (1% of 200k): $BUDGET_TOKENS tokens"
echo "  usage             : ${pct}%"
echo ""

status=0

if [ ${#over_long[@]} -gt 0 ]; then
  echo "  Descriptions over $MAX_DESC_CHARS chars:"
  for s in "${over_long[@]}"; do echo "    - $s"; done
  echo ""
fi

if [ "$pct" -ge 100 ]; then
  echo "  FAIL: the listing exceeds its budget. Claude Code will drop descriptions,"
  echo "        starting with the least-used skills, and those skills will stop"
  echo "        matching requests. Trim descriptions, mark rarely-used skills"
  echo "        disable-model-invocation, or raise skillListingBudgetFraction."
  status=1
elif [ "$pct" -ge "$WARN_FRACTION" ]; then
  echo "  WARN: over ${WARN_FRACTION}% of budget. Trim descriptions before adding skills."
else
  echo "  PASS: comfortably within budget."
fi

echo ""
echo "  Verify against the real number with /doctor, or the Skills row in /context."
exit $status
