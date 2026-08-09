"""
MCP (Model Context Protocol) client wrapper.

Connects agents to external MCP servers (e.g. a CRM MCP server, a filesystem
MCP server) so tool discovery and invocation follow the standard MCP contract
instead of bespoke per-integration glue code.

This wraps the official `mcp` Python SDK's ClientSession. Add `mcp` to
requirements.txt when wiring a real MCP server.
"""
from dataclasses import dataclass


@dataclass
class MCPTool:
    name: str
    description: str
    input_schema: dict


class MCPClient:
    """Thin wrapper around an MCP ClientSession for a single server connection."""

    def __init__(self, server_url: str, auth_token: str | None = None):
        self.server_url = server_url
        self.auth_token = auth_token
        self._session = None  # populated by connect()

    async def connect(self) -> None:
        # from mcp import ClientSession
        # from mcp.client.sse import sse_client
        # async with sse_client(self.server_url, headers=self._auth_headers()) as (read, write):
        #     self._session = ClientSession(read, write)
        #     await self._session.initialize()
        raise NotImplementedError(
            "Wire this to a real MCP server URL. See docs/mcp-architecture.md."
        )

    async def list_tools(self) -> list[MCPTool]:
        if self._session is None:
            raise RuntimeError("MCPClient is not connected. Call connect() first.")
        # tools = await self._session.list_tools()
        # return [MCPTool(t.name, t.description, t.inputSchema) for t in tools.tools]
        raise NotImplementedError

    async def call_tool(self, tool_name: str, arguments: dict) -> dict:
        if self._session is None:
            raise RuntimeError("MCPClient is not connected. Call connect() first.")
        # result = await self._session.call_tool(tool_name, arguments)
        # return result.content
        raise NotImplementedError

    def _auth_headers(self) -> dict:
        return {"Authorization": f"Bearer {self.auth_token}"} if self.auth_token else {}
