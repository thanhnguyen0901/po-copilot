# PO Copilot — Architecture

## 1. Tech Stack

| Layer | Technology | Role |
| --- | --- | --- |
| Runtime | Python `>=3.12`, `pydantic>=2` | Ngôn ngữ chính và validate schema |
| Web & Auth | `FastAPI`, `uvicorn`, Jinja2 + HTMX | REST API, session login (`Buyer` / `Approver`), giao diện web |
| Database | SQLite (`SQLAlchemy` / `sqlite3`) | Lưu PO, SOP metadata, proposal theo phiên bản, audit log và transaction |
| LLM & Agent | `langchain>=1.0`, `langchain-openai>=1.0` | Gọi model, structured output và tool-calling |
| Orchestration & Memory | `langgraph>=1.0`, `langgraph-checkpoint-sqlite` | Routing theo nguồn, xử lý lỗi từng phần, short-term checkpoint và long-term preference |
| RAG & VectorDB | `Chroma`, `rank-bm25>=0.2` | Lập chỉ mục SOP theo mục, lọc hiệu lực, hybrid search, query rewriting và reranking |
| Tool Protocol | `mcp>=1.0` (`FastMCP`), `langchain-mcp-adapters>=0.3`, `httpx>=0.27` | MCP server chỉ đọc cho dữ liệu PO |
| Multi-Agent & File Agent | `a2a-sdk>=1.1`, `deepagents>=0.7` | Giao tiếp A2A giữa các agent và tạo tóm tắt Markdown trong thư mục sandbox |
| Observability & Cost | `langsmith>=0.4`, `langfuse>=3` | Tracing, đo độ trễ, token, chi phí và giới hạn ngân sách |
| Evaluation & Testing | `ragas>=0.3,<0.4`, `deepeval>=3`, `pytest>=8`, `playwright` | Đánh giá RAG, regression test hành vi agent và E2E trên trình duyệt |

## 2. Source Code Structure

```text
project/
├── pyproject.toml                 # Dependencies và cấu hình pytest
├── .env.example                   # Biến môi trường mẫu (API key, tracing, budget limits)
├── data/
│   ├── source/                    # Dữ liệu nguồn giả lập (chỉ đọc với Deep Agent)
│   │   ├── seed_data.json         # PO mẫu và tài khoản Buyer / Approver
│   │   └── sops/                  # Tài liệu SOP có phiên bản
│   ├── outputs/                   # Thư mục đầu ra cho bản tóm tắt Markdown
│   └── app.db                     # SQLite database
├── src/
│   └── po_copilot/
│       ├── main.py                # FastAPI entrypoint
│       ├── config.py              # Settings, call/budget limits, sandbox paths
│       ├── db/
│       │   ├── models.py          # User, PO, SOP, ProposalVersion, AuditLog
│       │   ├── repository.py      # Query và transaction phê duyệt
│       │   └── seed.py            # Lệnh seed và reset dữ liệu mẫu
│       ├── web/
│       │   ├── auth.py            # Session auth và phân quyền Buyer / Approver
│       │   ├── routes.py          # Chat, PO detail, SOP viewer, Draft, Queue, History
│       │   └── templates/         # Giao diện web
│       ├── tools/
│       │   ├── po_lookup.py       # Logic tra cứu PO chỉ đọc
│       │   └── mcp_server.py      # FastMCP server và MCP client adapter
│       ├── rag/
│       │   ├── indexer.py         # Chunk SOP theo mục, index VectorDB và BM25
│       │   ├── retriever.py       # Hybrid retrieval, query rewriting và reranking
│       │   └── citations.py       # Định dạng trích dẫn và lọc phiên bản còn hiệu lực
│       ├── agents/
│       │   ├── graph.py           # LangGraph workflow, routing và xử lý lỗi nguồn
│       │   ├── memory.py          # Short-term checkpoint và long-term preference
│       │   ├── lookup.py          # Lookup Agent
│       │   ├── proposal.py        # Proposal Agent
│       │   ├── verifier.py        # Verifier Agent đối chiếu độc lập với nguồn
│       │   ├── a2a.py             # A2A Agent Cards, handoff contract và timeout
│       │   └── summary.py         # Deep Agent xuất Markdown trong thư mục sandbox
│       ├── governance/
│       │   ├── rules.py           # Luật kiểm chứng ngày giao và điều kiện bắt buộc
│       │   ├── guardrails.py      # Kiểm soát quyền thao tác, chống prompt injection, che PII/secret
│       │   └── budget.py          # Giới hạn lượt gọi model và theo dõi chi phí
│       └── observability/
│           └── tracing.py         # LangSmith / Langfuse tracing và Trace ID
├── evals/
│   ├── dataset.json               # Bộ câu hỏi đánh giá và ca ngoài phạm vi
│   ├── run_ragas.py               # Đánh giá RAG với RAGAS
│   ├── run_deepeval.py            # Đánh giá agent với DeepEval
│   └── cost_benchmark.py          # So sánh token và chi phí theo cấu hình context
└── tests/
    ├── unit/                      # Unit tests (tool, rules, RBAC, budget, sandbox)
    ├── integration/               # Integration tests (MCP, routing, memory, transaction)
    └── e2e/                       # Playwright E2E tests (Buyer & Approver)
```

