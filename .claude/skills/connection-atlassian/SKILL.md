---
name: connection-atlassian
description: "Read and manage Jira issues and Confluence pages — search, view, create, comment, transition. Use for any ticket or wiki lookup."
argument-hint: [action] [issue-key | page]
requires: [atlassian]
---

Search, create, and manage Jira issues and Confluence pages using the Atlassian REST APIs.

## Instructions

1. **Parse $ARGUMENTS** for the service (jira or confluence) and action.

2. **Auth**: All requests use basic auth with `ATLASSIAN_EMAIL` and `ATLASSIAN_API_TOKEN` env vars:
   ```bash
   curl -s -u "$ATLASSIAN_EMAIL:$ATLASSIAN_API_TOKEN" \
     -H "Content-Type: application/json" \
     "https://<domain>.atlassian.net/rest/api/3/..."
   ```
   Replace `<domain>` with the team's Atlassian domain (detect from project config or ask the user).

3. **Jira actions**:

   ### Search issues (JQL)
   ```bash
   curl -s -u "$ATLASSIAN_EMAIL:$ATLASSIAN_API_TOKEN" \
     -G --data-urlencode "jql=<JQL_QUERY>" \
     "https://<domain>.atlassian.net/rest/api/3/search/jql"
   ```
   Note: use `/rest/api/3/search/jql` — the legacy `/rest/api/3/search` endpoint is decommissioned.

   ### Get issue
   ```bash
   curl -s -u "$ATLASSIAN_EMAIL:$ATLASSIAN_API_TOKEN" \
     "https://<domain>.atlassian.net/rest/api/3/issue/<issue-key>"
   ```

   ### Create issue
   ```bash
   curl -s -u "$ATLASSIAN_EMAIL:$ATLASSIAN_API_TOKEN" \
     -X POST -H "Content-Type: application/json" \
     -d '{"fields":{"project":{"key":"..."},"summary":"...","issuetype":{"name":"..."}}}' \
     "https://<domain>.atlassian.net/rest/api/3/issue"
   ```

   ### Update issue
   ```bash
   curl -s -u "$ATLASSIAN_EMAIL:$ATLASSIAN_API_TOKEN" \
     -X PUT -H "Content-Type: application/json" \
     -d '{"fields":{...}}' \
     "https://<domain>.atlassian.net/rest/api/3/issue/<issue-key>"
   ```

   ### Get create issue metadata
   ```bash
   curl -s -u "$ATLASSIAN_EMAIL:$ATLASSIAN_API_TOKEN" \
     "https://<domain>.atlassian.net/rest/api/3/issue/createmeta?projectKeys=<KEY>&expand=projects.issuetypes.fields"
   ```

4. **Confluence actions**:

   ### Search pages
   ```bash
   curl -s -u "$ATLASSIAN_EMAIL:$ATLASSIAN_API_TOKEN" \
     -G --data-urlencode "cql=text ~ \"search term\"" \
     "https://<domain>.atlassian.net/wiki/rest/api/content/search"
   ```

   ### Create page
   ```bash
   curl -s -u "$ATLASSIAN_EMAIL:$ATLASSIAN_API_TOKEN" \
     -X POST -H "Content-Type: application/json" \
     -d '{"type":"page","title":"...","space":{"key":"..."},"body":{"storage":{"value":"<p>HTML content</p>","representation":"storage"}}}' \
     "https://<domain>.atlassian.net/wiki/rest/api/content"
   ```

   ### Update page
   First GET the current version number, then PUT with incremented version:
   ```bash
   curl -s -u "$ATLASSIAN_EMAIL:$ATLASSIAN_API_TOKEN" \
     -X PUT -H "Content-Type: application/json" \
     -d '{"type":"page","title":"...","version":{"number":<current+1>},"body":{"storage":{"value":"...","representation":"storage"}}}' \
     "https://<domain>.atlassian.net/wiki/rest/api/content/<page-id>"
   ```

5. **Format results**: Parse JSON responses and present as readable markdown.

6. **If auth fails**: tell the user to set `ATLASSIAN_EMAIL` and `ATLASSIAN_API_TOKEN` environment variables. Token can be generated at https://id.atlassian.com/manage-profile/security/api-tokens.

Use $ARGUMENTS for the service, action, and parameters.
