---
name: model-research
description: "Research an existing dbt model end to end before working on it — logic, lineage, tests, git history, CI status. Use for \"tell me everything about\" or \"what does this model do\"."
argument-hint: [model-name]
context: fork
agent: Explore
background: false
allowed-tools: Bash(dbt ls *) Bash(dbt compile *) Bash(git log *) Bash(git show *)
---

## Instructions

1. **Parse $ARGUMENTS** for the model name to research.

2. **Detect transformation framework** in the project directory:
   - `dbt_project.yml` → dbt

3. **Find the model file** by searching the models directory for files matching the name.


4. **Research these tracks in parallel** — fan them out to built-in `Explore` sub-agents when the search is broad, so the file dumps stay out of the main session:

### Track 1: Logic & Schema
- Read the model SQL and understand the transformation logic
- Read the schema definition (dbt: `schema.yml` / `*.yml`)
- List all columns with types, descriptions, and any transformations applied
- Identify materialization strategy (table, view, incremental, ephemeral)
- Note any variables, filters, or conditional logic (e.g. tenant filtering, incremental predicates)
- List all tests/assertions defined on this model

### Track 2: Lineage & Dependencies
- Trace **upstream lineage** recursively:
  - dbt: `{{ ref('...') }}` and `{{ source('...') }}`
  - Follow references until raw sources are reached
- Trace **downstream lineage** by searching all model files for references to this model
- Build the full DAG with layer labels (staging, intermediate, core, production)
- For each connected model: name, file path, layer, one-line description

### Track 3: History & Status
- Run `git log` on the model file to get recent change history (last 10 commits)
- Identify who last modified it and when
- Check for open PRs or branches that touch this model
- If CI/CD is available (`.github/workflows/`), check if recent pipeline runs involving this model passed or failed
- Check freshness: query table metadata if warehouse access is available, or read freshness config from source YAML

5. **Synthesize the research** into a structured briefing:

   ## Model Research: `<model_name>`

   ### Summary
   - 2-3 sentence plain-English description of what this model does and why it exists

   ### Layer & Materialization
   - Layer (staging / intermediate / core / production)
   - Materialization (table / view / incremental / ephemeral)
   - Warehouse target (if detectable)

   ### Logic
   - Key transformations and business rules
   - Variables or dynamic filtering
   - Notable complexity or gotchas

   ### Schema
   - Column table: name, type, description
   - Tests/assertions defined

   ### Lineage
   ```
   source_table
     → stg_model
       → THIS_MODEL  ← YOU ARE HERE
         → downstream_model
   ```

   ### Freshness & Status
   - Last updated timestamp (if available)
   - Freshness status: fresh / warning / stale
   - Latest CI/CD run status (pass / fail / unknown)

   ### Recent Changes
   - Last 5 commits touching this file (date, author, message)
   - Any open PRs modifying this model

   ### Risk Assessment
   - Number of downstream dependents (blast radius)
   - Failing tests or assertions
   - Staleness warnings
   - Any recent churn (frequent changes may indicate instability)

Use $ARGUMENTS for the model name.
