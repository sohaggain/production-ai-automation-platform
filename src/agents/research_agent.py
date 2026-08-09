"""
ResearchAgent — gathers external information relevant to a lead/company before
handing off to the Sales/CRM agents. In production this would call web_search /
a news API / Clearbit-style enrichment; here it calls a pluggable `research_fn`
so the agent stays testable without network access.
"""
from typing import Callable

from src.agents.base_agent import AgentContext, BaseAgent


def default_research_fn(company_name: str) -> dict:
    """Placeholder research implementation — replace with a real data provider."""
    return {
        "company_name": company_name,
        "summary": f"No live research provider configured for '{company_name}'.",
        "signals": [],
    }


class ResearchAgent(BaseAgent):
    name = "research_agent"
    requires_human_approval = False

    def __init__(self, research_fn: Callable[[str], dict] = default_research_fn):
        self.research_fn = research_fn

    def run(self, context: AgentContext) -> AgentContext:
        self._log_start(context)
        company_name = context.data.get("company_name", "")
        result = self.research_fn(company_name)
        context.data["research_result"] = result
        self._log_end(context)
        return context
