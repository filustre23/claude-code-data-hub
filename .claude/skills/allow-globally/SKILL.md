---
name: allow-globally
description: "Add a tool permission to ~/.claude/settings.json globally."
argument-hint: [tool-permission]
disable-model-invocation: true
---

Add a tool permission pattern to `~/.claude/settings.json` so it's auto-allowed in all projects.

## Usage

The user says "allow this globally" after being prompted to approve a tool call. Extract the tool pattern from the most recent approval prompt in the conversation (e.g., `Bash(uv sync:*)`, `Read(~/some/path:*)`, `Edit(file:*)`).

## Instructions

1. Identify the tool permission pattern from the user's most recent approval prompt. The pattern follows the format `ToolName(command_or_path:*)` — e.g., `Bash(uv sync:*)`, `Bash(gcloud:*)`.
2. If you cannot determine the pattern, ask the user: "What tool pattern should I allow? (e.g., `Bash(uv sync:*)`)"
3. Read `~/.claude/settings.json`
4. Add the pattern to `permissions.allow` array:
   - If `permissions.allow` doesn't exist, create it
   - If the pattern is already in the array, tell the user it's already allowed
   - Do not add duplicates
5. Write the updated file
6. Confirm what was added

## Example

User sees prompt:
```
Bash command: uv sync 2>&1
Do you want to proceed?
```

User says: "allow this globally"

Action: Add `Bash(uv sync:*)` to `~/.claude/settings.json` → `permissions.allow`
