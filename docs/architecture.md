# PO Copilot — Architecture

## 1. Tech Stack

| Layer | Technology | Role |
| --- | --- | --- |
| Runtime | Python `>=3.12`, `pydantic>=2` | Ngôn ngữ chính, validate schema và structured plan output |
| Web & Auth | `FastAPI`, `uvicorn`, Jinja2 + HTMX | REST API, session login (`Buyer` / `Planner`), giao diện web |
| Database | SQLite (`SQLAlchemy` / `sqlite3`) | Lưu dữ liệu ERP/MES/TMS giả lập, SOP metadata, proposal theo phiên bản, audit log và transaction |
| LLM & Agent | `langchain>=1.0`, `langchain-openai>=1.0` | Gọi model, structured output và tool-calling |
| Orchestration & Memory | `langgraph>=1.0`, `langgraph-checkpoint-sqlite` | Routing (`demand`/`supply`/`logistics`/`SOP`), xử lý lỗi nguồn, short-term/what-if checkpoint và long-term preference |
| RAG & VectorDB | `Docling` (hoặc `MarkItDown`), `Chroma`, `rank-bm25>=0.2` | Chuẩn hóa SOP (`.pdf`/`.docx`) sang Markdown, chunk theo mục, lọc hiệu lực, hybrid search, query rewriting và reranking |
| Tool Protocol | `mcp>=1.0` (`FastMCP`), `langchain-mcp-adapters>=0.3`, `httpx>=0.27` | 3 MCP server chỉ đọc cho `ERP`, `MES`, `TMS` |
| Multi-Agent & File Agent | `a2a-sdk>=1.1`, `deepagents>=0.7` | Giao tiếp A2A giữa 6 agent và tạo tệp kế hoạch Markdown trong thư mục sandbox |
| Observability & Cost | `langsmith>=0.4`, `langfuse>=3` | Tracing, đo độ trễ, token, chi phí và giới hạn ngân sách |
| Evaluation & Testing | `ragas>=0.3,<0.4`, `deepeval>=3`, `pytest>=8`, `playwright` | Đánh giá RAG, regression CI cho agent và E2E hai vai trò trên trình duyệt |

## 2. Source Code Structure

