"""
Common contract for all external integrations: consistent error handling,
timeout, and retry behavior so individual clients (HubSpot, Asana, Slack, Stripe)
stay thin.
"""
import httpx

from src.core.logging import get_logger

logger = get_logger("integrations")


class IntegrationError(Exception):
    def __init__(self, provider: str, message: str, status_code: int | None = None):
        self.provider = provider
        self.status_code = status_code
        super().__init__(f"[{provider}] {message}")


class BaseIntegration:
    provider_name: str = "base"
    base_url: str = ""
    timeout_seconds: float = 10.0

    def _headers(self) -> dict:
        return {"Content-Type": "application/json"}

    def _request(self, method: str, path: str, **kwargs) -> dict:
        url = f"{self.base_url}{path}"
        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.request(method, url, headers=self._headers(), **kwargs)
                response.raise_for_status()
                return response.json() if response.content else {}
        except httpx.HTTPStatusError as exc:
            logger.error("integration_http_error", provider=self.provider_name,
                         status=exc.response.status_code, url=url)
            raise IntegrationError(self.provider_name, str(exc), exc.response.status_code) from exc
        except httpx.RequestError as exc:
            logger.error("integration_network_error", provider=self.provider_name, url=url, error=str(exc))
            raise IntegrationError(self.provider_name, f"network error: {exc}") from exc
