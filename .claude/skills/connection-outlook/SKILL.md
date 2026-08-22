---
name: connection-outlook
description: "Read and search Outlook via Microsoft Graph (delegated, own mailbox only)."
argument-hint: [search-query]
---

Read and search the signed-in user's own Outlook mailbox via the `outlook` MCP server.

## Connection Details

- **Auth**: Delegated authorization-code flow with PKCE (MSAL public client — no client secret), redirecting to a loopback port on the signing-in machine. The person signs in as themselves in a browser; the token is bound to them by Microsoft, so only THEIR mailbox is reachable. Token cache: `~/.config/claude-code-data-hub/msal_token_cache.json`. Device-code flow is **not** usable — the tenant blocks it via the Conditional Access policy "Microsoft-managed: Block device code flow".
- **App config**: `MS_GRAPH_TENANT_ID` / `MS_GRAPH_CLIENT_ID` — env-first, Secret Manager fallback (`acme-analytics-prod`). `MS_GRAPH_CLIENT_SECRET` is NOT used.
- **Permissions**: `Mail.Read` (Delegated). The legacy application permission `Mail.ReadWrite` is being removed — do not fall back to client-credentials tokens for mail; they are tenant-wide and blocked by policy.
- **API Base**: https://graph.microsoft.com/v1.0 — all endpoints under `/me`.

## Instructions

Use the `outlook` MCP tools directly — do not hand-roll Graph calls for mail.

1. If a tool errors with "Not signed in", call `mcp__outlook__authenticate`, show the user the URL + code verbatim, then poll `mcp__outlook__auth_status` after they confirm.
2. Actions:
   - `mcp__outlook__list_emails(folder, top, skip)` — recent messages (inbox, sentitems, drafts, deleteditems, junkemail, archive).
   - `mcp__outlook__search_emails(query, top)` — keyword search over subject/body/sender.
   - `mcp__outlook__get_email(message_id)` — full message body (HTML stripped).
   - `mcp__outlook__list_folders()` — folder list with unread/total counts.
3. Format results as readable text or markdown tables.
4. If auth keeps failing: the Azure AD app registration needs `Mail.Read` (Delegated) with consent and "Allow public client flows" enabled. Mention this to the user; do not request application permissions.

Use $ARGUMENTS for the action and parameters.