```text
project/
├── pyproject.toml                 # Dependencies và cấu hình pytest
├── .env.example                   # Biến môi trường mẫu (API key, tracing, budget limits)
├── data/
│   ├── source/                    # Dữ liệu nguồn giả lập (chỉ đọc với Deep Agent)
│   │   ├── seed_data.json         # Dữ liệu mẫu ERP, MES, TMS (hoặc export .xlsx/.csv) và tài khoản Buyer / Planner
│   │   └── sops/                  # Tài liệu SOP gốc có phiên bản (.pdf, .docx, .md — vd: sop_late_v1.pdf)
│   ├── outputs/                   # Thư mục đầu ra cho tệp kế hoạch Markdown
│   └── app.db                     # SQLite database
├── src/
│   └── po_copilot/
│       ├── main.py                # FastAPI entrypoint
│       ├── config.py              # Settings, call/budget limits, sandbox paths
│       ├── db/
│       │   ├── models.py          # User, ERP/MES/TMS records, SOP, ProposalVersion, AuditLog
│       │   ├── repository.py      # Query và transaction phê duyệt
│       │   └── seed.py            # Lệnh seed và reset dữ liệu mẫu
│       ├── web/
│       │   ├── auth.py            # Session auth và phân quyền Buyer / Planner
│       │   ├── routes.py          # Chat, What-If, SOP viewer, Draft, Queue, History
│       │   └── templates/         # Giao diện web
│       ├── tools/
│       │   ├── forecast.py        # Hàm tính dự báo tồn kho và mô phỏng what-if xác định
│       │   ├── mcp_erp.py         # FastMCP server chỉ đọc cho ERP (PO, vật tư, tồn kho)
│       │   ├── mcp_mes.py         # FastMCP server chỉ đọc cho MES (tiêu thụ, công suất)
│       │   ├── mcp_tms.py         # FastMCP server chỉ đọc cho TMS (trạng thái, lịch giao)
│       │   └── mcp_client.py      # LangChain MCP Adapter kết nối 3 server
│       ├── rag/
│       │   ├── parser.py          # Pipeline A: chuẩn hóa SOP (.pdf, .docx, .md) sang Markdown giữ mục/bảng/số trang
│       │   ├── indexer.py         # Pipeline A: chunk theo mục, gắn metadata hiệu lực, index VectorDB và BM25
│       │   ├── retriever.py       # Pipeline B: lọc hiệu lực, hybrid retrieval, query rewriting và reranking
│       │   └── citations.py       # Định dạng trích dẫn (tên SOP, phiên bản, mục, trang)
│       ├── agents/
│       │   ├── graph.py           # LangGraph workflow, routing theo nguồn và xử lý lỗi
│       │   ├── memory.py          # Short-term/what-if checkpoint và long-term preference
│       │   ├── demand_signal.py   # Demand Signal Agent (MES)
│       │   ├── supply_capacity.py # Supply Capacity Agent (ERP)
│       │   ├── logistics.py       # Logistics Optimisation Agent (TMS + SOP)
│       │   ├── production.py      # Production Planning Agent (Forecast + công suất)
│       │   ├── scenario.py        # Scenario Planning Agent (giải quyết xung đột A vs B, soạn Draft)
│       │   ├── execution.py       # Execution Agent (Verification Loop + HITL handoff)
│       │   ├── a2a.py             # A2A Agent Cards, handoff contract và timeout
│       │   └── summary.py         # Deep Agent xuất tệp kế hoạch Markdown trong sandbox
│       ├── governance/
│       │   ├── rules.py           # Luật kiểm chứng BR-01..BR-05 và đối chiếu nguồn độc lập
│       │   ├── guardrails.py      # Kiểm soát quyền thao tác, chống prompt injection, che PII/secret
│       │   └── budget.py          # Giới hạn lượt gọi model và theo dõi chi phí
│       └── observability/
│           └── tracing.py         # LangSmith / Langfuse tracing và Trace ID
├── evals/
│   ├── dataset.json               # Bộ câu hỏi đánh giá và adversarial cases
│   ├── run_ragas.py               # Đánh giá RAG với RAGAS
│   ├── run_deepeval.py            # Đánh giá agent với DeepEval
│   └── cost_benchmark.py          # Ước tính ROI và so sánh tối ưu token theo context
└── tests/
    ├── unit/                      # Unit tests (forecast, rules, RBAC, budget, sandbox)
    ├── integration/               # Integration tests (MCP ERP/MES/TMS, routing, memory, transaction)
    └── e2e/                       # Playwright E2E tests (Buyer & Planner)
```

## 3. Architecture Overview Diagram

