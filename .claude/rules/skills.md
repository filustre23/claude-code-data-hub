---
paths: [".claude/skills/**"]
---

Skill authoring conventions:

- Every `SKILL.md` opens with YAML frontmatter carrying at minimum `name` and
  `description`. `name` must match the directory name; `description` is one plain
  sentence — it is the only part of the skill the model sees until the skill is
  invoked, so write it as the retrieval surface, not as a title.
- Skills are auto-invocable so the session can pull one in when a task matches. Add
  `disable-model-invocation: true` only when a skill must run exclusively via its
  slash command.
- Skills that need an external service declare it: `requires: [service_name]`. Every
  value must appear in the known-services list in `tests/test_integrity.sh`.
- Keep the `SKILL.md` body under 500 lines. Heavier material goes in `references/`
  files inside the skill directory, loaded only when the skill needs them.
- Use `$ARGUMENTS` to access user input passed after the slash command.
- Name skills `<prefix>-<thing>` using an existing prefix where one fits:
  `connection-`, `data-`, `dbt-`, `looker-`, `model-`, `setup-`, `workflow-`.