## 3. Architecture Overview Diagram

```mermaid
flowchart TB
    subgraph UI["Client Layer (Browser)"]
        Buyer["Buyer UI: Chat, PO Detail, SOP Viewer, Draft, My Proposals"]
        Approver["Approver UI: Approval Queue, Summary & Evidence Review"]
    end

    subgraph Web["Application & Security Boundary (FastAPI)"]
        Auth["Auth & RBAC Guard (Session, Buyer/Approver)"]
        API["Web Routes & Proposal Service"]
        Guard["Guardrails & Budget Limiter (PII Mask, Call Limit)"]
    end

    subgraph Orchestration["AI Harness & Multi-Agent Layer"]
        Router["LangGraph Router & Checkpoint Memory"]
        subgraph A2A["A2A Multi-Agent Flow (Trace ID + Source Version)"]
            LookupAg["Lookup Agent"]
            DraftAg["Proposal Agent"]
            VerifyAg["Verifier Agent (Independent Source Check)"]
        end
        DeepAg["Deep Agent (Markdown Summary Writer)"]
    end

    subgraph DataTools["Tools, Retrieval & Storage"]
        MCP["FastMCP PO Server (Read-only)"]
        RAG["SOP RAG Pipeline (Hybrid + Rewrite + Rerank)"]
        DB[("SQLite DB: PO, SOP, Proposals, Audit, Checkpoints")]
        SrcDir[("data/source/ Read-only")]
        OutDir[("data/outputs/ Summaries")]
    end

    subgraph Ops["Observability & Evaluation"]
        Trace["LangSmith / Langfuse (Traces, Latency, Tokens, Cost)"]
        Eval["RAGAS / DeepEval / Pytest + Playwright"]
    end

    Buyer --> Auth
    Approver --> Auth
    Auth --> API
    API --> Guard
    Guard --> Router
    API --> DB

    Router -->|"Proposal"| LookupAg
    Router -->|"Chat"| RAG
    Router -->|"Chat"| MCP
    LookupAg -->|"A2A"| DraftAg
    DraftAg -->|"A2A"| VerifyAg
    VerifyAg -->|"Verified"| DeepAg

    LookupAg --> MCP
    LookupAg --> RAG
    VerifyAg --> MCP
    VerifyAg --> RAG

    MCP --> DB
    RAG --> SrcDir
    DeepAg -.->|"Read-only"| DB
    DeepAg -->|"Write Markdown"| OutDir

    Guard -.-> Trace
    Router -.-> Trace
    A2A -.-> Trace
    Eval -.-> API

    classDef ui fill:#eff6ff,stroke:#2563eb,color:#1e3a8a
    classDef sec fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef orch fill:#f0fdf4,stroke:#16a34a,color:#14532d
    classDef data fill:#f8fafc,stroke:#475569,color:#0f172a
    classDef ops fill:#faf5ff,stroke:#7c3aed,color:#4c1d95

    class Buyer,Approver ui
    class Auth,API,Guard sec
    class Router,LookupAg,DraftAg,VerifyAg,DeepAg orch
    class MCP,RAG,DB,SrcDir,OutDir data
    class Trace,Eval ops
```

