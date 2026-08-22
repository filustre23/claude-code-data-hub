---
name: connection-gitlab
description: "Work with GitLab via the glab CLI — merge requests, issues, pipelines, and repo metadata."
argument-hint: [action] [args]
requires: [gitlab]
allowed-tools: Bash(glab mr view *) Bash(glab mr list *) Bash(glab mr diff *) Bash(glab issue view *) Bash(glab issue list *) Bash(glab ci view *) Bash(glab ci list *)
---

Manage GitLab repositories, merge requests, pipelines, and issues using the `glab` CLI.

## Instructions

1. **Parse $ARGUMENTS** for the action. Supported actions:

   ### Projects
   - **list projects**: `glab repo list`

   ### Merge Requests
   - **list MRs**: `glab mr list`
   - **view MR**: `glab mr view <id>`
   - **create MR**: `glab mr create --title "..." --description "..."`
   - **approve MR**: `glab mr approve <id>`
   - **merge MR**: `glab mr merge <id>`
   - **comment on MR**: `glab mr note <id> --message "..."`

   ### Pipelines
   - **list pipelines**: `glab ci list`
   - **view pipeline**: `glab ci view <id>`
   - **view job log**: `glab ci trace <job-id>`
   - **trigger pipeline**: `glab ci run` or `glab ci trigger`
   - **retry pipeline**: `glab ci retry <id>`
   - **cancel pipeline**: `glab ci cancel <id>`

   ### Issues
   - **list issues**: `glab issue list`
   - **create issue**: `glab issue create --title "..." --description "..."`
   - **view issue**: `glab issue view <id>`
   - **update issue**: `glab issue update <id> ...`
   - **comment on issue**: `glab issue note <id> --message "..."`

   ### Repository
   - **read file**: `glab repo view <file-path>` or `glab api projects/:id/repository/files/:path/raw`
   - **list tree**: `glab repo tree` or use the API

2. **Project context**: If the user specifies a project, use `-R <project-path>` flag. GitLab project paths use the full path: `acme-data/analytics/<repo-name>`.

3. **If auth fails**: tell the user to run `glab auth login`.

Use $ARGUMENTS for the action and parameters.
