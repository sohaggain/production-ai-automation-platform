"""
HubSpot CRM connector. Requires HUBSPOT_ACCESS_TOKEN in .env.
Docs: https://developers.hubspot.com/docs/api/crm/contacts
"""
from src.core.config import get_settings
from src.integrations.base_integration import BaseIntegration, IntegrationError


class HubSpotClient(BaseIntegration):
    provider_name = "hubspot"
    base_url = "https://api.hubapi.com"

    def __init__(self):
        self.settings = get_settings()

    def _headers(self) -> dict:
        if not self.settings.hubspot_access_token:
            raise IntegrationError(self.provider_name, "HUBSPOT_ACCESS_TOKEN is not configured.")
        return {
            "Authorization": f"Bearer {self.settings.hubspot_access_token}",
            "Content-Type": "application/json",
        }

    def upsert_contact(self, payload: dict) -> dict:
        """Creates or updates a contact. In production, search-by-email first for
        true idempotency; simplified here for clarity."""
        body = {"properties": payload}
        return self._request("POST", "/crm/v3/objects/contacts", json=body)
