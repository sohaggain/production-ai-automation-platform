import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.api.deps import require_permission
from src.core.database import get_db
from src.core.rbac import Permission
from src.models.agent_run import AgentRun
from src.models.user import User
from src.queue.tasks import run_agent_workflow_task
from src.schemas.agent import AgentRunRequest, AgentRunResponse

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/run", response_model=AgentRunResponse, status_code=202)
def trigger_agent_workflow(
    payload: AgentRunRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.AGENT_RUN)),
):
    """
    Enqueues a workflow run asynchronously via Celery and returns immediately
    with status='pending'. Poll GET /agents/runs/{id} for the result, or use a
    webhook callback for push-based notification.
    """
    run_id = str(uuid.uuid4())
    run = AgentRun(id=run_id, workflow_name=payload.workflow_name, triggered_by=current_user.id, status="pending")
    db.add(run)
    db.commit()

    run_agent_workflow_task.delay(run_id, payload.input_payload)

    return AgentRunResponse(id=run_id, workflow_name=payload.workflow_name, status="pending",
                             output_payload=None, cost_usd=0.0, token_usage=0)


@router.get("/runs/{run_id}", response_model=AgentRunResponse)
def get_agent_run(run_id: str, db: Session = Depends(get_db),
                   current_user: User = Depends(require_permission(Permission.READ_ONLY))):
    from fastapi import HTTPException

    run = db.get(AgentRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Agent run not found")
    return run
