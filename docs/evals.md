# Evaluating skills

CI validates that a skill is *well-formed* — frontmatter present, services declared,
scripts it references actually exist. None of that tells you the skill **works**: that
Claude reaches for it on the prompts it should, and that the output is right when it does.

Those are two separate questions, and both are answered the same way — by baseline
comparison. Run a realistic prompt in a fresh session with the skill available, run it
again with the skill disabled, and compare. A fresh session matters: leftover context
from authoring the skill masks gaps in the instructions you actually wrote.

## Where test cases live

Each skill's cases live in `evals/evals.json` inside the skill directory:

```json
{
  "skill_name": "audit-record-history",
  "evals": [
    {
      "id": 1,
      "prompt": "why was record 105383488 denied?",
      "expected_output": "Three separate blocks: verdict, upstream context, interpretation guide.",
      "assertions": [
        "The response contains a VERDICT section sourced from the history table",
        "The original decision reason excludes any terminal placeholder value"
      ]
    }
  ]
}
```

`prompt` and `expected_output` are written first. **Assertions come after the first
run** — you usually don't know what "good" looks like until you've seen the skill produce
something.

Seeded so far: [`audit-record-history`](../.claude/skills/audit-record-history/evals/evals.json),
[`data-run-query`](../.claude/skills/data-run-query/evals/evals.json),
[`pipeline-health-check`](../.claude/skills/pipeline-health-check/evals/evals.json).

## Running them

Install the official plugin, then ask Claude to evaluate a skill:

```
/plugin marketplace add anthropics/claude-plugins-official
/plugin install skill-creator@claude-plugins-official
```

> evaluate my audit-record-history skill with skill-creator

It spawns a subagent per case so each run starts clean, grades every assertion with
evidence, and aggregates pass rate, tokens, and duration for with-skill versus
without-skill into `benchmark.json`. Results land in a sibling `<skill>-workspace/`
directory, which is gitignored — those are results, not source.

The `delta` in the benchmark is the number that matters: it tells you what the skill
costs (time, tokens) against what it buys (pass rate). A skill that adds 13 seconds for
50 points of pass rate is worth it; one that doubles token usage for two points is not.

## Writing assertions that earn their place

Good ones are verifiable and specific: *"The output file is valid JSON"*, *"Passing
checks are collapsed into counts"*. Weak ones are vague (*"the output is good"*) or
brittle (*"uses exactly the phrase Total Revenue: $X"* — correct output with different
wording would fail).

Not everything needs one. Writing style, structure, whether the output "feels right" —
those are for human review. Reserve assertions for what can be checked objectively.

Two failure modes to watch for when reading results:

- **Assertions that pass in both configurations** tell you nothing — the model handles
  that fine without the skill. They inflate the with-skill pass rate. Remove them.
- **Assertions that fail in both** mean the assertion is broken, the case is too hard, or
  it's checking the wrong thing. Fix before the next iteration.

The interesting ones are those that pass *with* the skill and fail *without* — that's
where the skill is doing real work. Understand why, then generalize it.

## Which skills are worth evaluating

Not all 51. Prioritize:

1. **Skills that encode a discipline**, where the failure mode is subtle rather than
   loud — `audit-record-history` returning a plausible answer from the wrong column is
   worse than it erroring out.
2. **Skills with destructive or expensive paths** — `data-run-query` and
   `review-data-change` need to refuse the things they're supposed to refuse.
3. **Skills whose description keeps mis-triggering.** skill-creator can generate
   should-trigger and should-not-trigger prompts, measure the hit rate, and propose
   description edits. That's the fix for a skill that fires on the wrong requests.

A thin `connection-*` wrapper around a CLI does not need an eval suite.
