# PO Copilot

AI assistant for **Demand-Supply Planning & Disruption Response** (Topic 14), focused on delayed Purchase Order (PO) triage, deterministic inventory forecasting, what-if delivery simulations, multi-agent A2A verification, and Planner human-in-the-loop approval.

## Project Documentation

- [Project Scope](docs/project-scope.md)
- [Product Requirements](docs/requirements.md)
- [Architecture](docs/architecture.md)
- [Product Backlog](docs/backlog.md)

## Quick Start

Requires Python `>=3.12`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
# Set OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL (and LANGSMITH_API_KEY if tracing is enabled)
```

Install optional dependency groups for Weeks 3–4:

```bash
pip install -e ".[governance,multiagent]"
```

## Run & Test

```bash
# Start API/Web server
uvicorn po_copilot.main:app --reload --port 8000

# Run offline unit tests (no LLM calls)
pytest tests/unit -q
```

## Week 1 Entry Points

| Task | Primary Modules |
| --- | --- |
| `W1-01` | `data/source/`, `src/po_copilot/db/`, `src/po_copilot/tools/forecast.py` |
| `W1-02` | `data/source/sops/`, `src/po_copilot/rag/` |
| `W1-03` | `src/po_copilot/agents/graph.py`, `src/po_copilot/observability/tracing.py` |
| `W1-04` | `src/po_copilot/main.py`, `src/po_copilot/web/` |
| `W1-05` | `evals/` |

All shared Pydantic contracts across modules live in `src/po_copilot/schemas.py`.
