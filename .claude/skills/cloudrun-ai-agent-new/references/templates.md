# File templates for a new Cloud Run AI agent

Replace `<kebab-case-name>` / `<snake_case_dir>` / placeholders as appropriate.

## config.yml

```yaml
name: <kebab-case-name>
version: "1.0.0"
description: "<what the agent does>"

python_version: "3.12"

dependencies:
  - fastapi==0.115.0
  - uvicorn==0.30.6
  - pydantic==2.9.2
  - pyyaml==6.0.2
  - google-genai>=1.0.0

cloud_run:
  memory: "512Mi"
  cpu: "1"
  min_instances: 0
  max_instances: 50
  timeout: 300
  concurrency: 200
```

## main.py

```python
import json
import yaml
from pathlib import Path
from fastapi import FastAPI, Request
from google import genai
from google.genai import types
from models import AgentInput, AgentResult

CONFIG_PATH = Path(__file__).parent / "config.yml"
PROMPT_PATH = Path(__file__).parent / "prompt.md"

with open(CONFIG_PATH) as f:
    config = yaml.safe_load(f)

with open(PROMPT_PATH) as f:
    prompt_template = f.read()

client = genai.Client(vertexai=True, project="<gcp-project>", location="global")
MODEL = "gemini-2.5-flash"

JSON_INSTRUCTION = """
Respond ONLY with a JSON object (no markdown, no code fences) using this exact schema:

{
  # Define output fields here matching AgentResult
}
"""

app = FastAPI(
    title=config["name"],
    version=config["version"],
    description=config["description"],
)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "name": config["name"],
        "version": config["version"],
    }


def process(input: AgentInput) -> str:
    """Call Gemini to process input."""
    prompt = prompt_template
    # Replace each {{PLACEHOLDER}} with input fields
    # e.g. .replace("{{FIELD}}", input.field)

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt + JSON_INSTRUCTION,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        ),
    )

    gemini_result = json.loads(response.text)
    # Add pass-through fields
    # e.g. gemini_result["record_id"] = input.record_id

    result = AgentResult(**gemini_result)
    return result.model_dump_json()


@app.post("/")
async def extract(request: Request):
    """BigQuery remote function endpoint.

    BQ sends: {"requestId": "...", "calls": [[...], ...]}
    We return: {"replies": [json_string, ...]}
    """
    body = await request.json()
    replies = []

    for call in body.get("calls", []):
        try:
            input = AgentInput(
                # Map positional args: call[0], call[1], ...
            )
            replies.append(process(input))
        except Exception as e:
            record_id = call[0] if call else "unknown"
            replies.append(json.dumps({"error": str(e), "record_id": record_id}))

    return {"replies": replies}
```

## models.py

```python
from pydantic import BaseModel, Field
from typing import Optional


class AgentInput(BaseModel):
    """Input fields from BQ remote function call."""
    record_id: str
    # Add input fields


class AgentResult(BaseModel):
    """Output fields returned to BQ."""
    # Pass-through identifiers
    record_id: str

    # Agent outputs — booleans + reasoning + excerpts
    # e.g.:
    # is_valid: bool = Field(..., description="...")
    # is_valid_reasoning: str = Field(..., description="...")
    # is_valid_excerpt: Optional[str] = Field(None, description="...")
```

## prompt.md

```markdown
# Agent Name

You are a [role]. You will be given [inputs]. Your job is to [task].

---

## Inputs

**Field:** {{PLACEHOLDER}}

---

## Checks

### Check 1: [Name]
[Description of what to evaluate]

### Check 2: [Name]
[Description of what to evaluate]
```

## Dockerfile

```dockerfile
FROM python:3.12-slim AS builder

WORKDIR /build
COPY config.yml .
RUN pip install --no-cache-dir pyyaml \
    && python -c "import yaml; deps=yaml.safe_load(open('config.yml'))['dependencies']; open('requirements.txt','w').write('\n'.join(deps)+'\n')"

FROM python:3.12-slim

WORKDIR /app

COPY --from=builder /build/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8080

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
```

## function.sql

```sql
CREATE OR REPLACE FUNCTION `<gcp-project>.cloud_run_agents.<function_name>`(
  -- Input args matching AgentInput (positional order matters)
  record_id STRING,
  field2 STRING
) RETURNS STRING
REMOTE WITH CONNECTION `<gcp-project>.us-east1.cloud-run-agents`
OPTIONS (
  endpoint = '{{ENDPOINT}}'
);
```

## CI/CD jobs (.gitlab-ci.yml)

```yaml
# -- <Agent Display Name> ---------------------------------------------------

build:<kebab-name>:
  extends: .cloud_run_agent_build
  variables:
    AGENT_DIR: <snake_case_dir>
  rules:
    - changes:
        - cloud_run_agents/<snake_case_dir>/**/*
      when: on_success

deploy:<kebab-name>:
  extends: .cloud_run_agent_deploy
  needs: ["build:<kebab-name>"]
  variables:
    AGENT_DIR: <snake_case_dir>
  rules:
    - changes:
        - cloud_run_agents/<snake_case_dir>/**/*
      when: on_success
```
