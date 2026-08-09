from fastapi import APIRouter, Depends

from src.api.deps import require_permission
from src.core.rbac import Permission
from src.rag.ingestion import content_hash, ingest_document
from src.rag.retriever import generate_answer, retrieve

router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/ingest")
def ingest(payload: dict, current_user=Depends(require_permission(Permission.RAG_INGEST))):
    document_id = content_hash(payload["text"])[:16]
    chunk_count = ingest_document(document_id, payload["text"], payload.get("metadata", {}))
    return {"document_id": document_id, "chunks_ingested": chunk_count}


@router.post("/query")
def query(payload: dict, current_user=Depends(require_permission(Permission.RAG_QUERY))):
    chunks = retrieve(payload["query"], top_k=payload.get("top_k", 5))
    return generate_answer(payload["query"], chunks)
