"""
Background tasks. Each task is idempotent-friendly via a deterministic run_id
passed in from the caller, so duplicate webhook deliveries don't double-execute
a workflow (check AgentRun.id before re-running in a real DB-backed implementation).
"""
from src.agents.orchestrator import build_lead_to_report_workflow
from src.core.logging import get_logger
from src.queue.celery_app import celery_app

logger = get_logger("tasks")


@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def run_agent_workflow_task(self, run_id: str, input_payload: dict) -> dict:
    try:
        orchestrator = build_lead_to_report_workflow()
        result = orchestrator.run(run_id=run_id, initial_data=input_payload)
        return {"status": result.status, "data": result.context.data, "error": result.error}
    except Exception as exc:  # noqa: BLE001
        logger.error("workflow_task_failed", run_id=run_id, error=str(exc))
        raise self.retry(exc=exc)


@celery_app.task
def ingest_document_task(document_id: str, text: str, metadata: dict) -> int:
    from src.rag.ingestion import ingest_document

    return ingest_document(document_id, text, metadata)
