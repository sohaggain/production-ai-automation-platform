"""
ReportingAgent — final step: summarizes the workflow outcome for humans.
"""
from src.agents.base_agent import AgentContext, BaseAgent


class ReportingAgent(BaseAgent):
    name = "reporting_agent"
    requires_human_approval = False

    def run(self, context: AgentContext) -> AgentContext:
        self._log_start(context)
        context.data["report"] = {
            "summary": "Workflow completed.",
            "steps_executed": list(context.data.keys()),
            "total_tokens": context.token_usage,
            "total_cost_usd": context.cost_usd,
        }
        self._log_end(context)
        return context
