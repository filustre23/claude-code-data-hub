Use when the user asks to trace a model's upstream/downstream lineage, dependencies, or blast radius (e.g. "/model-explore-lineage fct_claims", "what feeds claims_enriched?", "what breaks downstream if I change this?").

Trace a model's full lineage — upstream and downstream.

## Instructions

1. **Parse $ARGUMENTS** for the model name to trace.

2. **Detect transformation framework** in the project directory:
   - `dbt_project.yml` → dbt

3. **Find the model file** by searching the models directory.

4. **Trace upstream lineage** by recursively following references —
   `{{ ref('...') }}` and `{{ source('...') }}` — until you reach raw sources.

5. **Trace downstream lineage** by searching all model files for references to this
   model: grep for `ref('<model_name>')`.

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