```mermaid
flowchart TB
    subgraph UI["Client Layer (Browser)"]
        Buyer["Buyer UI: Chat, What-If, SOP Viewer, Draft, My Proposals"]
        Planner["Planner UI: Approval Queue, Plan File & Evidence Review"]
    end

    subgraph Web["Application & Security Boundary (FastAPI)"]
        Auth["Auth & RBAC Guard (Session, Buyer / Planner)"]
        API["Web Routes & Proposal Service"]
        Guard["Guardrails & Budget Limiter (PII Mask, Call Limit)"]
    end

    subgraph Orchestration["AI Harness & A2A Multi-Agent Layer"]
        Router["LangGraph Router & What-If Checkpoint Memory"]
        subgraph A2A["A2A Multi-Agent Flow (Trace ID + Source Version)"]
            DemandAg["Demand Signal Agent"]
            SupplyAg["Supply Capacity Agent"]
            LogAg["Logistics Optimisation Agent"]
            ProdAg["Production Planning Agent"]
            ScenAg["Scenario Planning Agent (Conflict Resolution)"]
            ExecAg["Execution Agent (Verification Loop + HITL)"]
        end
        DeepAg["Deep Agent (Markdown Plan File Writer)"]
    end

    subgraph DataTools["Federated MCP Tools, Forecast, RAG & Storage"]
        MCP_ERP["FastMCP ERP (Read-only)"]
        MCP_MES["FastMCP MES (Read-only)"]
        MCP_TMS["FastMCP TMS (Read-only)"]
        Forecast["Deterministic Forecast Tool"]
        RAG_Ingest["Pipeline A: Doc Parser (PDF/DOCX to MD) & Indexer"]
        RAG["Pipeline B: SOP RAG Retriever (Hybrid + Rewrite + Rerank)"]
        VecIdx[("Chroma + BM25 Index")]
        DB[("SQLite DB: ERP/MES/TMS, Proposals, Audit, Checkpoints")]
        SrcDir[("data/source/ Read-only (SOP PDF/DOCX + Seed)")]
        OutDir[("data/outputs/ Plan Files")]
    end

    subgraph Ops["Observability & Evaluation"]
        Trace["LangSmith / Langfuse (Traces, Latency, Tokens, Cost)"]
        Eval["RAGAS / DeepEval / Pytest + Playwright"]
    end

    Buyer --> Auth
    Planner --> Auth
    Auth --> API
    API --> Guard
    Guard --> Router
    API --> DB

    Router -->|"Chat / What-If"| MCP_ERP
    Router -->|"Chat / What-If"| MCP_MES
    Router -->|"Chat / What-If"| MCP_TMS
    Router -->|"Chat / What-If"| Forecast
    Router -->|"Chat"| RAG
    Router -->|"Disruption Plan"| DemandAg
    Router -->|"Disruption Plan"| SupplyAg
    Router -->|"Disruption Plan"| LogAg

    DemandAg -->|"A2A"| ProdAg
    SupplyAg -->|"A2A"| ProdAg
    LogAg -->|"A2A"| ProdAg
    ProdAg -->|"A2A"| ScenAg
    ScenAg -->|"A2A"| ExecAg
    ExecAg -->|"Verified"| DeepAg

    DemandAg --> MCP_MES
    SupplyAg --> MCP_ERP
    LogAg --> MCP_TMS
    LogAg --> RAG
    ProdAg --> Forecast
    ExecAg --> MCP_ERP
    ExecAg --> MCP_TMS
    ExecAg --> Forecast
    ExecAg --> RAG

    MCP_ERP --> DB
    MCP_MES --> DB
    MCP_TMS --> DB
    SrcDir -->|"Offline Ingest"| RAG_Ingest
    RAG_Ingest --> VecIdx
    RAG --> VecIdx
    DeepAg -.->|"Read-only"| DB
    DeepAg -->|"Write Plan File"| OutDir

    Guard -.-> Trace
    Router -.-> Trace
    A2A -.-> Trace
    Eval -.-> API

    classDef ui fill:#eff6ff,stroke:#2563eb,color:#1e3a8a
    classDef sec fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef orch fill:#f0fdf4,stroke:#16a34a,color:#14532d
    classDef data fill:#f8fafc,stroke:#475569,color:#0f172a
    classDef ops fill:#faf5ff,stroke:#7c3aed,color:#4c1d95

    class Buyer,Planner ui
    class Auth,API,Guard sec
    class Router,DemandAg,SupplyAg,LogAg,ProdAg,ScenAg,ExecAg,DeepAg orch
    class MCP_ERP,MCP_MES,MCP_TMS,Forecast,RAG_Ingest,RAG,VecIdx,DB,SrcDir,OutDir data
    class Trace,Eval ops
```

## 4. Workflow Diagrams

### 4.1 End-to-End Workflow

