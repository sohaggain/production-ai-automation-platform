"""
Application entrypoint. Run with:
    uvicorn src.main:app --reload
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app

from src.api.routes import agents, approvals, auth, health, rag, webhooks
from src.core.config import get_settings
from src.core.logging import configure_logging, get_logger

settings = get_settings()
configure_logging()
logger = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("application_startup", env=settings.app_env)
    yield
    logger.info("application_shutdown")


app = FastAPI(
    title="Production AI Automation Platform",
    description="AI Agent + RAG + MCP + CRM/PM/Communication/Payments automation platform.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.app_debug else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix=settings.api_v1_prefix)
app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(agents.router, prefix=settings.api_v1_prefix)
app.include_router(rag.router, prefix=settings.api_v1_prefix)
app.include_router(approvals.router, prefix=settings.api_v1_prefix)
app.include_router(webhooks.router, prefix=settings.api_v1_prefix)

app.mount("/metrics", make_asgi_app())
