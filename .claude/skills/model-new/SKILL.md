---
name: model-new
description: "Use when the user asks to create or scaffold a new dbt model in any layer (staging, intermediate, core, mart)."
argument-hint: [layer] [model-name]
---

## Instructions

1. **Parse $ARGUMENTS** for the target layer (staging, intermediate, core, production) and model name.

2. **Detect transformation framework** in the project directory:
   - `dbt_project.yml` → dbt (create `.sql` + schema YAML)


3. **Read 2-3 existing models in the target layer** to extract conventions:
   - Config block pattern (materialization, schema, partitioning, clustering)
   - Naming conventions (prefix like `stg_`, `int_`, `prod_`)
   - Common patterns (source references, variable usage, deleted record filtering)
   - Test patterns (unique, not_null, recency, custom)
   - If the layer is empty or patterns conflict, fall back to the `dbt-sql-conventions`
     skill — its Ten Rules are the house defaults for new code.

4. **Create the model file** in the correct directory:
   - dbt: `models/<layer>/<model_name>.sql` with config block matching conventions

5. **Create or update the schema file**:
   - dbt: add entry to existing `schema.yml` or create one with standard tests

6. **Compile to verify**:
   - dbt: `dbt compile --select <model_name>`

7. **Report** what was created and any manual steps remaining (e.g. "add source columns", "define upstream ref").

Use $ARGUMENTS for layer and model name.
