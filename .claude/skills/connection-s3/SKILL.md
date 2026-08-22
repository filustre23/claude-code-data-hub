---
name: connection-s3
description: "Browse, read, and download from AWS S3 buckets via boto3 — list prefixes, fetch objects, inspect keys."
argument-hint: [bucket/prefix]
requires: [s3]
---

Browse and read files from AWS S3 buckets using `boto3` with credentials from GCP Secret Manager.

## Connection Details

- **Account**: `240169695907`
- **Auth**: AWS IAM service account (`claude-code-s3-readonly`) — credentials stored in GCP Secret Manager (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`)
- **Region**: `us-east-1`

## Instructions

1. **Parse $ARGUMENTS** for the action and parameters. Supported actions:
   - **list-buckets**: List accessible S3 buckets
   - **list** (default): List objects in a bucket
   - **read**: Read a file's contents
   - **search**: Search for files by name pattern
   - **download-url**: Generate a pre-signed download URL

2. **Connection**: Fetch credentials from Secret Manager, then create a boto3 client:
   ```bash
   AWS_ACCESS_KEY_ID=$(gcloud secrets versions access latest --secret=AWS_ACCESS_KEY_ID --project=acme-analytics-prod)
   AWS_SECRET_ACCESS_KEY=$(gcloud secrets versions access latest --secret=AWS_SECRET_ACCESS_KEY --project=acme-analytics-prod)
   ```

3. **Execute the action** using a Python script via `uv run`:

   ### List buckets
   ```bash
   uv run python -c "
   import subprocess, boto3
   key = subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret=AWS_ACCESS_KEY_ID','--project=acme-analytics-prod']).decode().strip()
   secret = subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret=AWS_SECRET_ACCESS_KEY','--project=acme-analytics-prod']).decode().strip()
   s3 = boto3.client('s3', aws_access_key_id=key, aws_secret_access_key=secret, region_name='us-east-1')
   for b in s3.list_buckets()['Buckets']:
       print(f\"{b['CreationDate'].strftime('%Y-%m-%d %H:%M:%S')}  {b['Name']}\")
   "
   ```

   ### List objects in a bucket
   ```bash
   uv run python -c "
   import subprocess, boto3
   key = subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret=AWS_ACCESS_KEY_ID','--project=acme-analytics-prod']).decode().strip()
   secret = subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret=AWS_SECRET_ACCESS_KEY','--project=acme-analytics-prod']).decode().strip()
   s3 = boto3.client('s3', aws_access_key_id=key, aws_secret_access_key=secret, region_name='us-east-1')
   paginator = s3.get_paginator('list_objects_v2')
   count = 0
   for page in paginator.paginate(Bucket='<bucket>', Prefix='<prefix>'):
       for obj in page.get('Contents', []):
           print(f\"{obj['LastModified'].strftime('%Y-%m-%d %H:%M:%S')}  {obj['Size']:>10}  {obj['Key']}\")
           count += 1
           if count >= 500:
               print('... (truncated at 500 results)')
               raise SystemExit(0)
   "
   ```
   Replace `<bucket>` and `<prefix>` from the user's arguments. Use empty string for prefix if none given.

   ### Read a file
   ```bash
   uv run python -c "
   import subprocess, boto3, io
   key = subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret=AWS_ACCESS_KEY_ID','--project=acme-analytics-prod']).decode().strip()
   secret = subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret=AWS_SECRET_ACCESS_KEY','--project=acme-analytics-prod']).decode().strip()
   s3 = boto3.client('s3', aws_access_key_id=key, aws_secret_access_key=secret, region_name='us-east-1')
   obj = s3.get_object(Bucket='<bucket>', Key='<key>')
   body = obj['Body'].read(1_000_000)  # read up to 1MB
   print(body.decode('utf-8', errors='replace')[:10000])
   "
   ```
   - For `.gz` files, decompress first: `import gzip; body = gzip.decompress(body)`
   - For `.parquet` files, download to temp file and use pyarrow:
     ```bash
     uv run python -c "
     import subprocess, boto3, pyarrow.parquet as pq
     key = subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret=AWS_ACCESS_KEY_ID','--project=acme-analytics-prod']).decode().strip()
     secret = subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret=AWS_SECRET_ACCESS_KEY','--project=acme-analytics-prod']).decode().strip()
     s3 = boto3.client('s3', aws_access_key_id=key, aws_secret_access_key=secret, region_name='us-east-1')
     s3.download_file('<bucket>', '<key>', '/tmp/_s3_preview.parquet')
     t = pq.read_table('/tmp/_s3_preview.parquet')
     print(t.schema)
     print(t.to_pandas().head(20).to_string())
     "
     ```
   - For CSV files, format output as a markdown table

   ### Search for files
   ```bash
   uv run python -c "
   import subprocess, boto3
   key = subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret=AWS_ACCESS_KEY_ID','--project=acme-analytics-prod']).decode().strip()
   secret = subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret=AWS_SECRET_ACCESS_KEY','--project=acme-analytics-prod']).decode().strip()
   s3 = boto3.client('s3', aws_access_key_id=key, aws_secret_access_key=secret, region_name='us-east-1')
   paginator = s3.get_paginator('list_objects_v2')
   count = 0
   for page in paginator.paginate(Bucket='<bucket>', Prefix='<prefix>'):
       for obj in page.get('Contents', []):
           if '<pattern>'.lower() in obj['Key'].lower():
               print(f\"{obj['LastModified'].strftime('%Y-%m-%d %H:%M:%S')}  {obj['Size']:>10}  {obj['Key']}\")
               count += 1
               if count >= 100:
                   print('... (truncated at 100 matches)')
                   raise SystemExit(0)
   "
   ```

   ### Generate pre-signed download URL
   ```bash
   uv run python -c "
   import subprocess, boto3
   key = subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret=AWS_ACCESS_KEY_ID','--project=acme-analytics-prod']).decode().strip()
   secret = subprocess.check_output(['gcloud','secrets','versions','access','latest','--secret=AWS_SECRET_ACCESS_KEY','--project=acme-analytics-prod']).decode().strip()
   s3 = boto3.client('s3', aws_access_key_id=key, aws_secret_access_key=secret, region_name='us-east-1')
   url = s3.generate_presigned_url('get_object', Params={'Bucket': '<bucket>', 'Key': '<key>'}, ExpiresIn=900)
   print(url)
   "
   ```
   Default expiry: 15 minutes (900 seconds). Max: 1 hour (3600 seconds).

4. **Format results**: Present file listings as clean tables. For file contents, format based on type (CSV as markdown table, JSON as formatted blocks).

5. **If auth fails**: check that the user has `gcloud` authenticated with access to `acme-analytics-prod` project. They should run `gcloud auth application-default login`.

Use $ARGUMENTS for the action and parameters.
