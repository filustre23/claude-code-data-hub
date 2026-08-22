---
paths: ["memory/**"]
---

Memory is opt-in, not auto-loaded. On the user's first message, if the SessionStart
hook reported available memories, relay the count briefly: "X project memories
available — want me to load any, or start fresh?"

- **Shared**: `memory/<project_name>/PROJECT.md` (committed, team-wide)
- **Personal**: `$PERSONAL_MEMORY_DIR/<project_name>/PROJECT.md` (default: `~/Documents/memory`)
- **Save**: ask the user — personal or shared? Default personal. Only create a memory
  file when explicitly asked.
- **Recall**: use `/load-memory`, or read the file directly. Read the relevant project
  memory before starting work on that project.
- **Template**: follow `memory/TEMPLATE.md` for new project memory files.
