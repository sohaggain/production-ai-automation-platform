"""
Orchestrator — sequences agents into a workflow (LangGraph-style linear graph),
handling:
  - per-step timeout + retry
  - human-in-the-loop approval gating
  - cost/token accounting
  - failure isolation (one agent failing does not corrupt shared state silently)

This is intentionally a simple sequential graph. For branching/conditional workflows,
swap the `steps` list for a real LangGraph `StateGraph` — the AgentContext dataclass
is already shaped to work as LangGraph state.
"""
from dataclasses import dataclass

from src.agents.base_agent import AgentContext, BaseAgent
from src.core.logging import get_logger
from src.utils.retry import retry_with_backoff

logger = get_logger("orchestrator")


@dataclass
class WorkflowResult:
    context: AgentContext
    status: str  # succeeded | failed | awaiting_approval
    error: str | None = None


class Orchestrator:
    def __init__(self, steps: list[BaseAgent]):
        self.steps = steps

    def run(self, run_id: str, initial_data: dict) -> WorkflowResult:
        context = AgentContext(run_id=run_id, data=initial_data)

        for agent in self.steps:
            try:
                context = retry_with_backoff(lambda a=agent, c=context: a.run(c), max_attempts=3)
            except Exception as exc:  # noqa: BLE001 - we want to capture and report any agent failure
                logger.error("workflow_step_failed", agent=agent.name, run_id=run_id, error=str(exc))
                return WorkflowResult(context=context, status="failed", error=str(exc))

            if context.requires_approval:
                logger.info("workflow_paused_for_approval", agent=agent.name, run_id=run_id)
                return WorkflowResult(context=context, status="awaiting_approval")

        logger.info("workflow_succeeded", run_id=run_id)
        return WorkflowResult(context=context, status="succeeded")

    def resume_after_approval(self, context: AgentContext, resuming_agent: BaseAgent) -> WorkflowResult:
        """Called once an operator approves a pending action (e.g. CRMAgent.execute_after_approval)."""
        try:
            if hasattr(resuming_agent, "execute_after_approval"):
                context = resuming_agent.execute_after_approval(context)  # type: ignore[attr-defined]
            context.requires_approval = False
        except Exception as exc:  # noqa: BLE001
            logger.error("approval_resume_failed", agent=resuming_agent.name, error=str(exc))
            return WorkflowResult(context=context, status="failed", error=str(exc))

        remaining_index = self.steps.index(resuming_agent) + 1
        for agent in self.steps[remaining_index:]:
            context = retry_with_backoff(lambda a=agent, c=context: a.run(c), max_attempts=3)
            if context.requires_approval:
                return WorkflowResult(context=context, status="awaiting_approval")

        return WorkflowResult(context=context, status="succeeded")


def build_lead_to_report_workflow() -> Orchestrator:
    """PROJECT 09-style workflow: Research -> CRM -> Reporting (Sales/Email agents
    follow the same BaseAgent pattern and can be inserted here)."""
    from src.agents.crm_agent import CRMAgent
    from src.agents.reporting_agent import ReportingAgent
    from src.agents.research_agent import ResearchAgent

    return Orchestrator(steps=[ResearchAgent(), CRMAgent(), ReportingAgent()])
