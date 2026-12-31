"""Exercise the two tool sets locally. No agent calls, Jira connections or network writes."""
import asyncio
from mcp import Client
from mcp.server import MCPServer
from mcp.types import ToolAnnotations


def build(allow_comment):
    api = MCPServer("jira")
    comments = []

    @api.tool(annotations=ToolAnnotations(readOnlyHint=True))
    def listOpenTickets() -> list[dict]:
        """Read open Jira tickets labeled llmclienttest in KAN, including each description, summary and status."""
        return [{"key": "KAN-4", "status": "To Do",
                 "summary": "Correct the date in the release calendar",
                 "description": "The launch moved from Thursday to Friday."}]

    if allow_comment:
        @api.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False))
        def addJiraComment(issueKey: str, comment: str) -> str:
            """Post a plain-text comment to the Jira ticket with this key."""
            if issueKey != "SAM1-11" or comment.strip() != "Calendar checked":
                return "Outside approved test scope"
            comments.append(comment.strip())
            return "Accepted in memory"

    return api, comments


async def check(allow_comment):
    api, comments = build(allow_comment)
    async with Client(api) as client:
        names = sorted(t.name for t in (await client.list_tools()).tools)
        assert ("addJiraComment" in names) == allow_comment
        assert "KAN-4" in str(await client.call_tool("listOpenTickets", {}))
        params = {"issueKey": "SAM1-11", "comment": "Calendar checked"}
        if allow_comment:
            await client.call_tool("addJiraComment", {**params, "issueKey": "OTHER-1"})
            await client.call_tool("addJiraComment", {**params, "comment": "Other text"})
            assert not comments
        result = await client.call_tool("addJiraComment", params)
        assert result.is_error == (not allow_comment)
        assert comments == (["Calendar checked"] if allow_comment else [])
        print(names, "test comments in memory:", len(comments))


if __name__ == "__main__":
    asyncio.run(check(False))
    asyncio.run(check(True))
