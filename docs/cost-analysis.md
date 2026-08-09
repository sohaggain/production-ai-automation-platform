# Cost Analysis

This document explains **how** to estimate cost for this platform. It does not
invent specific dollar figures for a hypothetical deployment — actual cost
depends entirely on usage volume, which varies per deployment.

## Cost drivers
1. **LLM generation** (Claude/OpenAI) — priced per input/output token. See `TOKEN_PRICING` in `src/monitoring/cost_tracker.py` for the rates this codebase currently assumes; verify against each provider's live pricing page before relying on it for budgeting.
2. **Embeddings** — priced per input token, typically far cheaper than generation (e.g. `text-embedding-3-small` in the pricing table).
3. **Infrastructure** — compute (API + worker containers), managed Postgres, managed Redis. Costs scale with instance size/count, not request volume directly.
4. **Third-party API usage** — HubSpot/Asana/Slack/Stripe are typically flat-rate SaaS subscriptions rather than per-call, so they don't scale with this platform's request volume the way LLM tokens do — confirm against your actual plan tier.
5. **Automation platform** (n8n) — self-hosted (infrastructure cost only) or n8n Cloud (subscription tiers by execution volume) depending on deployment choice.

## How to estimate your own cost
```
monthly_llm_cost ≈ (avg_input_tokens_per_run + avg_output_tokens_per_run) 
                    × runs_per_month × price_per_1k_tokens / 1000
```
Use `AgentRun.token_usage` and `AgentRun.cost_usd` (populated per run) to derive your *actual* `avg_tokens_per_run` from real usage rather than guessing — this is the honest way to project cost at your specific volume.

## Cost controls implemented in code
- `check_cost_alert()` — threshold-based alerting hook (see `docs/monitoring.md`).
- `AgentRun.cost_usd` and `CostLog` — per-run and per-call cost persistence, so cost can be attributed to a specific workflow/user rather than only seen in aggregate provider billing.
- Human approval gating on external writes (`CRMAgent`) indirectly controls cost by preventing runaway automated actions that could trigger downstream costs (e.g. repeated CRM API calls from a misbehaving loop).

## Not claimed
This document does not state that the platform "saves $X/month" or "costs $Y to run" for any real organization — those numbers depend on actual usage and have not been measured against a production deployment.
