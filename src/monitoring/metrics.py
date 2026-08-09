"""
Prometheus metrics exposed at /metrics for scraping by Prometheus/Grafana.
"""
from prometheus_client import Counter, Histogram

AGENT_RUN_COUNTER = Counter(
    "agent_runs_total", "Total number of agent workflow runs", ["workflow_name", "status"]
)
AGENT_RUN_LATENCY = Histogram(
    "agent_run_duration_seconds", "Agent workflow execution duration", ["workflow_name"]
)
INTEGRATION_ERROR_COUNTER = Counter(
    "integration_errors_total", "Total integration call failures", ["provider"]
)
LLM_TOKEN_COUNTER = Counter(
    "llm_tokens_total", "Total LLM tokens consumed", ["model", "direction"]  # direction: input/output
)
