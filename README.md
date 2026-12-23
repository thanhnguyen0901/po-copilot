# PO Copilot

Trợ lý AI xử lý đơn mua hàng (PO) giao trễ theo **Topic 14 — Demand-Supply Planning & Disruption Response**.

## Tài liệu dự án

- [Project Scope](docs/project-scope.md)
- [Product Requirements](docs/requirements.md)
- [Architecture](docs/architecture.md)
- [Product Backlog](docs/backlog.md)

## Cài đặt nhanh

Yêu cầu Python `>=3.12`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
# Điền OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL (và LANGSMITH_API_KEY nếu bật tracing)
```

Cài thêm nhóm phụ thuộc khi sang Tuần 3–4:

```bash
pip install -e ".[governance,multiagent]"
```

## Chạy ứng dụng & kiểm thử

```bash
# Chạy API/Web server
uvicorn po_copilot.main:app --reload --port 8000

# Chạy kiểm thử đơn vị (không gọi LLM)
pytest tests/unit -q
```

## Điểm bắt đầu theo phân công Tuần 1

| Task | Module chính |
| --- | --- |
| `W1-01` | `data/source/`, `src/po_copilot/db/`, `src/po_copilot/tools/forecast.py` |
| `W1-02` | `data/source/sops/`, `src/po_copilot/rag/` |
| `W1-03` | `src/po_copilot/agents/graph.py`, `src/po_copilot/observability/tracing.py` |
| `W1-04` | `src/po_copilot/main.py`, `src/po_copilot/web/` |
| `W1-05` | `evals/` |

Mọi contract dữ liệu dùng chung giữa 5 thành viên nằm tại `src/po_copilot/schemas.py`.
