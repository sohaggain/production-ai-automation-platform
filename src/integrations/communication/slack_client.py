"""
Slack connector. Requires SLACK_BOT_TOKEN in .env.
Webhook signature verification lives in src/api/routes/webhooks.py.
"""
from src.core.config import get_settings
from src.integrations.base_integration import BaseIntegration, IntegrationError


class SlackClient(BaseIntegration):
    provider_name = "slack"
    base_url = "https://slack.com/api"

    def __init__(self):
        self.settings = get_settings()

    def _headers(self) -> dict:
        if not self.settings.slack_bot_token:
            raise IntegrationError(self.provider_name, "SLACK_BOT_TOKEN is not configured.")
        return {"Authorization": f"Bearer {self.settings.slack_bot_token}", "Content-Type": "application/json"}

    def post_message(self, channel: str, text: str) -> dict:
        return self._request("POST", "/chat.postMessage", json={"channel": channel, "text": text})
