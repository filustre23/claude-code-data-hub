---
name: load-memory
description: "Load saved project memory into this session. Lists every project across the shared and personal tiers and loads the ones you pick."
argument-hint: [project]
---

Load project memory into the current session. Lists available projects from the shared and personal memory directories and lets the user choose which to load.

## Instructions

### Step 1: Locate memory directories

Two locations (same as `hooks/memory_prompt.sh` and `.claude/rules/memory.md`):

- **Shared**: `memory/` in the repo root (committed, team-wide)
- **Personal**: `$PERSONAL_MEMORY_DIR` (default `~/Documents/memory`), expanding `~`

### Step 2: List available projects

Scan both directories for `<project_name>/PROJECT.md` files. Present them in one numbered list (mark shared entries):

```
Available project memory:

1. claude-code-data-hub
2. warehouse_migration
3. entity_resolution

Which ones should I load? (numbers, names, or "all")
```

- If no memory files found, tell the user and suggest creating one

### Step 3: Load selected memory

Read the selected `PROJECT.md` files and present their contents. For each loaded file, prefix with the project name:

```
--- entity_resolution ---
<contents of PROJECT.md>
```

### Step 4: Confirm

Tell the user which memories were loaded and that they can run `/load-memory` again anytime to load more.

## Rules

- Do not load memory automatically — always ask the user which ones to load
- If the user says "all", load everything
- Keep output concise — just the list and a prompt, no lengthy explanations
