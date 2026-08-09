"""
End-to-end test of a full agent workflow using stub research/CRM functions
(no external network calls) to validate the research -> CRM(approval) -> reporting flow.
"""
from unittest.mock import MagicMock

from src.agents.crm_agent import CRMAgent
from src.agents.orchestrator import Orchestrator
from src.agents.reporting_agent import ReportingAgent
from src.agents.research_agent import ResearchAgent


def test_lead_to_report_workflow_pauses_for_crm_approval():
    def fake_research(company_name: str) -> dict:
        return {"company_name": company_name, "summary": "Series B SaaS company", "signals": ["hiring"]}

    mock_crm_client = MagicMock()
    mock_crm_client.upsert_contact.return_value = {"id": "crm-123"}

    orchestrator = Orchestrator(steps=[
        ResearchAgent(research_fn=fake_research),
        CRMAgent(crm_client=mock_crm_client),
        ReportingAgent(),
    ])

    result = orchestrator.run(run_id="e2e-1", initial_data={"company_name": "Acme Inc"})

    assert result.status == "awaiting_approval"
    assert "pending_crm_payload" in result.context.data

    resumed = orchestrator.resume_after_approval(result.context, orchestrator.steps[1])
    assert resumed.status == "succeeded"
    assert resumed.context.data["crm_result"] == {"id": "crm-123"}
    assert "report" in resumed.context.data
    mock_crm_client.upsert_contact.assert_called_once()
