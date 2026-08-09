"""
CRMAgent — creates/updates a CRM record based on prior agent output.
This is an irreversible external write, so it is flagged for human approval
by default (see AgentContext.requires_approval usage in the orchestrator).
"""
from src.agents.base_agent import AgentContext, BaseAgent
from src.integrations.crm.hubspot_client import HubSpotClient


class CRMAgent(BaseAgent):
    name = "crm_agent"
    requires_human_approval = True

    def __init__(self, crm_client: HubSpotClient | None = None):
        self.crm_client = crm_client or HubSpotClient()

    def run(self, context: AgentContext) -> AgentContext:
        self._log_start(context)
        research = context.data.get("research_result", {})
        contact_payload = {
            "company": research.get("company_name"),
            "notes": research.get("summary"),
        }
        # Flag for human approval instead of writing immediately — the orchestrator
        # will pause the workflow here until an operator approves.
        context.requires_approval = True
        context.approval_reason = f"Create/update CRM contact: {contact_payload}"
        context.data["pending_crm_payload"] = contact_payload
        self._log_end(context)
        return context

    def execute_after_approval(self, context: AgentContext) -> AgentContext:
        payload = context.data.get("pending_crm_payload", {})
        result = self.crm_client.upsert_contact(payload)
        context.data["crm_result"] = result
        return context
