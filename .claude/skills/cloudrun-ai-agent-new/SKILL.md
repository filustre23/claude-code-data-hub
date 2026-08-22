---
name: cloudrun-ai-agent-new
description: "Scaffold a new LLM agent that runs on Cloud Run and is called from the warehouse as a BigQuery remote function."
argument-hint: [agent-name] [purpose]
disable-model-invocation: true
---

# Scaffold a Cloud Run AI agent

Scaffold an LLM agent deployed as a Cloud Run service and invoked from SQL as a
**BigQuery remote function**. This is the pattern for putting model-driven extraction or
classification inside a transformation pipeline: the model call becomes a column in a
query, so it composes with the rest of the warehouse instead of living in a separate
batch process.

## Layout

Every agent lives in `<agents_dir>/<agent_name>/` and contains exactly these files:

```
<agents_dir>/<agent_name>/
├── config.yml       # name, version, dependencies, Cloud Run settings
├── main.py          # FastAPI app exposing the BQ remote-function endpoint
├── models.py        # Pydantic input/output models
├── prompt.md        # prompt template with {{PLACEHOLDER}} variables
├── Dockerfile       # two-stage python:3.12-slim build
└── function.sql     # BigQuery remote function DDL
```

Literal starting templates for all six files, plus the CI job block, are in
[references/templates.md](references/templates.md).

**Read an existing agent in the repo before scaffolding.** The templates are a starting
point; the repo's live conventions win where they differ.

## Key rules

1. **Remote-function args are positional.** The column order in `function.sql` must match
   `call[0], call[1], …` in `main.py`. Nothing checks this for you, and a swap of two
   same-typed arguments produces plausible, wrong output.
2. **Structured output.** Set `response_mime_type="application/json"` and parse into the
   Pydantic output model — don't regex the response text.
3. **Pass-throughs are added after the call.** Identifiers like `record_id` go into the
   result *after* the model responds; they are not part of the prompt. Putting an id in
   the prompt invites the model to reason about it.
4. **Prompt placeholders** use `{{UPPER_SNAKE}}`, substituted in `main.py`.
5. **Per-call error handling.** Catch exceptions per row and return an error JSON that
   still carries the record id. A remote function that raises kills the whole batch, and
   an error row without its id is untraceable.
6. **Versioning.** Start at `1.0.0`. Major for input/output schema changes, minor for
   prompt or logic changes. The version bump in `config.yml` is the deploy trigger — CI
   skips the build when the tag already exists in Artifact Registry.
7. **One dataset for remote functions**, with a pre-existing BigQuery connection; the
   connection's service account needs `run.invoker` on the new service.
8. **Output shape:** for each check the agent performs, return a boolean, a reasoning
   string, and an excerpt quoting the exact source text. The excerpt is what makes the
   output auditable — without it you cannot tell a correct answer from a lucky one.

## Repo standards

- Python 3.12+, type every signature, Pydantic v2 for anything crossing a boundary.
- FastAPI, with `GET /health` returning `{"status": "ok"}`.
- `uv` for dependencies.
- Never hardcode credentials — Secret Manager or env vars.
- Log structured JSON so Cloud Logging can filter it.

## Instructions

1. Ask for: agent name, what it evaluates, input fields, output fields.
2. Create the directory and all six files from the templates.
3. Add `build:` and `deploy:` CI jobs — a new agent needs both, plus the `run.invoker`
   grant for the BigQuery connection's service account.
4. Summarize what was created and show the resulting BigQuery function signature.

`$ARGUMENTS` is the agent request (name / purpose) if given.
