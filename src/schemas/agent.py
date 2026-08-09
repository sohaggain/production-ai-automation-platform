from typing import Any
from pydantic import BaseModel


class AgentRunRequest(BaseModel):
    workflow_name: str
    input_payload: dict[str, Any]


class AgentRunResponse(BaseModel):
    id: str
    workflow_name: str
    status: str
    output_payload: dict[str, Any] | None = None
    cost_usd: float
    token_usage: int

    model_config = {"from_attributes": True}


class ApprovalDecision(BaseModel):
    approve: bool
    notes: str | None = None
