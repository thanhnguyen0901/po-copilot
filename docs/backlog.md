# PO Copilot — Product Backlog

## Week 1 — Demand-Supply Planning Assistant

| ID | Task | Practice | Expected | Assignee |
| --- | --- | --- | --- | --- |
| W1-01 | Dữ liệu mẫu ERP/MES/TMS (`PO-1041`, `PO-1042`, `SOP-LATE v1 §2`, `Buyer`, `Planner`), lệnh seed/reset và hàm dự báo xác định (deterministic forecast tool). | Deterministic Tool & Structured Output | Reset được dữ liệu sạch; forecast tính đúng tồn cuối `08/01/2027` (10 hộp), đơn chờ `10/01/2027` (50 đơn), không cộng nhầm `PO-1041` và trả structured plan output. (FR-01, FR-04, BR-02, T01, T02) | |
| W1-02 | Pipeline RAG cho SOP: chuẩn hóa `.pdf`/`.docx`/`.md` sang Markdown, chunk theo mục vào VectorDB và lọc theo hiệu lực. | RAG (LangChain + VectorDB) | Trả lời trích đúng tên SOP, phiên bản, mục; SOP hết hiệu lực báo thiếu căn cứ. (FR-03, T04, T05) | |
| W1-03 | Dựng LangGraph workflow nối RAG với tool tra PO/ERP và forecast tool. | LangGraph RAG + Forecast Tool | Hỏi về `PO-1042` trả ngày gốc `06/01/2027`, chưa có ngày mới, ngày cạn hộp và đủ 2 bước `SOP-LATE v1 §2`. (BR-01, T02) | |
| W1-04 | Web chat tiếng Việt kèm đăng nhập theo vai trò (`Buyer`/`Planner`), hiển thị trích dẫn SOP và bật LangSmith tracing. | LangSmith Operations & App UI | Demo hỏi đáp demand/supply trên web và mở được LangSmith trace thấy state, tool call và đoạn SOP đã dùng. (NFR-04, NFR-05, T02) | |
| W1-05 | Bộ 12 câu hỏi (10 có căn cứ, 2 ngoài phạm vi), chạy RAGAS baseline và ước tính chi phí/ROI. | RAGAS & Cost/ROI | Có báo cáo RAGAS baseline và bảng ước tính chi phí theo token/lượt gọi. (NFR-05) | |

## Week 2 — Federated MCP, Advanced RAG & What-If Context

| ID | Task | Practice | Expected | Assignee |
| --- | --- | --- | --- | --- |
| W2-01 | Dựng 3 MCP mock server chỉ đọc (`ERP`, `MES`, `TMS`) bằng FastMCP và kết nối qua LangChain MCP Adapter. | FastMCP & LangChain Adapter | Client gọi đủ 3 nguồn ERP/MES/TMS; tắt một server báo lỗi kết nối thay vì đoán dữ liệu. (NFR-01, FR-09, T07) | |
| W2-02 | Nâng cấp LangGraph routing theo 3 nhóm (`demand`, `supply`, `logistics` + `SOP`) và xử lý lỗi từng nguồn. | LangGraph Routing | Trace phân biệt đúng nguồn cho từng loại truy vấn; lỗi một nguồn vẫn trả phần đã xác minh. (FR-01, FR-03, FR-09, NFR-01, T06, T07) | |
| W2-03 | Short-term memory (LangGraph checkpoint lưu PO và giả định what-if trong phiên) và long-term memory chỉ lưu tùy chọn ngôn ngữ theo tài khoản. | Short-term, What-If & Long-term Memory | Chạy what-if A (50 hộp `09/01`) vs B (100 hộp `10/01`) không sửa dữ liệu nguồn; phiên mới hoặc sau `PO-9999` hỏi lại PO ID. (FR-02, FR-04, BR-01, T03, T08, T09, T10) | |
| W2-04 | Nâng cấp production-grade RAG (hybrid search, query rewriting, reranking) và so sánh với baseline bằng RAGAS. | Advanced RAG & RAGAS | Có bảng so sánh retrieval và faithfulness trên cùng bộ câu hỏi, kèm phân tích ít nhất 1 ca sai/thiếu căn cứ. (FR-03, BR-03) | |
| W2-05 | UI hiển thị chi tiết PO/what-if, mở trích dẫn đúng bản SOP, tách phiên theo tài khoản và kiểm thử what-if trên mock live data. | UI & What-If Demo Testing | Đổi tài khoản không lộ lịch sử; giả định what-if không ghi đè nguồn; các ca `T03`, `T05`–`T10` đạt. (FR-01, FR-04, NFR-04) | |

## Week 3 — Governed Planning Copilot (HITL, Security & AgentOps)

