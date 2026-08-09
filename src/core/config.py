"""
Centralized application configuration.
Loads all settings from environment variables via pydantic-settings.
Never hardcode secrets here — this file only defines the *shape* of config.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    app_env: str = "development"
    app_secret_key: str = "dev-secret-change-me"
    app_debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # Database
    database_url: str = "postgresql://postgres:postgres@localhost:5432/ai_platform"
    redis_url: str = "redis://localhost:6379/0"

    # Auth
    jwt_secret_key: str = "dev-jwt-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # AI providers
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    google_api_key: str = ""

    # Vector store
    vector_store_provider: str = "pgvector"
    pinecone_api_key: str = ""
    qdrant_url: str = ""

    # CRM
    hubspot_access_token: str = ""
    gohighlevel_api_key: str = ""
    salesforce_client_id: str = ""
    salesforce_client_secret: str = ""

    # Project management
    asana_access_token: str = ""
    jira_api_token: str = ""
    jira_base_url: str = ""
    notion_api_key: str = ""

    # Communication
    slack_bot_token: str = ""
    slack_signing_secret: str = ""
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""

    # Payments
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""

    # Automation
    n8n_webhook_url: str = ""

    # Monitoring
    log_level: str = "INFO"
    sentry_dsn: str = ""
    cost_alert_threshold_usd: float = 50.0


@lru_cache
def get_settings() -> Settings:
    """Cached settings accessor — avoids re-parsing env on every call."""
    return Settings()
