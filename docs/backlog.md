# PO Copilot — Product Backlog

## Week 1 — PO Assistant & Harness Baseline

| ID | Task | Practice | Expected | Assignee |
| --- | --- | --- | --- | --- |
| W1-01 | Dữ liệu mẫu (`PO-1041`, `PO-1042`, `SOP-LATE v1 §2`, 2 Buyer, 1 Approver), lệnh seed/reset và PO lookup tool chỉ đọc. (`SC-01`, `SC-02`) | LangChain Agent & Tool | Reset được dữ liệu sạch; tra `PO-1041` đúng trạng thái và ngày 08/01/2027, `PO-9999` báo không thấy, không sửa PO. (FR-01, T01) | |
| W1-02 | Pipeline RAG cho SOP theo mục trong VectorDB, lọc theo hiệu lực. (`SC-03`) | RAG (LangChain + VectorDB) | Trả lời trích đúng tên SOP, phiên bản, mục; SOP hết hiệu lực báo thiếu căn cứ. (FR-03, T04, T05) | |
| W1-03 | Tích hợp LangChain agent gọi PO tool + RAG và bật LangSmith tracing. (`SC-04`) | Harness & LangSmith | Hỏi `PO-1042` trả ngày gốc 06/01/2027, chưa có ngày mới, đủ 2 bước mục 2; mở trace thấy tool call và đoạn SOP. (BR-01, T02) | |
| W1-04 | Web chat tiếng Việt cho Buyer kèm đăng nhập/session theo tài khoản và hiển thị trích dẫn SOP. | App UI & Session | Đăng nhập đúng hiển thị vai trò; Buyer hỏi đáp, mở được trích dẫn SOP và thử lại khi gọi model lỗi. (NFR-04, T02) | |
| W1-05 | Bộ 12 câu test (10 có căn cứ, 2 ngoài phạm vi), chạy RAGAS baseline và ước tính chi phí/ROI. | RAGAS & Cost/ROI | Có báo cáo RAGAS baseline và bảng ước tính chi phí theo token/lượt gọi. | |

## Week 2 — LangGraph, MCP, Advanced RAG & Context

| ID | Task | Practice | Expected | Assignee |
| --- | --- | --- | --- | --- |
| W2-01 | Đưa PO lookup tool lên FastMCP và kết nối qua LangChain MCP Adapter. (`SC-05`) | FastMCP & LangChain Adapter | Client gọi được PO tool qua MCP giống Tuần 1; tắt server báo lỗi kết nối thay vì đoán. (NFR-01, FR-08, T07, T10) | |
| W2-02 | Chuyển luồng sang LangGraph, routing theo loại câu hỏi (PO, SOP, kết hợp) và xử lý lỗi từng nguồn. (`SC-06`) | LangGraph Routing | Trace phân biệt 3 nhánh route; lỗi MCP hoặc RAG vẫn trả phần đã xác minh. (FR-03, FR-08, NFR-01, T06, T07) | |
| W2-03 | Short-term memory (LangGraph checkpoint theo phiên) và long-term memory chỉ lưu tùy chọn ngôn ngữ theo tài khoản. (`SC-07`) | Short-term & Long-term Memory | “Đơn đó” đúng trong cùng phiên; phiên mới, nhiều PO hoặc sau `PO-9999` thì hỏi lại PO ID. (FR-02, NFR-04, T03, T08, T09) | |
| W2-04 | Nâng cấp production-grade RAG (hybrid search, query rewriting, reranking) và so sánh với baseline bằng RAGAS. (`SC-08`) | Advanced RAG & RAGAS | Có bảng so sánh retrieval và faithfulness trên cùng bộ câu hỏi, kèm phân tích ít nhất 1 ca sai/thiếu căn cứ. (FR-03, BR-02) | |
| W2-05 | UI chi tiết PO (có làm mới nguồn), xem đúng bản SOP, tách phiên theo tài khoản và kiểm thử ngữ cảnh. | UI & Context Testing | Ngày nhập trong chat không đổi dữ liệu nguồn; đổi tài khoản không lộ phiên cũ; `T03`, `T05`–`T10` đạt. (FR-01, FR-03, BR-01, NFR-04) | |

## Week 3 — Copilot Proposal, HITL, Governance & Cost

