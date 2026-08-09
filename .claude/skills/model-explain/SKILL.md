Use when the user asks what a transformation model does or wants it explained in plain English (e.g. "/model-explain fct_claims", "what does stg_members do?", "walk me through claims_enriched").

Explain a transformation model in plain English.

## Instructions

1. **Parse $ARGUMENTS** for the model name to explain.

2. **Detect transformation framework** in the project directory:
   - `dbt_project.yml` → dbt (models are `.sql` files)

3. **Find the model file** by searching the models directory for files matching the name.

4. **Read the model SQL** and its corresponding schema file — look for a matching entry
   in `schema.yml` or `*.yml` in the same directory.

5. **Trace lineage** by following references (`{{ ref('...') }}` and
   `{{ source('...') }}`) — build the upstream chain (what feeds into this model).

6. **Output a structured explanation**:
   - **Purpose**: What the model does in plain language
   - **Layer**: Which layer it belongs to (staging, intermediate, core, etc.)
   - **Upstream models**: Direct parents with one-line descriptions
   - **Key columns**: Important columns and what they represent
   - **Tests**: What quality checks are defined
   - **Materialization**: How the model is built (table, view, incremental)
   - **Variables/Filtering**: Any dynamic variables or tenant filtering used

Keep the explanation accessible for analysts who may not know SQL deeply.

Use $ARGUMENTS for the model name.
