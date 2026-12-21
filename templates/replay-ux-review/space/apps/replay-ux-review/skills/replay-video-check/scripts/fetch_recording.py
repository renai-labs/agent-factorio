"""Download one session recording from PostHog as the rasterizer's input: one `[window_id, event]` JSON line per event.

usage: python3 -I fetch_recording.py <host> <project_id> <session_id> <secret env name> <out.jsonl>

<host> is the PostHog API host, such as https://us.posthog.com. The key is never in this process: the secret's env var
holds the placeholder `ren:<NAME>`, and Ren's egress swaps in the real key on the hosts the secret allows. The
recording's snapshot API lists its blocks, then serves them at most 20 per request.
"""
import json
import os
import sys
import urllib.error
import urllib.request

host, project, session, label, out = sys.argv[1:6]
base = f"{host.rstrip('/')}/api/environments/{project}/session_recordings/{session}/snapshots"
headers = {'Authorization': f"Bearer {os.environ.get(label) or 'ren:' + label}", 'Accept': 'application/json'}
BATCH = 20


def get(url):
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return response.read()
    except urllib.error.HTTPError as error:
        detail = error.read().decode(errors='replace')[:300]
        hint = {401: 'the secret is missing or not sent to this host', 403: 'the key lacks session_recording:read',
                404: 'no such recording in this project'}.get(error.code, '')
        sys.exit(f'PostHog answered {error.code} ({hint}): {detail}')


sources = json.loads(get(base + '?blob_v2=true')).get('sources') or []
keys = sorted(int(s['blob_key']) for s in sources if s.get('source') == 'blob_v2')
if not keys:
    sys.exit('PostHog lists no blocks for this recording yet; recordings can take up to an hour to appear.')
lines = 0
# Split on newlines only: compressed events hold raw bytes that str.splitlines() would also break on.
with open(out, 'wb') as handle:
    for start in range(0, len(keys), BATCH):
        chunk = keys[start:start + BATCH]
        body = get(f'{base}?source=blob_v2&start_blob_key={chunk[0]}&end_blob_key={chunk[-1]}')
        for line in body.split(b'\n'):
            if line.strip():
                handle.write(line.strip() + b'\n')
                lines += 1
print(json.dumps({'session_id': session, 'blocks': len(keys), 'events': lines, 'file': out}))
