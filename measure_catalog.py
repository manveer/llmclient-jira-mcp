"""Measure a local host catalog as used in the Jira MCP guide. Python 3.11+."""
import hashlib
import json
from pathlib import Path
import sys
import tiktoken


def measure(rows):
    data = json.dumps(rows, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    return {
        "definitions": len(rows),
        "bytes": len(data.encode()),
        "o200k_base": len(tiktoken.get_encoding("o200k_base").encode_ordinary(data)),
        "sha256": hashlib.sha256(data.encode()).hexdigest(),
    }


def project(rows):
    result = []
    for item in rows:
        if not item["name"].startswith("mcp__codex_apps__atlassian_"):
            continue
        body = item["description"]
        if "```ts\n" not in body:
            raise ValueError("Expected a TypeScript declaration in each host description")
        original = body.split(" This tool is part of plugin")[0].split("\n\nJira, Confluence")[0]
        result.append({"name": item["name"], "description": original,
                       "signature": body.rsplit("```ts\n", 1)[-1].split("\n```")[0]})
    if not result:
        raise ValueError("No Atlassian host definitions found")
    return sorted(result, key=lambda tool: tool["name"])


if __name__ == "__main__":
    rows = project(json.loads(Path(sys.argv[1]).read_text()))
    print(json.dumps({"all": measure(rows),
                      "jira_names_only": measure([t for t in rows if 'jira' in t["name"]])}, indent=2))
