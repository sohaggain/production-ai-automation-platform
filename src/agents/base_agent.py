"""
BaseAgent — common contract every specialized agent implements.

Design principle: agents are pure, testable units. They receive a typed input,
return a typed output, and declare which tools/integrations they need. The
Orchestrator owns retries, timeouts, cost accounting, and human-approval gating —
individual agents stay simple and single-purpose.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from src.core.logging import get_logger

logger = get_logger("agents")


@dataclass
class AgentContext:
    """Shared state passed between agents in a workflow (LangGraph-style state object)."""
    run_id: str
    data: dict[str, Any] = field(default_factory=dict)
    token_usage: int = 0
    cost_usd: float = 0.0
    requires_approval: bool = False
    approval_reason: str | None = None


class BaseAgent(ABC):
    name: str = "base_agent"
    requires_human_approval: bool = False  # override True for irreversible/external actions

    @abstractmethod
    def run(self, context: AgentContext) -> AgentContext:
        """Execute this agent's step, mutate and return the shared context."""
        raise NotImplementedError

    def _log_start(self, context: AgentContext) -> None:
        logger.info("agent_step_start", agent=self.name, run_id=context.run_id)

    def _log_end(self, context: AgentContext) -> None:
        logger.info("agent_step_end", agent=self.name, run_id=context.run_id,
                     tokens=context.token_usage, cost_usd=context.cost_usd)
