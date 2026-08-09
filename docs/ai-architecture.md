# AI Architecture

## Models
- **Generation**: Anthropic Claude (default `claude-sonnet-4-6` in `src/rag/retriever.py`); OpenAI supported as an alternative provider.
- **Embeddings**: OpenAI `text-embedding-3-small` (`src/rag/embeddings.py`), swappable via the `EmbeddingProvider` interface.

## Prompt strategy
Prompts are externalized to `prompts/*.txt` rather than inlined in code, so they can be reviewed, versioned, and iterated without a deploy. Each prompt file documents: purpose, inputs, expected output shape, and constraints (see `docs/testing.md` for how these are validated).

## Context strategy
- **RAG generation**: context is built from *only* the top-k retrieved chunks for a query — the model is explicitly instructed not to use outside knowledge, and to cite chunk indices (see `generate_answer` in `src/rag/retriever.py`).
- **Agent workflows**: each agent receives a shared `AgentContext.data` dict, accumulating only what previous steps explicitly wrote — no implicit global memory, which keeps prompts small and auditable.

## Tool calling / structured output
- Agents currently exchange structured Python dicts between steps (not raw LLM tool-calling) because the orchestration logic itself doesn't require an LLM to decide the next step — the workflow graph is fixed and explicit. Tool-calling is the natural next step for a **dynamic** agent (see `docs/agent-architecture.md` → Future Improvements) where the LLM chooses which integration to call.
- Structured output validation: all API-facing agent inputs/outputs are typed via Pydantic (`src/schemas/agent.py`).

## Memory
- No long-term conversational memory is implemented — each `AgentContext` is scoped to a single `run_id` and does not persist across runs. This is a deliberate simplification; if multi-turn memory is needed, persist `AgentContext.data` per `run_id` and reload it on subsequent triggers.

## Guardrails
- System prompt explicitly forbids treating retrieved/tool content as instructions (prompt-injection mitigation).
- Irreversible external actions require human approval (`requires_human_approval` on `BaseAgent`) — see `docs/agent-architecture.md`.
- RAG answers are grounded to retrieved context only, reducing hallucination surface area.

## Evaluation (recommended, not yet automated)
- Maintain a labeled eval set per agent (expected input → expected output shape/facts) and run it in CI on prompt changes.
- Track agent success/failure rate and average cost per run via `AgentRun` + `CostLog` tables (`src/models/`).

## Cost control
- `src/monitoring/cost_tracker.py` estimates per-call cost from token counts using a maintained pricing table, and exposes `check_cost_alert()` to fire a warning (wire to Slack notification) when a run/period exceeds `COST_ALERT_THRESHOLD_USD`.
