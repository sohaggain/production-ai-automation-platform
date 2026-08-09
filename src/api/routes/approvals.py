from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.api.deps import require_permission
from src.core.database import get_db
from src.core.rbac import Permission
from src.models.approval import ApprovalRequest
from src.models.user import User
from src.schemas.agent import ApprovalDecision

router = APIRouter(prefix="/approvals", tags=["approvals"])


@router.get("/pending")
def list_pending(db: Session = Depends(get_db),
                  current_user: User = Depends(require_permission(Permission.AGENT_APPROVE))):
    return db.query(ApprovalRequest).filter(ApprovalRequest.status == "pending").all()


@router.post("/{approval_id}/decision")
def decide(approval_id: str, decision: ApprovalDecision, db: Session = Depends(get_db),
           current_user: User = Depends(require_permission(Permission.AGENT_APPROVE))):
    from datetime import datetime, timezone

    approval = db.get(ApprovalRequest, approval_id)
    if not approval:
        raise HTTPException(status_code=404, detail="Approval request not found")

    approval.status = "approved" if decision.approve else "rejected"
    approval.reviewed_by = current_user.id
    approval.reviewed_at = datetime.now(timezone.utc)
    db.commit()

    # In production: enqueue Orchestrator.resume_after_approval() via Celery here.
    return {"approval_id": approval_id, "status": approval.status}
