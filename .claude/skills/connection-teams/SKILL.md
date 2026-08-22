---
name: connection-teams
description: "Read and send Teams chat messages via Microsoft Graph (delegated, own chats only)."
argument-hint: [chat] [message]
---

Read and send messages in the signed-in user's own Teams chats via the `teams` MCP server.

## Connection Details

- **Auth**: Delegated authorization-code flow with PKCE (loopback redirect), same MSAL public client and token cache as the outlook server (`mcp_servers/msauth.py`). The token is bound to the signed-in person — only chats THEY are a member of are reachable, and messages send as them. Device-code flow is blocked tenant-wide by Conditional Access.
- **App config**: `MS_GRAPH_TENANT_ID` / `MS_GRAPH_CLIENT_ID` — env-first, Secret Manager fallback (`acme-analytics-prod`). No client secret.
- **Permissions**: `Chat.ReadWrite` (Delegated). Never request `Chat.ReadWrite.All` or any application chat permission — those are tenant-wide by design and not wanted here.
- **API Base**: https://graph.microsoft.com/v1.0 — `/me/chats` and `/chats/{id}/messages`.

## Instructions

Use the `teams` MCP tools directly — do not hand-roll Graph calls for chats.

1. If a tool errors with "Not signed in", call `mcp__teams__authenticate`, show the user the URL + code verbatim, then poll `mcp__teams__auth_status` after they confirm. One sign-in can cover outlook too if both scopes are consented.
2. Actions:
   - `mcp__teams__list_chats(top)` — recent 1:1 and group chats with ids.
   - `mcp__teams__get_chat_messages(chat_id, top)` — recent messages, oldest first.
   - `mcp__teams__send_chat_message(chat_id, message)` — plain-text send, as the signed-in user. Confirm chat + content with the user before sending anything they did not draft.
3. For "notify me when done" workflows: find the user's Claude/notes 1:1 chat via `list_chats`, send the completion message there.
4. If auth keeps failing: the Azure AD app registration needs `Chat.ReadWrite` (Delegated) with consent and "Allow public client flows" enabled.

Use $ARGUMENTS for the action and parameters.
