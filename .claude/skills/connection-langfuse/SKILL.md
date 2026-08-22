---
name: connection-langfuse
description: "Inspect Langfuse LLM observability: traces, scores, prompts, datasets, evaluators."
argument-hint: [traces|prompts|datasets] [args]
---

Access a self-hosted Langfuse instance (LLM observability + prompt/dataset/eval management)
through the **Langfuse MCP server**. Use this to inspect traces/scores, manage prompts and
datasets, and configure evaluators for the org's LLM services.

## Connection Details

- **Host**: https://langfuse.acme-health.com (self-hosted)
- **Transport**: HTTP MCP at `/api/public/mcp`, configured in the **shared** MCP config
  `~/.claude/.mcp.json` (available to every hub, not per-repo).
- **Auth**: HTTP Basic — base64 of `public_key:secret_key`. The token is **never** stored in
  any config file. `.mcp.json` references `${LANGFUSE_MCP_AUTH}` / `${LANGFUSE_DATAGOV_MCP_AUTH}`,
  which are exported from `~/.zprofile` (login shell). Rotate keys there only.
- **Two servers / two Langfuse projects**:
  - `langfuse` → tools prefixed `mcp__langfuse__*` (default project).
  - `langfuse-datagovernance` → tools prefixed `mcp__langfuse-datagovernance__*` (data-governance project).

> ⚠️ Langfuse traces record raw LLM inputs/outputs, so they may carry whatever sensitive
> data your services process (PII, PHI, secrets in prompts). Never surface trace or
> observation content in analysis output written outside `/tmp` or `~/Documents/analysis/`.

## Setup (one-time, per machine)

Keys live in `~/.zprofile` so no key material touches a repo or the shared MCP config:

```sh
export LANGFUSE_MCP_AUTH="<base64 of pk:sk for the default project>"
export LANGFUSE_DATAGOV_MCP_AUTH="<base64 of pk:sk for the data-governance project>"
```

Open a new login shell (or `source ~/.zprofile`) before launching `claude`, then verify:
`mcp__langfuse__getHealth` should return `{ "status": "OK" }`.

## Instructions

Parse `$ARGUMENTS` for the action, then call the matching MCP tool. Pick the server prefix by
project: `mcp__langfuse__*` (default) or `mcp__langfuse-datagovernance__*` (data governance).

### health
Confirm connectivity: `mcp__langfuse__getHealth`.

### traces / scores
- Review quality/eval/feedback scores: `mcp__langfuse__listScores` (filter by name, time
  range, `userId`, `traceId`, `datasetRunId`, source `EVAL`/`ANNOTATION`/`API`).
- Fetch one score: `mcp__langfuse__getScore`. Reads are eventually consistent — retry briefly
  after a `createScore`.

### prompts
- List/find: `mcp__langfuse__listPrompts` (filter by name, label, tag).
- Fetch resolved: `mcp__langfuse__getPrompt` (by `label` e.g. `production`, or `version`).
- Inspect composition without resolving dependencies: `mcp__langfuse__getPromptUnresolved`.
- New version: `mcp__langfuse__createTextPrompt` / `createChatPrompt` (prompts are immutable —
  editing = new version). Promote with `updatePromptLabels`.

### datasets / experiments
- `mcp__langfuse__listDatasets` → `getDataset` → `listDatasetItems`.
- Runs: `listDatasetRuns` / `getDatasetRun` / `listDatasetRunItems`.
- Author: `upsertDataset`, `upsertDatasetItem`, `createDatasetRunItem`.

### evaluators / rules
- `mcp__langfuse__listEvaluators` / `getEvaluator`; author with `upsertEvaluator`
  (`llm_as_judge` or `code`).
- Rules: `listEvaluationRules` / `getEvaluationRule` / `createEvaluationRule` /
  `updateEvaluationRule` (target `observation` or `experiment`).

### score configs / models / annotation queues
- Score configs: `listScoreConfigs` / `createScoreConfig`.
- Cost/tokenizer models: `listModels` / `createModel`.
- Human review: `listAnnotationQueues` / `createAnnotationQueueItem` / `updateAnnotationQueueItem`.

## Notes

- Score values: JSON number for `NUMERIC`/`BOOLEAN`; string for `CATEGORICAL`/`TEXT`/`CORRECTION`.
- `createScore` targets exactly one of `traceId`, `sessionId`, or `datasetRunId`
  (`observationId` only alongside `traceId`).