```mermaid
flowchart TD
    Start(["Buyer đặt câu hỏi, chạy what-if hoặc lập kế hoạch ứng phó"]) --> CheckAuth{"Hợp lệ quyền và ngân sách gọi model?"}
    CheckAuth -->|"Không"| Deny["Từ chối thao tác hoặc dừng do vượt hạn mức"]
    CheckAuth -->|"Có"| Intent{"LangGraph phân loại truy vấn"}

    Intent -->|"Demand"| CallMES["Gọi MCP MES + Forecast Tool"]
    Intent -->|"Supply"| CallERP["Gọi MCP ERP"]
    Intent -->|"Logistics"| CallTMS["Gọi MCP TMS"]
    Intent -->|"SOP"| CallRAG["Truy xuất SOP qua RAG (lọc bản còn hiệu lực)"]
    Intent -->|"What-If / Kết hợp"| MultiSrc["Gọi song song ERP/MES/TMS + Forecast + RAG"]
    Intent -->|"Thiếu hoặc mơ hồ PO ID"| AskPO["Hỏi lại PO ID, không dùng PO cũ"]

    CallMES --> ErrCheck{"Nguồn có lỗi kết nối?"}
    CallERP --> ErrCheck
    CallTMS --> ErrCheck
    CallRAG --> ErrCheck
    MultiSrc --> ErrCheck
    ErrCheck -->|"Có"| Partial["Trả phần đã xác minh, báo lỗi nguồn và dừng bước phụ thuộc"]
    ErrCheck -->|"Không"| Reply["Trả kết quả structured plan / so sánh A vs B kèm trích dẫn SOP"]

    Reply --> WantPlan{"Buyer tạo hoặc chỉnh sửa Draft kế hoạch?"}
    WantPlan -->|"Không"| EndChat(["Kết thúc lượt hỏi đáp"])
    WantPlan -->|"Có"| PlanAgents["6 A2A Agents phân tích và giải quyết xung đột A vs B"]

    PlanAgents --> Draft["Draft Proposal (ERP/MES/TMS + What-If + SOP + Bản nháp)"]
    Draft --> Submit["Buyer trình đề xuất"]
    Submit --> Verify{"Execution Agent kiểm chứng độc lập qua A2A"}
    Verify -->|"Timeout hoặc sai PO/phiên bản"| HandoffErr["Dừng bàn giao, ghi lỗi theo Trace ID"]
    Verify -->|"Sai ngày giao, sai dự báo hoặc thiếu SOP"| Blocked["Status: Blocked (ghi lý do cần sửa)"]
    Blocked -->|"Buyer tạo phiên bản mới"| Draft

    Verify -->|"Đạt kiểm chứng"| Summary{"Deep Agent ghi tệp kế hoạch vào data/outputs/"}
    Summary -->|"Lỗi ghi tệp"| RetryDraft["Giữ nguyên Draft, cho phép thử lại không tạo trùng"]
    RetryDraft --> Submit
    Summary -->|"Ghi thành công"| Pending["Status: Pending Approval"]

    Pending --> Reval{"Kiểm tra lại nguồn ERP/MES/TMS/SOP trước khi duyệt"}
    Reval -->|"Lỗi kết nối nguồn"| KeepPending["Giữ nguyên Pending Approval, báo lỗi kết nối"]
    Reval -->|"Nguồn hoặc nội dung đã đổi"| Stale["Status: Revalidation Required"]
    Stale -->|"Buyer tạo phiên bản mới"| Draft

    Reval -->|"Hợp lệ"| Decide{"Planner xử lý trong DB Transaction"}
    Decide -->|"Duyệt"| Approved["Status: Approved (lưu quyết định mô phỏng, không gửi thật)"]
    Decide -->|"Từ chối có lý do"| Rejected["Status: Rejected (lưu lý do)"]
    Rejected -->|"Buyer tạo phiên bản mới"| Draft

    classDef ok fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef warn fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef err fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef proc fill:#dbeafe,stroke:#2563eb,color:#1e3a8a

    class Approved ok
    class Pending,Stale,Partial,RetryDraft,KeepPending warn
    class Deny,Blocked,HandoffErr,Rejected err
    class PlanAgents,Verify,Summary,Decide proc
```

### 4.2 A2A & HITL Sequence (PO-1042)