## 4. Workflow Diagrams

### 4.1 End-to-End Workflow

```mermaid
flowchart TD
    Start(["Buyer gửi câu hỏi hoặc yêu cầu lập đề xuất"]) --> CheckAuth{"Hợp lệ quyền và ngân sách gọi model?"}
    CheckAuth -->|"Không"| Deny["Từ chối thao tác hoặc dừng do vượt hạn mức"]
    CheckAuth -->|"Có"| Intent{"LangGraph phân loại ý định"}

    Intent -->|"Hỏi PO"| CallMCP["Gọi FastMCP PO Tool (read-only)"]
    Intent -->|"Hỏi SOP"| CallRAG["Truy xuất SOP qua RAG (lọc bản còn hiệu lực)"]
    Intent -->|"Hỏi kết hợp"| Both["Gọi song song MCP + RAG"]
    Intent -->|"Thiếu hoặc mơ hồ PO ID"| AskPO["Hỏi lại PO ID, không dùng PO cũ"]

    CallMCP --> ErrCheck{"Nguồn có lỗi kết nối?"}
    CallRAG --> ErrCheck
    Both --> ErrCheck
    ErrCheck -->|"Có"| Partial["Trả phần đã xác minh, báo lỗi nguồn và dừng bước phụ thuộc"]
    ErrCheck -->|"Không"| Reply["Trả lời kèm dữ kiện PO và trích dẫn SOP"]

    Reply --> WantDraft{"Buyer tạo hoặc chỉnh sửa Draft?"}
    WantDraft -->|"Không"| EndChat(["Kết thúc lượt hỏi đáp"])
    WantDraft -->|"Có"| Draft["Draft Proposal (PO + SOP + Hành động + Bản nháp)"]

    Draft --> Submit["Buyer trình đề xuất"]
    Submit --> Verify{"Verifier Agent kiểm chứng độc lập qua A2A"}
    Verify -->|"Timeout hoặc sai PO/phiên bản"| HandoffErr["Dừng chuyển giao, ghi lỗi theo Trace ID"]
    Verify -->|"Sai ngày giao hoặc thiếu căn cứ"| Blocked["Status: Blocked (ghi lý do cần sửa)"]
    Blocked -->|"Buyer tạo phiên bản mới"| Draft

    Verify -->|"Đạt kiểm chứng"| Summary{"Deep Agent ghi Markdown vào data/outputs/"}
    Summary -->|"Lỗi ghi tệp"| RetryDraft["Giữ nguyên Draft, cho phép thử lại không tạo trùng"]
    RetryDraft --> Submit
    Summary -->|"Ghi thành công"| Pending["Status: Pending Approval"]

    Pending --> Reval{"Kiểm tra lại nguồn PO/SOP trước khi duyệt"}
    Reval -->|"Lỗi kết nối nguồn"| KeepPending["Giữ nguyên Pending Approval, báo lỗi kết nối"]
    Reval -->|"Nguồn hoặc nội dung đã đổi"| Stale["Status: Revalidation Required"]
    Stale -->|"Buyer tạo phiên bản mới"| Draft

    Reval -->|"Hợp lệ"| Decide{"Approver xử lý trong DB Transaction"}
    Decide -->|"Duyệt"| Approved["Status: Approved (lưu quyết định, không gửi thật)"]
    Decide -->|"Từ chối có lý do"| Rejected["Status: Rejected (lưu lý do)"]
    Rejected -->|"Buyer tạo phiên bản mới"| Draft

    classDef ok fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef warn fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef err fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef proc fill:#dbeafe,stroke:#2563eb,color:#1e3a8a

    class Approved ok
    class Pending,Stale,Partial,RetryDraft,KeepPending warn
    class Deny,Blocked,HandoffErr,Rejected err
    class Verify,Summary,Decide proc
```

