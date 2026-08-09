"""
Asana project management connector. Requires ASANA_ACCESS_TOKEN in .env.
"""
from src.core.config import get_settings
from src.integrations.base_integration import BaseIntegration, IntegrationError


class AsanaClient(BaseIntegration):
    provider_name = "asana"
    base_url = "https://app.asana.com/api/1.0"

    def __init__(self):
        self.settings = get_settings()

    def _headers(self) -> dict:
        if not self.settings.asana_access_token:
            raise IntegrationError(self.provider_name, "ASANA_ACCESS_TOKEN is not configured.")
        return {"Authorization": f"Bearer {self.settings.asana_access_token}"}

    def create_task(self, project_gid: str, name: str, notes: str = "") -> dict:
        body = {"data": {"projects": [project_gid], "name": name, "notes": notes}}
        return self._request("POST", "/tasks", json=body)
