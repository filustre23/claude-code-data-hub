---
name: connection-sharepoint
description: "Read and write SharePoint and OneDrive files via Microsoft Graph — list sites and drives, read, upload, move, and share documents."
argument-hint: [site] [path]
requires: [sharepoint]
---

Browse, read, write, and manage files in SharePoint and OneDrive via the Microsoft Graph API.

## Connection Details

- **Auth**: Client credentials flow (application secret) — `MS_GRAPH_TENANT_ID`, `MS_GRAPH_CLIENT_ID`, `MS_GRAPH_CLIENT_SECRET`, read from the environment if set, else from GCP Secret Manager
- **API Base**: https://graph.microsoft.com/v1.0
- **Tenant**: Acme Health (single tenant)
- **Permissions**: Sites.ReadWrite.All, Files.ReadWrite.All

Every snippet below resolves credentials with the same `_c()` helper:
environment first, Secret Manager as fallback. **Do not replace it with a bare
`gcloud secrets` fetch** — in some environments that fetch is denied by design
and the env vars are the only working path.

> The Teams agent (`claude-data-agent`) is one such environment. It is denied
> the Secret Manager values on purpose — the app behind them is
> `Mail.Read`-consented — and instead gets the env vars pre-set to a mail-less
> app whose reach is a small allowlist of sites (`DataAgentDeliveries` write,
> `F-Drive` read). Consequences there:
>
> - Site search and list-sites return **only the allowlist**, not the tenant. An
>   empty result means "not granted", not "does not exist".
> - Personal OneDrive folders are not reachable. Someone sharing a folder with a
>   colleague grants this app nothing — auth is app-only, so delegated shares
>   are invisible to it.
> - A `403` on Secret Manager is **not** the problem to report. Use the env
>   vars. Widening reach means a `Sites.Selected` grant, never a Secret Manager
>   binding on `MS_GRAPH_*`.

### Working under `Sites.Selected`

`list-sites` and `search-sites` below call `GET /sites?search=*`, which requires
tenant-wide read and returns **403** for a `Sites.Selected` app. That 403 means
"this app cannot enumerate", not "no access". Address a known site directly
instead:

```bash
uv run python -c "
import os, subprocess, httpx, urllib.parse
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}'}
site = httpx.get('https://graph.microsoft.com/v1.0/sites/acme0.sharepoint.com:/sites/<site-name>', headers=h).json()['id']
drive = httpx.get(f'https://graph.microsoft.com/v1.0/sites/{site}/drive', headers=h).json()['id']
p = urllib.parse.quote('<folder/path>')
r = httpx.get(f'https://graph.microsoft.com/v1.0/drives/{drive}/root:/{p}:/children', headers=h, params={'\$select':'name,size'})
for i in sorted(r.json().get('value', []), key=lambda x: x['name']):
    print(f\"{i['size']:>10}  {i['name']}\")
"
```

**Always `urllib.parse.quote()` the folder path.** Real folder names contain
`&` and spaces (`1. FP&A/Month end Financial packets`); pasting them raw returns
`400`. Filenames are hand-made and often carry trailing or doubled spaces — glob
on a substring, never exact-match a constructed name.

## Instructions

1. **Parse $ARGUMENTS** for the action and parameters.

2. **Get access token** via client credentials flow:
   ```python
   import os, subprocess, httpx
   _c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
   tenant, client_id, client_secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
   token_resp = httpx.post(
       f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token',
       data={'grant_type': 'client_credentials', 'client_id': client_id, 'client_secret': client_secret, 'scope': 'https://graph.microsoft.com/.default'}
   )
   token = token_resp.json()['access_token']
   headers = {'Authorization': f'Bearer {token}'}
   ```

3. **Execute action** via `uv run python -c`:

## Operations

Each action below has a ready-to-run recipe in
[references/operations.md](references/operations.md) — open that file for the
action you need rather than reading all of them.

- **`list-sites`**
- **`search-sites`** `<query>`
- **`list-drives`** `<site_id>`
- **`list-files`** `<drive_id> [path]`
- **`read`** `<drive_id> <path>`
- **`download`** `<drive_id> <path> [local_path]`
- **`upload`** `<drive_id> <remote_path> <local_file>`
- **`move`** `<drive_id> <item_path> <dest_folder_path>`
- **`copy`** `<drive_id> <item_path> <dest_folder_path> [new_name]`
- **`create-folder`** `<drive_id> <parent_path> <folder_name>`
- **`delete`** `<drive_id> <path>`
- **`search`** `<query> [site_id]`
- **`sharing-link`** `<drive_id> <path> [type]`
