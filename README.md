# Jira MCP connection checks

These checks accompany the [llmclient.dev Jira MCP guide](https://llmclient.dev/jira-mcp/). They do not change tickets, permissions or credentials.

## Connect a test client

In a test directory choose one client. The Claude Code command registers an HTTP server in local scope. Run /mcp in that project and authenticate. Codex stores its definition in the active Codex profile and may start browser sign-in automatically.

```sh
claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp
```

```sh
codex mcp add atlassian --url https://mcp.atlassian.com/v2/mcp
```

If Codex still needs authentication, run `codex mcp login atlassian`. Use a test account and select only the test site. For Cursor, merge the atlassian entry in cursor-mcp.json into the project's .cursor/mcp.json. Retain unrelated entries.

## Check the endpoint without an account

```sh
python3 connection_check.py
```

Checks the expected HTTP 401 response and five Jira scopes in Atlassian's public resource metadata. It does not attempt sign-in or check a user's actual permissions.

## Count the initial tool definitions locally

Capture all pages of the first tools/list exchange using the default v2 URL and a fresh authorized client. Save each JSON response separately. Keep exports private. Exclude HTTP headers, authentication records, business data and later tool calls. The counter accepts a complete JSON-RPC response or its result object. List consecutive pages in order.

```sh
uv run --with tiktoken==0.9.0 count_tools.py page-1.json
```

Use additional arguments for subsequent pages. The counter uses o200k_base on compact UTF-8 JSON with sorted keys. It counts the full tools array and a projection containing only name, description and inputSchema. It prints counts alone. On first use the tokenizer downloads its public vocabulary. Neither measurement is a provider invoice. A client can rewrite, omit or defer schemas.

## Reproduce the guide’s Codex catalog calculation

The guide measures the definitions the Codex host exposed to its tool search. That is a different input from a raw tools/list response. For a local export of the host’s name and description entries, including TypeScript call signatures, use:

```sh
uv run --with tiktoken==0.9.0 measure_catalog.py catalog.json
```

The script selects the Atlassian entries, retains their host names, product descriptions and typed declarations, and excludes repeated host instructions. It measures a compact, sorted array once for all entries and again for names containing jira. It does not assume the model loads the entire catalog into a prompt. Published measurements and run summaries contain no account URLs, emails, authorization headers or Jira exports.

See [the two-ticket exercise](experiment.md) for the controlled read and comment comparison.

## Check the policy without a model

```sh
uv run --with mcp==2.3.0 policy_check.py
```

The in-memory example exercises the same two tool sets without a Jira account. The read-only case returns an expected unknown-tool error when called directly. The comment-enabled case accepts one fixed test comment in memory and rejects other destinations and text. This control tests what the client exposes independently of what the model decides. It does not reproduce the hosted server or run an agent.
