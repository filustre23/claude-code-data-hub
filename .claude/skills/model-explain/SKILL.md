---
name: model-explain
description: "Explain a transformation model in plain English."
argument-hint: [model-name]
allowed-tools: Bash(dbt compile *) Bash(dbt ls *)
---

Explain a transformation model in plain English.

## Instructions

1. **Parse $ARGUMENTS** for the model name to explain.

2. **Detect transformation framework** in the project directory:
   - `dbt_project.yml` → dbt (models are `.sql` files)
   - `dataform.json` or `workflow_settings.yaml` → Dataform (models are `.sqlx` files)

3. **Find the model file** by searching the models directory for files matching the name.

4. **Read the model SQL/SQLX** and its corresponding schema file:
   - dbt: look for matching entry in `schema.yml` or `*.yml` in the same directory
   - Dataform: read the config block in the `.sqlx` file

5. **Trace lineage** by following references:
   - dbt: `{{ ref('...') }}` and `{{ source('...') }}`
   - Dataform: `${ref("...")}` and `${resolve("...")}`
   - Build the upstream chain (what feeds into this model)

6. **Output a structured explanation**:
   - **Purpose**: What the model does in plain language
   - **Layer**: Which layer it belongs to (staging, intermediate, core, etc.)
   - **Upstream models**: Direct parents with one-line descriptions
   - **Key columns**: Important columns and what they represent
   - **Tests/Assertions**: What quality checks are defined
   - **Materialization**: How the model is built (table, view, incremental)
   - **Variables/Filtering**: Any dynamic variables or tenant filtering used

Keep the explanation accessible for analysts who may not know SQL deeply.

Use $ARGUMENTS for the model name.
