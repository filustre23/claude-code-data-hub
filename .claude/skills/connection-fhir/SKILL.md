---
name: connection-fhir
description: "Use when the user asks to search, read, or pull resources from the GCP Healthcare API FHIR Store. Uses `curl` + `gcloud` auth."
argument-hint: [resource] [search-params]
requires: [fhir]
allowed-tools: Bash(gcloud auth print-access-token)
---

## Instructions

1. **Parse $ARGUMENTS** for the action and parameters. Supported actions:
   - **search**: Search FHIR resources
   - **read**: Read a specific resource by ID
   - **patient-everything**: Get all resources for a patient
   - **resource-types**: List available resource types

2. **FHIR Store config** (detect from project config or use defaults):
   - Project: detect from project config or ask user
   - Location: detect from project config or ask user
   - Dataset: detect from project config or ask user
   - FHIR Store: detect from project config or ask user
   - Base URL: `https://healthcare.googleapis.com/v1/projects/<project>/locations/<location>/datasets/<dataset>/fhirStores/<store>/fhir`

3. **Get access token**:
   ```bash
   TOKEN=$(gcloud auth application-default print-access-token)
   ```

4. **Execute the action**:

   ### Search
   ```bash
   curl -s -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/fhir+json" \
     "$BASE_URL/<ResourceType>?<search-params>"
   ```
   Common resource types: Patient, Encounter, Condition, MedicationRequest, Claim, Coverage, Procedure, Observation, ExplanationOfBenefit.

   FHIR search parameters: `name=Smith`, `status=active`, `date=ge2024-01-01`, `_count=50`, etc.

   ### Read
   ```bash
   curl -s -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/fhir+json" \
     "$BASE_URL/<ResourceType>/<id>"
   ```

   ### Patient Everything
   ```bash
   curl -s -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/fhir+json" \
     "$BASE_URL/Patient/<patient-id>/\$everything"
   ```

   ### Resource Types
   ```bash
   curl -s -H "Authorization: Bearer $TOKEN" \
     "$BASE_URL/metadata" | jq '.rest[0].resource[].type'
   ```

5. **Format results**: Parse FHIR JSON bundles and present as readable markdown tables. Summarize key fields (don't dump raw JSON).

6. **If auth fails**: tell the user to run `gcloud auth application-default login`.

Use $ARGUMENTS for the action and parameters.
