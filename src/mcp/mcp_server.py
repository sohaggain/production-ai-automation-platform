"""
MCP server exposing this platform's own capabilities (agent runs, RAG queries,
CRM lookups) as MCP tools/resources so other MCP-compatible clients (e.g. Claude
Desktop, other agents) can call into this platform.

Skeleton using the official `mcp` Python SDK's FastMCP interface.
"""
# from mcp.server.fastmcp import FastMCP
#
# mcp_server = FastMCP("ai-automation-platform")
#
# @mcp_server.tool()
# def run_agent_workflow(workflow_name: str, input_payload: dict) -> dict:
#     """Trigger an agent workflow (e.g. 'lead_to_report') and return the result."""
#     from src.agents.orchestrator import build_lead_to_report_workflow
#     import uuid
#     orchestrator = build_lead_to_report_workflow()
#     result = orchestrator.run(run_id=str(uuid.uuid4()), initial_data=input_payload)
#     return {"status": result.status, "data": result.context.data}
#
# @mcp_server.tool()
# def query_knowledge_base(query: str, top_k: int = 5) -> dict:
#     """RAG-query the platform's ingested knowledge base."""
#     from src.rag.retriever import retrieve, generate_answer
#     chunks = retrieve(query, top_k=top_k)
#     return generate_answer(query, chunks)
#
# if __name__ == "__main__":
#     mcp_server.run(transport="stdio")

"""
NOTE: Kept as a documented skeleton rather than a live server because it
requires the `mcp` package and a running transport. Uncomment and install
`mcp` to activate. See docs/mcp-architecture.md for the full design.
"""
