---
name: connection-sharepoint
description: "Read/write SharePoint and OneDrive files."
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

### list-sites
List all accessible SharePoint sites.
```bash
uv run python -c "
import os, subprocess, httpx, json
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}'}
resp = httpx.get('https://graph.microsoft.com/v1.0/sites?search=*&\$top=50', headers=h)
for s in resp.json().get('value', []):
    print(f\"{s['id'][:40]:<42} | {s.get('displayName',''):<40} | {s.get('webUrl','')}\")
"
```

### search-sites <query>
Search for a SharePoint site by name.
```bash
uv run python -c "
import os, subprocess, httpx
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}'}
resp = httpx.get('https://graph.microsoft.com/v1.0/sites?search=<query>', headers=h)
for s in resp.json().get('value', []):
    print(f\"{s['id'][:40]:<42} | {s.get('displayName',''):<40} | {s.get('webUrl','')}\")
"
```

### list-drives <site_id>
List document libraries (drives) in a SharePoint site.
```bash
uv run python -c "
import os, subprocess, httpx
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}'}
resp = httpx.get('https://graph.microsoft.com/v1.0/sites/<site_id>/drives', headers=h)
for d in resp.json().get('value', []):
    print(f\"{d['id']:<50} | {d.get('name',''):<30} | {d.get('driveType','')}\")
"
```

### list-files <drive_id> [path]
List files and folders in a drive. Optionally provide a folder path.
```bash
# Root level
uv run python -c "
import os, subprocess, httpx
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}'}
# Use /root/children for root, or /root:/<path>:/children for subfolders
url = 'https://graph.microsoft.com/v1.0/drives/<drive_id>/root/children'
# For a subfolder: url = 'https://graph.microsoft.com/v1.0/drives/<drive_id>/root:/<path>:/children'
resp = httpx.get(url + '?\$top=200', headers=h)
for item in resp.json().get('value', []):
    kind = 'folder' if 'folder' in item else 'file'
    size = item.get('size', 0)
    name = item.get('name', '')
    modified = item.get('lastModifiedDateTime', '')[:16]
    print(f\"{kind:<6} | {size:>10} | {modified} | {name}\")
"
```

### read <drive_id> <path>
Read a file's contents. Supports text, CSV, JSON, and Excel files.
```bash
uv run python -c "
import os, subprocess, httpx, json
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}'}
# Get file metadata and download URL
meta = httpx.get('https://graph.microsoft.com/v1.0/drives/<drive_id>/root:/<path>', headers=h).json()
dl_url = meta.get('@microsoft.graph.downloadUrl', '')
if not dl_url:
    print(json.dumps(meta, indent=2)); raise SystemExit(1)
content = httpx.get(dl_url).content
name = meta.get('name', '')
if name.endswith(('.xlsx', '.xls')):
    import openpyxl, io
    wb = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    for sheet in wb.sheetnames:
        ws = wb[sheet]
        print(f'--- Sheet: {sheet} ---')
        for i, row in enumerate(ws.iter_rows(values_only=True)):
            print('\t'.join(str(c) if c is not None else '' for c in row))
            if i >= 200: print('... truncated'); break
elif name.endswith('.json'):
    print(json.dumps(json.loads(content), indent=2)[:10000])
else:
    print(content.decode('utf-8', errors='replace')[:10000])
"
```

### download <drive_id> <path> [local_path]
Download a file to `/tmp/` (or a specified local path).
```bash
uv run python -c "
import os, subprocess, httpx, pathlib
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}'}
meta = httpx.get('https://graph.microsoft.com/v1.0/drives/<drive_id>/root:/<path>', headers=h).json()
dl_url = meta['@microsoft.graph.downloadUrl']
content = httpx.get(dl_url).content
dest = pathlib.Path('<local_path or /tmp/>' + meta['name'])
dest.write_bytes(content)
print(f'Downloaded {meta[\"name\"]} ({len(content):,} bytes) to {dest}')
"
```

### upload <drive_id> <remote_path> <local_file>
Upload a local file to SharePoint/OneDrive. For files under 4MB uses simple upload; larger files use upload session.
```bash
uv run python -c "
import os, subprocess, httpx, pathlib
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/octet-stream'}
local = pathlib.Path('<local_file>')
data = local.read_bytes()
if len(data) < 4_000_000:
    resp = httpx.put(f'https://graph.microsoft.com/v1.0/drives/<drive_id>/root:/<remote_path>:/content', headers=h, content=data, timeout=120)
    print(f'Uploaded {local.name} ({len(data):,} bytes) → {resp.json().get(\"webUrl\", \"\")}')
else:
    # Create upload session for large files
    sess_h = {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json'}
    sess = httpx.post(f'https://graph.microsoft.com/v1.0/drives/<drive_id>/root:/<remote_path>:/createUploadSession', headers=sess_h, json={'item': {'name': local.name}}).json()
    upload_url = sess['uploadUrl']
    chunk_size = 3_276_800  # 3.125 MB
    for i in range(0, len(data), chunk_size):
        chunk = data[i:i+chunk_size]
        end = min(i+chunk_size, len(data)) - 1
        ch = {'Content-Range': f'bytes {i}-{end}/{len(data)}'}
        resp = httpx.put(upload_url, headers=ch, content=chunk, timeout=120)
    print(f'Uploaded {local.name} ({len(data):,} bytes)')
"
```

