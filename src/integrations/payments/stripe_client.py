"""
Stripe payments connector. Requires STRIPE_SECRET_KEY in .env.
Webhook signature verification (STRIPE_WEBHOOK_SECRET) happens in
src/api/routes/webhooks.py — never trust unverified Stripe payloads.
"""
from src.core.config import get_settings


class StripeClient:
    provider_name = "stripe"

    def __init__(self):
        self.settings = get_settings()
        if not self.settings.stripe_secret_key:
            self._configured = False
        else:
            self._configured = True

    def create_checkout_session(self, price_id: str, customer_email: str, success_url: str, cancel_url: str) -> dict:
        if not self._configured:
            raise RuntimeError("STRIPE_SECRET_KEY is not configured.")
        import stripe

        stripe.api_key = self.settings.stripe_secret_key
        session = stripe.checkout.Session.create(
            mode="subscription",
            line_items=[{"price": price_id, "quantity": 1}],
            customer_email=customer_email,
            success_url=success_url,
            cancel_url=cancel_url,
        )
        return {"id": session.id, "url": session.url}
