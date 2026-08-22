---
paths: [".claude/skills/**"]
---

Skill authoring conventions:

- Every `SKILL.md` opens with YAML frontmatter carrying at minimum `name` and
  `description`. `name` must match the directory name; `description` is one plain
  sentence — it is the only part of the skill the model sees until the skill is
  invoked, so write it as the retrieval surface, not as a title. Lead with the use
  case and use the words a person would actually say.
- **Watch the listing budget.** Claude Code loads every skill's name and description
  at startup and budgets that listing at ~1% of the context window. When it overflows,
  descriptions are silently dropped starting with the least-used skills. Keep
  descriptions under ~180 characters, and run `bash tests/test_listing_budget.sh` (or
  `/doctor`) after adding skills.
- `argument-hint` on every skill that takes arguments — it drives autocomplete, e.g.
  `[model-name]` or `[ticket | PR/MR url | branch | local]`.
- `allowed-tools` pre-approves tools for the turn that invokes the skill, bypassing the
  permission prompt. **List read-only invocations only.** `Bash(bq query *)` is fine;
  anything that writes, deletes, or runs arbitrary DDL must keep prompting. The grant
  is not a restriction — every other tool stays callable — so treat it purely as
  friction removal for the safe path.
- `context: fork` + `agent: Explore` runs a skill in an isolated sub-agent so its file
  reading never enters the main session. Use it for read-only research and diagnostics.
  Two conditions: the skill body must be an actionable task (guidelines alone give the
  sub-agent nothing to do), and set `background: false` when the skill shells out, since
  a backgrounded fork runs with a narrower tool set.
- `disable-model-invocation: true` for skills that should only ever run when a human
  asks — anything destructive, expensive, or config-mutating. It also removes the
  description from the startup listing, which buys back budget.
- Skills that need external services declare `requires: [service_name]`. Every value
  must appear in the known-services list in `tests/test_integrity.sh` and be documented
  in `docs/services.md`.
- Keep the `SKILL.md` body under 500 lines, and well under it where you can. Per-action
  recipes, API detail, and long examples belong in `references/` files inside the skill
  directory, listed from `SKILL.md` so the session knows what to open and when — see
  `connection-sharepoint` for the pattern. Executable helpers go in `scripts/`.
- Name skills `<prefix>-<thing>` using an existing prefix where one fits:
  `connection-`, `data-`, `dbt-`, `looker-`, `model-`, `setup-`, `workflow-`, `audit-`.
- Skills that encode a discipline, or that must refuse something, earn an `evals/`
  suite — see `docs/evals.md`. A thin CLI wrapper does not.
