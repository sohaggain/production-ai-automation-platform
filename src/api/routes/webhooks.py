"""
Inbound webhooks from external systems (Stripe, Slack, n8n). Every handler
verifies the request signature before trusting the payload — see docs/security.md.
"""
import hashlib
import hmac

from fastapi import APIRouter, Header, HTTPException, Request

from src.core.config import get_settings
from src.core.logging import get_logger

router = APIRouter(prefix="/webhooks", tags=["webhooks"])
logger = get_logger("webhooks")


@router.post("/stripe")
async def stripe_webhook(request: Request, stripe_signature: str = Header(None)):
    settings = get_settings()
    payload = await request.body()

    if not settings.stripe_webhook_secret:
        raise HTTPException(status_code=500, detail="Stripe webhook secret not configured")

    import stripe

    try:
        event = stripe.Webhook.construct_event(payload, stripe_signature, settings.stripe_webhook_secret)
    except (ValueError, stripe.error.SignatureVerificationError) as exc:
        logger.warning("stripe_webhook_verification_failed", error=str(exc))
        raise HTTPException(status_code=400, detail="Invalid Stripe signature") from exc

    logger.info("stripe_webhook_received", event_type=event["type"])
    # Handle event["type"] (e.g. "checkout.session.completed") here.
    return {"received": True}


@router.post("/slack")
async def slack_webhook(
    request: Request,
    x_slack_signature: str = Header(None),
    x_slack_request_timestamp: str = Header(None),
):
    settings = get_settings()
    body = await request.body()

    if not settings.slack_signing_secret:
        raise HTTPException(status_code=500, detail="Slack signing secret not configured")

    sig_basestring = f"v0:{x_slack_request_timestamp}:{body.decode()}"
    computed_signature = "v0=" + hmac.new(
        settings.slack_signing_secret.encode(), sig_basestring.encode(), hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(computed_signature, x_slack_signature or ""):
        raise HTTPException(status_code=400, detail="Invalid Slack signature")

    logger.info("slack_webhook_received")
    return {"received": True}
