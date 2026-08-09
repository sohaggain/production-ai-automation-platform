import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, Text, Float
from sqlalchemy.orm import Mapped, mapped_column

from src.core.database import Base


class AgentRun(Base):
    """Audit record of every agent execution — required for observability and cost tracking."""
    __tablename__ = "agent_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    workflow_name: Mapped[str] = mapped_column(String(100), nullable=False)
    triggered_by: Mapped[str] = mapped_column(String(36), nullable=False)  # user id
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending/running/succeeded/failed/awaiting_approval
    input_payload: Mapped[str] = mapped_column(Text, nullable=True)
    output_payload: Mapped[str] = mapped_column(Text, nullable=True)
    error_message: Mapped[str] = mapped_column(Text, nullable=True)
    token_usage: Mapped[int] = mapped_column(default=0)
    cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
