"""Count a saved tools/list response, or consecutive pages, without uploading it."""
import json
import sys
from pathlib import Path

import tiktoken


def count(pages):
    if not pages:
        raise ValueError("Supply at least one tools/list response")
    rows = []
    for index, page in enumerate(pages):
        result = page.get("result", page)
        if not isinstance(result.get("tools"), list):
            raise ValueError("Expected tools/list JSON, not an error or an HTTP transcript")
        if bool(result.get("nextCursor")) != (index + 1 < len(pages)):
            raise ValueError("Pass all pages of one tools/list traversal in order")
        rows.extend(result["tools"])
    names = [row["name"] for row in rows]
    if len(set(names)) != len(names):
        raise ValueError("Duplicate tools. Check that pages belong to the same connection")
    encoder = tiktoken.get_encoding("o200k_base")
    def tokens(value):
        data = json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        return len(encoder.encode_ordinary(data))
    # Keep the server response and one possible client projection separate.
    definitions = [
        {"name": row["name"], "description": row.get("description", ""), "inputSchema": row["inputSchema"]}
        for row in rows
    ]
    return {
        "encoding": encoder.name, "tools": len(rows),
        "complete_tools_array_tokens": tokens(rows),
        "name_description_input_schema_tokens": tokens(definitions),
    }


if __name__ == "__main__":
    try:
        print(json.dumps(count([json.loads(Path(p).read_text()) for p in sys.argv[1:]]), indent=2))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        raise SystemExit(f"Cannot count that export ({type(exc).__name__}). Check the JSON and page order.")