### 4.2 A2A & HITL Sequence (PO-1042)

```mermaid
sequenceDiagram
    autonumber
    actor B as Buyer
    participant W as FastAPI + Auth/Guard
    participant L as Lookup Agent (A2A)
    participant P as Proposal Agent (A2A)
    participant V as Verifier Agent (A2A)
    participant D as Deep Agent (Sandbox)
    participant M as FastMCP + RAG
    participant DB as SQLite DB
    actor A as Approver

    B->>W: Yêu cầu soạn đề xuất PO-1042 (Trace ID: T-1042)
    W->>L: A2A Handoff (Trace ID, PO-1042)
    L->>M: Đọc PO-1042 (MCP) và SOP-LATE v1 §2 (RAG)
    M-->>L: Giao trễ, ngày gốc 06/01/2027, ngày mới trống + SOP v1
    L->>P: A2A Handoff (dữ kiện PO/SOP + source_version)
    P-->>W: Trả Draft đề xuất cho Buyer xem/sửa
    W-->>B: Hiển thị màn hình Draft

    B->>W: Trình Draft để kiểm chứng (Trace ID: T-1042)
    W->>V: A2A Handoff (Draft + PO/SOP + source_version)
    V->>M: Đọc lại nguồn độc lập để đối chiếu
    alt Bản nháp khẳng định sai ngày (vd: 09/01/2027) hoặc thiếu SOP
        V->>DB: Lưu trạng thái Blocked + lý do
        V-->>B: Báo Blocked và chỉ rõ mục cần sửa
    else Hợp lệ và khớp phiên bản nguồn
        V->>D: Yêu cầu xuất bản tóm tắt Markdown
        D->>D: Chỉ ghi vào data/outputs/ (chặn data/source/)
        D->>DB: Lưu đường dẫn tệp + chuyển Pending Approval
        D-->>B: Hồ sơ đã vào Approval Queue
    end

    A->>W: Mở hồ sơ và chọn Approve / Reject
    W->>M: Kiểm tra lại nguồn PO và SOP trước khi lưu
    alt Lỗi kết nối nguồn
        W-->>A: Báo lỗi kết nối, giữ nguyên Pending Approval
    else Nguồn đã đổi phiên bản
        W->>DB: Chuyển Revalidation Required
        W-->>A: Yêu cầu Buyer lập phiên bản mới
    else Nguồn không đổi
        W->>DB: Transaction kiểm tra quyền + trạng thái + ghi 1 quyết định duy nhất
        DB-->>A: Lưu Approved hoặc Rejected + Audit Log
    end
```

## 5. Security Boundaries

- **Backend Auth & RBAC (`web/auth.py`, `governance/guardrails.py`)**: kiểm tra session và vai trò ở server cho mọi endpoint, luồng chat và tệp tóm tắt; chặn Buyer tự duyệt, ép "Gửi ngay" hoặc xem hồ sơ của Buyer khác.
- **Read-only MCP (`tools/mcp_server.py`)**: chỉ cung cấp tool đọc PO, không có tool sửa PO hay gửi thông báo.
- **Deep Agent File Sandbox (`agents/summary.py`)**: chỉ đọc hồ sơ được cấp quyền và chỉ ghi bản tóm tắt vào `data/outputs/`; chặn mọi thao tác ghi vào `data/source/`.
- **Log & Trace Masking (`observability/tracing.py`)**: che API key, token và thông tin cá nhân trước khi ghi log hoặc gửi lên LangSmith/Langfuse.