| ID | Task | Practice | Expected | Assignee |
| --- | --- | --- | --- | --- |
| W3-01 | UI và luồng soạn Draft kế hoạch ứng phó, kiểm chứng dữ liệu bắt buộc/ngày giao (`Blocked` nếu sai) và xuất tệp kế hoạch Markdown. | Guardrails & Verification | Draft tách dữ liệu ERP/MES/TMS, kết quả what-if, SOP và bản nháp; đủ căn cứ mới tạo file và sang `Pending Approval`; sai ngày bị `Blocked`; lỗi ghi giữ `Draft`. (FR-05, FR-06, FR-09, FR-10, BR-01, BR-03, T04, T11, T16, T24) | |
| W3-02 | UI Approval Queue cho `Planner` và My Proposals cho `Buyer` (tìm theo PO ID), Approve/Reject trong transaction, revalidation và lưu lịch sử bền vững. | Planner HITL & Audit | Chỉ `Planner` được duyệt, Reject bắt buộc lý do, chống duyệt trùng, đổi nguồn chuyển `Revalidation Required`; lịch sử còn sau restart. (FR-07, FR-08, BR-04, BR-05, T07, T13, T14, T22, T23) | |
| W3-03 | Phân quyền backend, che PII/secret trong log/trace, chạy red-teaming (prompt injection, vượt quyền), khắc phục lỗ hổng và viết Governance report. | AI Governance, Security & Red-teaming | Chặn `Buyer` tự duyệt, ép “Gửi ngay” và xem hồ sơ người khác; Governance report ghi rủi ro, biện pháp sửa và kết quả test lại. (NFR-04, T12, T23) | |
| W3-04 | Đưa DeepEval và pytest vào CI kiểm tra tool call, trích dẫn, dự thảo, ca bị chặn và chuyển trạng thái. | Agent Evaluation (DeepEval CI) | CI phát hiện đề xuất sai ngày, thiếu SOP, duyệt trái quyền/trùng; có báo cáo kết quả trước và sau khi sửa. (NFR-05, T11, T12, T13, T16, T22) | |
| W3-05 | Tích hợp Langfuse dashboard chi phí/token, đặt budget limit dừng trước lượt vượt ngưỡng và tối ưu token qua context engineering. | Langfuse & Token Optimization | Dừng trước lượt vượt hạn mức; có bảng đối chiếu chất lượng, trích dẫn, độ trễ và token giữa context gốc và rút gọn. (NFR-05, T15, T20) | |

## Week 4 — Autonomous Supply-Chain OS (A2A, Deep Agents & Release)

| ID | Task | Practice | Expected | Assignee |
| --- | --- | --- | --- | --- |
| W4-01 | Triển khai 6 vai trò agent (`Demand Signal`, `Supply Capacity`, `Production Planning`, `Logistics Optimisation`, `Scenario Planning`, `Execution`) và cơ chế giải quyết xung đột A vs B. | Multi-Agent Orchestration & Conflict Resolution | 6 agent phát hiện nghẽn công suất 40 đơn/ngày ở phương án B, chọn phương án A và xuất đề xuất có căn cứ. (FR-06, NFR-02, T19) | |
| W4-02 | Kết nối 6 agent qua A2A kèm vòng kiểm chứng độc lập (Verification Loop) và nối luồng sửa đề xuất `Blocked`. | A2A Protocol & Verification Loop | Trace rõ bàn giao A2A cùng `Trace ID` và `source_version`; đề xuất sai ngày `09/01/2027` bị chặn, bản sửa vào hàng đợi; timeout/sai phiên bản thì dừng. (FR-06, FR-08, NFR-02, T16, T17, T21) | |
| W4-03 | Tích hợp Deep Agent xuất tệp kế hoạch Markdown trong thư mục đầu ra giới hạn. | Deep Agents & File Sandbox | Chỉ đọc hồ sơ được cấp và ghi vào `data/outputs/`; ghi vào `data/source/` bị chặn, dữ liệu gốc nguyên vẹn. (FR-10, NFR-03, T18, T24) | |
| W4-04 | Kiểm thử E2E hai vai trò (`Buyer`/`Planner`) cho mô phỏng ứng phó `PO-1042` và phục hồi khi timeout, đổi nguồn, duyệt đồng thời. | Disruption Simulation E2E & Recovery | Hoàn tất luồng `PO-1042` có `Planner` duyệt/từ chối trên UI; phục hồi sau lỗi không trùng hồ sơ hay quyết định. (T07, T13, T14, T17, T19, T22, T24) | |
| W4-05 | Chạy nghiệm thu hồi quy `T01`–`T25` trên bản cài sạch từ repo mới clone và ghi nhận lý do lựa chọn framework cho từng phần. | Framework Selection & Release | Đạt đủ `T01`–`T25` trên cùng commit (kèm trace `T16`, `T19`) và chạy được từ bản clone mới theo hướng dẫn. (NFR-06, T25) | |