```mermaid
sequenceDiagram
    autonumber
    actor B as Buyer
    participant W as FastAPI + Auth/Guard
    participant S1 as Demand / Supply / Logistics Agents (A2A)
    participant PP as Production Planning Agent (A2A)
    participant SP as Scenario Planning Agent (A2A)
    participant EX as Execution Agent (Verification Loop)
    participant D as Deep Agent (Sandbox)
    participant M as MCP (ERP/MES/TMS) + Forecast + RAG
    participant DB as SQLite DB
    actor P as Planner

    B->>W: Yêu cầu lập kế hoạch ứng phó PO-1042 (Trace ID: T-1042)
    W->>S1: A2A Fan-out (Trace ID, PO-1042)
    S1->>M: Đọc MES (30/ngày, công suất 40), ERP (70 hộp), TMS (ngày mới trống), SOP-LATE v1 §2
    M-->>S1: Trả dữ kiện nguồn kèm source_version
    S1->>PP: A2A Handoff (Demand + Supply + Logistics)
    PP->>M: Chạy Deterministic Forecast cho Phương án A và B
    M-->>PP: A: 0 đơn chờ cuối 10/01 · B: 10 đơn chờ (nghẽn công suất 40)
    PP->>SP: A2A Handoff (kết quả mô phỏng + cảnh báo xung đột)
    SP-->>W: Giải quyết xung đột, chọn Phương án A và trả Draft cho Buyer
    W-->>B: Hiển thị màn hình Draft

    B->>W: Trình Draft để kiểm chứng (Trace ID: T-1042)
    W->>EX: A2A Handoff (Draft + source_version)
    EX->>M: Đọc lại nguồn ERP/TMS/SOP và tính lại dự báo độc lập
    alt Bản nháp khẳng định sai ngày (vd: 09/01/2027) hoặc thiếu SOP
        EX->>DB: Lưu trạng thái Blocked + lý do
        EX-->>B: Báo Blocked và chỉ rõ mục cần sửa
    else Hợp lệ và khớp phiên bản nguồn
        EX->>D: Yêu cầu xuất tệp kế hoạch Markdown
        D->>D: Chỉ ghi vào data/outputs/ (chặn data/source/)
        D->>DB: Lưu đường dẫn tệp + chuyển Pending Approval
        D-->>B: Hồ sơ đã vào Approval Queue
    end

    P->>W: Mở hồ sơ và chọn Approve / Reject
    W->>M: Kiểm tra lại nguồn ERP/MES/TMS/SOP trước khi lưu
    alt Lỗi kết nối nguồn
        W-->>P: Báo lỗi kết nối, giữ nguyên Pending Approval
    else Nguồn đã đổi phiên bản
        W->>DB: Chuyển Revalidation Required
        W-->>P: Yêu cầu Buyer lập phiên bản mới
    else Nguồn không đổi
        W->>DB: Transaction kiểm tra quyền + trạng thái + ghi 1 quyết định duy nhất
        DB-->>P: Lưu Approved hoặc Rejected + Audit Log
    end
```

### 4.3 RAG Document Ingestion Pipeline (Pipeline A — Offline)

```mermaid
flowchart LR
    Raw["SOP Source Files (.pdf, .docx, .md)"] --> Parse["Document Parser (Docling / MarkItDown)"]
    Parse --> Norm["Normalized Markdown (Headings, Tables, Page/Section Locators)"]
    Norm --> Chunk["Section Chunker + Metadata (sop_id, version, section, status)"]
    Chunk --> Valid{"Kiểm tra chất lượng trích xuất?"}
    Valid -->|"Lỗi parse / rỗng"| Quarantine["Báo lỗi & giữ nguyên index đang chạy"]
    Valid -->|"Đạt"| Index["Upsert Chroma VectorDB + BM25 Index"]

    classDef ok fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef err fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef proc fill:#dbeafe,stroke:#2563eb,color:#1e3a8a

    class Index ok
    class Quarantine err
    class Parse,Norm,Chunk proc
```

## 5. Security Boundaries

- **Backend Auth & RBAC (`web/auth.py`, `governance/guardrails.py`)**: kiểm tra session và vai trò (`Buyer` / `Planner`) ở server cho mọi endpoint, luồng chat và tệp kế hoạch; chặn `Buyer` tự duyệt, ép "Gửi ngay" hoặc xem hồ sơ của `Buyer` khác.
- **Read-only MCP (`tools/mcp_erp.py`, `mcp_mes.py`, `mcp_tms.py`)**: chỉ cung cấp tool đọc dữ liệu giả lập, không có tool sửa PO, đổi lịch sản xuất hay gửi thông báo.
- **Deep Agent File Sandbox (`agents/summary.py`)**: chỉ đọc hồ sơ được cấp quyền và chỉ ghi tệp kế hoạch vào `data/outputs/`; chặn mọi thao tác ghi vào `data/source/`.
- **Log & Trace Masking (`observability/tracing.py`)**: che API key, token và thông tin cá nhân trước khi ghi log hoặc gửi lên LangSmith/Langfuse.