### move <drive_id> <item_path> <dest_folder_path>
Move a file or folder to a different location within the same drive.
```bash
uv run python -c "
import os, subprocess, httpx, json
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json'}
# Get the item ID
item = httpx.get('https://graph.microsoft.com/v1.0/drives/<drive_id>/root:/<item_path>', headers=h).json()
# Get the destination folder ID
dest = httpx.get('https://graph.microsoft.com/v1.0/drives/<drive_id>/root:/<dest_folder_path>', headers=h).json()
# Move the item
resp = httpx.patch(f'https://graph.microsoft.com/v1.0/drives/<drive_id>/items/{item[\"id\"]}', headers=h, json={'parentReference': {'id': dest['id']}})
print(f'Moved {item[\"name\"]} → {dest.get(\"name\",\"\")}/ (status: {resp.status_code})')
"
```

### copy <drive_id> <item_path> <dest_folder_path> [new_name]
Copy a file or folder to a different location.
```bash
uv run python -c "
import os, subprocess, httpx, json
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json'}
item = httpx.get('https://graph.microsoft.com/v1.0/drives/<drive_id>/root:/<item_path>', headers=h).json()
dest = httpx.get('https://graph.microsoft.com/v1.0/drives/<drive_id>/root:/<dest_folder_path>', headers=h).json()
body = {'parentReference': {'driveId': '<drive_id>', 'id': dest['id']}}
if '<new_name>': body['name'] = '<new_name>'
resp = httpx.post(f'https://graph.microsoft.com/v1.0/drives/<drive_id>/items/{item[\"id\"]}/copy', headers=h, json=body)
print(f'Copy initiated for {item[\"name\"]} → {dest.get(\"name\",\"\")}/ (status: {resp.status_code})')
"
```

### create-folder <drive_id> <parent_path> <folder_name>
Create a new folder.
```bash
uv run python -c "
import os, subprocess, httpx, json
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json'}
url = 'https://graph.microsoft.com/v1.0/drives/<drive_id>/root:/<parent_path>:/children'
body = {'name': '<folder_name>', 'folder': {}, '@microsoft.graph.conflictBehavior': 'fail'}
resp = httpx.post(url, headers=h, json=body)
r = resp.json()
print(f'Created folder: {r.get(\"name\",\"\")} (id: {r.get(\"id\",\"\")})')
"
```

### delete <drive_id> <path>
Delete a file or folder. **Use with caution — this is not easily reversible.**
```bash
uv run python -c "
import os, subprocess, httpx
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}'}
item = httpx.get('https://graph.microsoft.com/v1.0/drives/<drive_id>/root:/<path>', headers=h).json()
resp = httpx.delete(f'https://graph.microsoft.com/v1.0/drives/<drive_id>/items/{item[\"id\"]}', headers=h)
print(f'Deleted: {item.get(\"name\",\"\")} (status: {resp.status_code})')
"
```

### search <query> [site_id]
Search for files across SharePoint by name or keyword.
```bash
uv run python -c "
import os, subprocess, httpx
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}'}
# Search across all drives, or within a specific site
url = 'https://graph.microsoft.com/v1.0/drives/<drive_id>/root/search(q=\\'<query>\\')'
# Or site-scoped: 'https://graph.microsoft.com/v1.0/sites/<site_id>/drive/root/search(q=\\'<query>\\')'
resp = httpx.get(url, headers=h)
for item in resp.json().get('value', []):
    kind = 'folder' if 'folder' in item else 'file'
    path = item.get('parentReference', {}).get('path', '')
    print(f\"{kind:<6} | {item.get('name',''):<50} | {path}\")
"
```

### sharing-link <drive_id> <path> [type]
Create a sharing link for a file. Type: `view` (default) or `edit`.
```bash
uv run python -c "
import os, subprocess, httpx, json
_c = lambda n: os.environ.get(n) or subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret='+n,'--project=acme-analytics-prod']).decode().strip()
tenant, cid, secret = _c('MS_GRAPH_TENANT_ID'), _c('MS_GRAPH_CLIENT_ID'), _c('MS_GRAPH_CLIENT_SECRET')
tok = httpx.post(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token', data={'grant_type':'client_credentials','client_id':cid,'client_secret':secret,'scope':'https://graph.microsoft.com/.default'}).json()['access_token']
h = {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json'}
item = httpx.get('https://graph.microsoft.com/v1.0/drives/<drive_id>/root:/<path>', headers=h).json()
link_type = '<type or view>'
resp = httpx.post(f'https://graph.microsoft.com/v1.0/drives/<drive_id>/items/{item[\"id\"]}/createLink', headers=h, json={'type': link_type, 'scope': 'organization'})
link = resp.json().get('link', {}).get('webUrl', '')
print(f'Sharing link ({link_type}): {link}')
"
```

4. **Format results** as readable markdown tables.

5. **If auth fails**, diagnose before reporting — the three failures look alike
   but have different fixes:
   - **`403` fetching a `MS_GRAPH_*` secret** — check `env | grep MS_GRAPH` first.
     If the env vars are set, the fetch was never needed; use them. Do not ask
     anyone to grant Secret Manager access to these secrets.
   - **`401`/`invalid_client` from the token endpoint** — the credential itself
     is wrong or expired. Check the Azure AD app registration and admin consent
     for `Sites.ReadWrite.All` / `Files.ReadWrite.All`.
   - **Token works but `403`/empty on a site or drive** — the app is not granted
     that site. This is a `Sites.Selected` grant, not a credential problem.

Use $ARGUMENTS for the action and parameters.
