# MCP Architecture

## Why MCP here
The platform both **consumes** external tools via MCP (as an MCP client) and
**exposes** its own capabilities via MCP (as an MCP server), so it can plug into
a broader ecosystem of MCP-compatible agents/clients (e.g. Claude Desktop,
other internal agents) without bespoke integration code per consumer.

```mermaid
flowchart LR
    subgraph This Platform
        MCPServer[MCP Server - src/mcp/mcp_server.py]
        MCPClient[MCP Client - src/mcp/mcp_client.py]
        Agents[Agent Orchestrator]
    end
    ExternalMCPServer[External MCP Server - e.g. filesystem, another CRM] --> MCPClient
    MCPClient --> Agents
    ClaudeDesktop[Claude Desktop / other MCP client] --> MCPServer
    MCPServer --> Agents
    MCPServer --> RAGModule[RAG Module]
```

## MCP client (`src/mcp/mcp_client.py`)
Thin wrapper over the official `mcp` Python SDK's `ClientSession`. Connects to
a configured MCP server URL, lists available tools (`list_tools`), and invokes
them (`call_tool`) with typed arguments. Left as a documented skeleton pending
a concrete external MCP server to connect to — activating it is a matter of
uncommenting the SDK calls and adding `mcp` to `requirements.txt`.

## MCP server (`src/mcp/mcp_server.py`)
Exposes two tools using `FastMCP`:
- `run_agent_workflow(workflow_name, input_payload)` — triggers the same orchestrator used by the REST API.
- `query_knowledge_base(query, top_k)` — runs the RAG pipeline.

This lets any MCP-compatible client trigger platform workflows or query the knowledge base without going through the REST API/auth layer — **so in production, the MCP server transport must be secured separately** (e.g. run over a private network, or add an auth token check inside each tool function before delegating to the orchestrator).

## Tools vs. Resources vs. Prompts
- **Tools** (implemented): actions with side effects or computation (`run_agent_workflow`, `query_knowledge_base`).
- **Resources** (not yet implemented): read-only data exposure, e.g. exposing `AgentRun` history as an MCP resource for a client to browse.
- **Prompts** (not yet implemented): exposing the `prompts/*.txt` templates as MCP prompt primitives for reuse by external clients.

## Authentication
The skeleton does not yet implement per-connection auth on the MCP server — this is called out explicitly rather than glossed over. Before exposing the MCP server beyond localhost, add a bearer-token check (reusing `src/core/security.py::decode_token`) inside each `@mcp_server.tool()` function.

## Security
- Never expose the MCP server on a public interface without authentication (see above).
- Tool functions should apply the same RBAC checks as the REST equivalents — do not treat MCP as a side channel that bypasses `src/core/rbac.py`.
