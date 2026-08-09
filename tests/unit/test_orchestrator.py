from src.agents.base_agent import AgentContext, BaseAgent
from src.agents.orchestrator import Orchestrator


class DummyAgent(BaseAgent):
    name = "dummy"

    def run(self, context: AgentContext) -> AgentContext:
        context.data["dummy_ran"] = True
        return context


class FailingAgent(BaseAgent):
    name = "failing"

    def run(self, context: AgentContext) -> AgentContext:
        raise RuntimeError("simulated failure")


class ApprovalAgent(BaseAgent):
    name = "needs_approval"
    requires_human_approval = True

    def run(self, context: AgentContext) -> AgentContext:
        context.requires_approval = True
        context.approval_reason = "test approval"
        return context


def test_orchestrator_runs_all_steps_successfully():
    orchestrator = Orchestrator(steps=[DummyAgent()])
    result = orchestrator.run(run_id="test-1", initial_data={})
    assert result.status == "succeeded"
    assert result.context.data["dummy_ran"] is True


def test_orchestrator_stops_on_failure():
    orchestrator = Orchestrator(steps=[DummyAgent(), FailingAgent(), DummyAgent()])
    result = orchestrator.run(run_id="test-2", initial_data={})
    assert result.status == "failed"
    assert result.error is not None


def test_orchestrator_pauses_for_approval():
    orchestrator = Orchestrator(steps=[DummyAgent(), ApprovalAgent(), DummyAgent()])
    result = orchestrator.run(run_id="test-3", initial_data={})
    assert result.status == "awaiting_approval"
    assert result.context.requires_approval is True