| ID | Task | Practice | Expected | Assignee |
| --- | --- | --- | --- | --- |
| W3-01 | UI và luồng soạn Draft từ chat, kiểm chứng dữ liệu bắt buộc/ngày giao (`Blocked` nếu sai) và xuất tóm tắt Markdown. (`SC-09`) | Guardrails & Verification | Màn hình Draft tách PO, SOP, hành động, bản nháp; đủ căn cứ mới xuất file và sang `Pending Approval`; sai ngày bị `Blocked`; lỗi ghi giữ `Draft`. (FR-04, FR-05, FR-08, FR-09, BR-01, BR-02, T04, T11, T16, T24) | |
| W3-02 | UI Approval Queue & My Proposals (tìm theo PO ID), xử lý Approve/Reject trong transaction, revalidation và lưu lịch sử bền vững. (`SC-10`) | Human-in-the-Loop & Audit | Chỉ Approver được duyệt, Reject có lý do, chống duyệt trùng, đổi nguồn chuyển `Revalidation Required`; lịch sử còn sau restart. (FR-06, FR-07, BR-03, BR-04, T07, T13, T14, T22, T23) | |
| W3-03 | Phân quyền backend, che PII/secret trong log/trace, red-teaming và viết Governance report. (`SC-10`) | AI Governance & Red-teaming | Chặn Buyer tự duyệt, ép “Gửi ngay” và xem hồ sơ người khác; có báo cáo rủi ro và kết quả kiểm thử lại sau sửa. (NFR-04, T12, T23) | |
| W3-04 | Kiểm thử tự động với DeepEval và pytest (tool call, trích dẫn, dự thảo, thiếu dữ liệu, chuyển trạng thái). (`SC-11`) | Agent Evaluation (DeepEval) | Bắt được lỗi sai ngày, thiếu SOP, duyệt trái quyền/trùng; có báo cáo trước và sau sửa. (T11, T12, T13, T16, T22) | |
| W3-05 | Tích hợp Langfuse theo dõi token/chi phí, giới hạn lượt gọi model và so sánh 2 cấu hình context. (`SC-12`) | Langfuse & Token Optimization | Dừng trước lượt vượt ngưỡng thử nghiệm; có bảng đối chiếu chất lượng, độ trễ và token giữa 2 context. (NFR-05, T15, T20) | |

## Week 4 — Multi-Agent Verification, A2A, Deep Agents & Release

| ID | Task | Practice | Expected | Assignee |
| --- | --- | --- | --- | --- |
| W4-01 | Tách 3 agent (tra cứu, lập đề xuất, kiểm chứng độc lập) và nối vòng sửa đề xuất `Blocked`. (`SC-13`) | Multi-Agent Verification Loop | Đề xuất sai ngày 09/01/2027 bị chặn trước bước duyệt; bản sửa qua kiểm chứng vào hàng đợi, bản cũ giữ lý do chặn. (FR-05, FR-07, BR-01, T16, T21) | |
| W4-02 | Kết nối 3 agent qua A2A, kiểm tra `Trace ID`, `PO ID` và phiên bản nguồn ở mỗi handoff. (`SC-14`) | A2A Protocol | Trace rõ thứ tự bàn giao cùng `Trace ID`; sai hồ sơ, sai phiên bản hoặc timeout thì dừng. (NFR-02, T17) | |
| W4-03 | Tích hợp Deep Agent xuất bản tóm tắt Markdown trong thư mục đầu ra giới hạn. (`SC-15`) | Deep Agents & File Sandbox | Chỉ đọc hồ sơ được cấp và ghi thư mục đầu ra; ghi vào thư mục nguồn bị chặn, dữ liệu gốc nguyên vẹn. (FR-09, NFR-03, T18, T24) | |
| W4-04 | Kiểm thử E2E hai tài khoản (Buyer/Approver) và phục hồi khi timeout, đổi nguồn, duyệt đồng thời. (`SC-16`) | E2E & Fault Recovery | Hoàn tất luồng `PO-1042` trên UI (duyệt và từ chối); phục hồi sau lỗi không trùng hồ sơ hay quyết định. (T07, T13, T14, T17, T19, T22, T24) | |
| W4-05 | Chạy nghiệm thu `T01`–`T25` trên bản cài sạch (kèm ca cũ Tuần 1) và ghi nhận lựa chọn framework. (`SC-16`) | Framework Selection & Release | Đạt đủ `T01`–`T25` trên cùng commit (có trace `T16`, `T19`), chạy được từ repo mới clone và giải trình chọn framework. (NFR-06, T25) | |
