"""
Cost tracking for LLM/API usage. Pricing tables are approximate and should be
kept in sync with each provider's published rates — never invent numbers for
real client reporting.
"""
from src.core.logging import get_logger

logger = get_logger("cost_tracker")

# USD per 1K tokens — update when providers change pricing.
TOKEN_PRICING = {
    "claude-sonnet-4-6": {"input": 0.003, "output": 0.015},
    "gpt-4o": {"input": 0.005, "output": 0.015},
    "text-embedding-3-small": {"input": 0.00002, "output": 0.0},
}


def estimate_cost(model: str, input_tokens: int, output_tokens: int = 0) -> float:
    pricing = TOKEN_PRICING.get(model)
    if not pricing:
        logger.warning("unknown_model_pricing", model=model)
        return 0.0
    return round(
        (input_tokens / 1000) * pricing["input"] + (output_tokens / 1000) * pricing["output"], 6
    )


def check_cost_alert(total_cost_usd: float, threshold_usd: float) -> bool:
    """Returns True if a cost alert should fire (e.g. notify Slack)."""
    if total_cost_usd >= threshold_usd:
        logger.warning("cost_threshold_exceeded", total_cost_usd=total_cost_usd, threshold_usd=threshold_usd)
        return True
    return False
