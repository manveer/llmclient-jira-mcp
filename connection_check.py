"""Check Atlassian's published URL and Jira scopes without a credential or a tool call."""
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

base = "https://mcp.atlassian.com"
endpoint = base + "/v2/mcp"
metadata = base + "/.well-known/oauth-protected-resource/v2/mcp"
message = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
req = Request(endpoint, data=json.dumps(message).encode(),
              headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
try:
    with urlopen(req, timeout=20) as response:
        raise SystemExit(f"Unexpected unauthenticated status: {response.status}")
except HTTPError as error:
    if error.code != 401 or metadata not in error.headers.get("WWW-Authenticate", ""):
        raise SystemExit(f"Unexpected authentication challenge: {error.code}")
    print("Unauthenticated tools/list:", error.code, json.load(error).get("error"))
with urlopen(metadata, timeout=20) as response:
    document = json.load(response)
if document["resource"] != endpoint:
    raise SystemExit("Resource identifier changed")
print("OAuth resource:", endpoint)
for scope in sorted(document["scopes_supported"]):
    if ":jira:" in scope:
        print(scope)
