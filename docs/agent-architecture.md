# Agent Architecture

## Agent roles (current workflow: `lead_to_report`)
```mermaid
flowchart LR
    Research[ResearchAgent] --> CRM[CRMAgent - requires approval]
    CRM -->|approved| Reporting[ReportingAgent]
    CRM -->|rejected| Halt[Workflow ends: rejected]
```

| Agent | Role | External writes? | Human approval? |
|---|---|---|---|
| `ResearchAgent` | Gathers company/lead context | No (read-only, pluggable data source) | No |
| `CRMAgent` | Stages + writes a CRM contact | Yes (HubSpot) | **Yes** — always |
| `ReportingAgent` | Summarizes the run for a human | No | No |

## State
Shared state is a single `AgentContext` dataclass (`src/agents/base_agent.py`):
```python
run_id: str
data: dict            # accumulated outputs from each agent
token_usage: int
cost_usd: float
requires_approval: bool
approval_reason: str | None
```
This shape is intentionally compatible with LangGraph's state-passing model, so the sequential `Orchestrator` can be swapped for a real `langgraph.graph.StateGraph` without changing individual agents.

## Planning / execution
Execution is currently a **fixed, linear plan** (list of `BaseAgent` steps) rather than LLM-driven dynamic planning — appropriate for this well-defined business process. Each step:
1. Logs start (`_log_start`)
2. Executes with retry (`retry_with_backoff`, 3 attempts, exponential backoff)
3. Logs end with token/cost delta
4. Checks `requires_approval` — halts the workflow if set

## Handoff
Handoff between agents is implicit via the shared `AgentContext.data` dict — each agent reads keys written by prior agents (e.g. `CRMAgent` reads `research_result` written by `ResearchAgent`). This is simple and debuggable at the cost of needing consistent key naming across agents (documented per-agent in code comments).

## Human approval workflow
1. An agent with `requires_human_approval = True` sets `context.requires_approval = True` and stages its intended action (e.g. `context.data["pending_crm_payload"]`) **without executing it**.
2. The `Orchestrator` halts and the API layer persists an `ApprovalRequest` row.
3. An operator calls `POST /approvals/{id}/decision`.
4. On approval, `Orchestrator.resume_after_approval()` calls the agent's `execute_after_approval()` method (which performs the actual external write) and continues the remaining steps.
5. On rejection, the workflow ends without the external write ever happening — the pending payload remains in the audit trail (`AgentRun.output_payload`) for review.

## Failure isolation
If any step raises after exhausting retries, the orchestrator returns `status="failed"` with the exception message captured — it does not silently swallow errors or continue with a partially-populated context into a step that depends on missing data.

## Future improvements
- Replace the fixed step list with a real LangGraph `StateGraph` to support conditional branching (e.g. skip CRM step if `research_result.signals` is empty).
- Add a `SalesAgent` and `EmailAgent` (both flagged `requires_human_approval` for outbound communication) to complete the originally scoped 5-agent pipeline (Research → Sales → CRM → Email → Reporting).
- Persist `AgentContext` snapshots at each step (not just final state) for full replay/debugging.
