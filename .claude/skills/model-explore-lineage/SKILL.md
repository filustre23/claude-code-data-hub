---
name: model-explore-lineage
description: "Trace a model's upstream and downstream lineage."
argument-hint: [model-name]
context: fork
agent: Explore
background: false
allowed-tools: Bash(dbt ls *) Bash(dbt compile *)
---

Trace a model's full lineage — upstream and downstream.

## Instructions

1. **Parse $ARGUMENTS** for the model name to trace.

2. **Detect transformation framework** in the project directory:
   - `dbt_project.yml` → dbt
   - `dataform.json` or `workflow_settings.yaml` → Dataform

3. **Find the model file** by searching the models directory.

4. **Trace upstream lineage** by recursively following references:
   - dbt: `{{ ref('...') }}` and `{{ source('...') }}`
   - Dataform: `${ref("...")}` and `${resolve("...")}`
   - Follow each reference until you reach raw sources

5. **Trace downstream lineage** by searching all model files for references to this model:
   - dbt: grep for `ref('<model_name>')`
   - Dataform: grep for `ref("<model_name>")`

6. **Build and display the DAG**:
   ```
   source_table
     → stg_model (staging)
       → int_model (intermediate)
         → core_model (core)  ← YOU ARE HERE
           → prod_model (production)
   ```

7. **For each node**, provide:
   - Model name and file path
   - Layer (staging, intermediate, core, production)
   - Materialization type
   - One-line description of what it does

Use $ARGUMENTS for the model name.
