from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict:
    return {"status": "ok"}


@router.get("/health/ready")
def readiness_check() -> dict:
    # In production, verify DB and Redis connectivity here.
    return {"status": "ready"}
