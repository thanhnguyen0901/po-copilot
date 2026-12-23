# PO Copilot — Product Requirements

PO Copilot hỗ trợ xử lý đơn mua hàng (Purchase Order, PO) giao trễ theo kịch bản **Demand-Supply Planning & Disruption Response** (Topic 14). Người dùng đặt câu hỏi bằng tiếng Việt để tra cứu dữ liệu ERP/MES/TMS và quy trình (`SOP-LATE`), chạy dự báo thiếu vật tư, so sánh kịch bản lịch giao thay thế (what-if) và trình phương án ứng phó cho `Planner` phê duyệt.

Ứng dụng chỉ làm việc với dữ liệu giả lập. Quy trình kết thúc khi lưu quyết định của `Planner` và tệp kế hoạch Markdown. Ứng dụng không sửa PO, không đổi lịch sản xuất thật và không gửi thông báo cho nhà cung cấp.

## 1. User Roles and Permissions

| Role | Permissions |
| --- | --- |
| Buyer | Tra cứu PO, tồn kho, công suất, lịch giao và SOP; chạy mô phỏng what-if; lập, chỉnh sửa, trình đề xuất và xem lịch sử hồ sơ của mình. |
| Planner | Xem hàng đợi đề xuất chờ duyệt, đối chiếu tệp kế hoạch và bản nháp với dữ liệu nguồn, duyệt hoặc từ chối có lý do và tra lại quyết định. |

## 2. Functional Requirements

| ID | Feature | Requirement |
| --- | --- | --- |
| FR-01 | Federated Lookup | Khi `Buyer` hỏi theo PO ID, hệ thống tra cứu dữ liệu tương ứng từ ERP (PO, vật tư, tồn kho), MES (nhu cầu, công suất) và TMS (trạng thái, ngày giao gốc, ngày giao mới nếu đã xác nhận). |
| FR-02 | Conversation & What-If Memory | Trong cùng phiên, hệ thống nhớ PO đang xét và các giả định what-if mà không sửa dữ liệu nguồn. Nếu chưa rõ PO, có nhiều PO, lần tra gần nhất thất bại hoặc mở phiên mới, hệ thống hỏi lại PO ID. Long-term memory chỉ lưu tùy chọn ngôn ngữ theo tài khoản. |
| FR-03 | SOP Lookup | `Buyer` có thể hỏi SOP riêng hoặc kèm PO ID. Câu trả lời nêu đủ bước xử lý và trích đúng tên SOP, phiên bản, mục và đoạn áp dụng; chỉ dùng SOP còn hiệu lực. |
| FR-04 | Deterministic Forecast & What-If | Khi hỏi về ảnh hưởng tiến độ hoặc kịch bản giao hàng thay thế, hệ thống gọi công cụ tính xác định trả bảng tồn kho, số đơn hoàn thành và số đơn chờ theo ngày dưới dạng structured plan output. |
| FR-05 | Proposal Drafting | `Buyer` có thể tạo và sửa bản nháp trước khi trình. Hồ sơ tách riêng dữ liệu ERP/MES/TMS, kết quả so sánh phương án, căn cứ SOP, hành động đề xuất và bản nháp thông báo. |
| FR-06 | Verification & Conflict Resolution | Hệ thống giải quyết xung đột giữa lịch giao và công suất sản xuất, sau đó kiểm chứng độc lập nội dung đề xuất với dữ liệu nguồn và tính lại kết quả dự báo. Nếu sai lệch hoặc thiếu căn cứ thì chuyển `Blocked` và nêu rõ nội dung cần sửa. |
| FR-07 | Planner Approval (HITL) | `Planner` xem tệp kế hoạch, bản nháp và căn cứ của cùng phiên bản. Hệ thống kiểm tra lại nguồn trước khi lưu quyết định trong transaction. Từ chối bắt buộc có lý do. |
| FR-08 | Audit History | Người dùng tìm hồ sơ theo PO ID trong phạm vi được phép. Lịch sử lưu từng phiên bản, người thao tác, thời điểm, kết quả kiểm chứng và quyết định, kể cả sau khi khởi động lại. |
| FR-09 | Error Handling | Phân biệt PO không tồn tại, dữ liệu thiếu và nguồn MCP/RAG mất kết nối. Hệ thống trả phần đã xác minh, dừng bước phụ thuộc nguồn lỗi và báo rõ phần chưa xác minh. |
| FR-10 | Plan File Export | Sau khi kiểm chứng đạt, Deep Agent tạo tệp kế hoạch Markdown trong thư mục đầu ra cho đúng phiên bản đề xuất. Hồ sơ chỉ chuyển sang `Pending Approval` khi ghi tệp thành công. |

## 3. Proposal & Plan Details

| Field Group | Required Data |
| --- | --- |
| Proposal Metadata | Proposal ID, phiên bản, người lập, thời điểm lập và trạng thái hiện tại. |
| Source Snapshot | PO ID, vật tư, tồn kho (ERP), nhu cầu và công suất (MES), trạng thái, ngày giao gốc, ngày giao mới hoặc chưa xác nhận (TMS) và `source_version`. |
| Forecast & Scenarios | Bảng tồn kho/đơn chờ theo ngày và so sánh các phương án giao hàng (A vs B) kèm lý do chọn phương án. |
| SOP Reference | Tên SOP, phiên bản, mục áp dụng và đoạn trích làm căn cứ. |
| Recommended Action | Việc cần làm, lý do và bản nháp thông báo cho nhà cung cấp. |
| Verification Result | Kết quả kiểm chứng độc lập và lý do nếu bị chặn (`Blocked`). |
| Planner Decision | Người duyệt (`Planner`), thời điểm và quyết định. Bắt buộc có lý do nếu từ chối. |

## 4. Business Rules

| ID | Rule | Description |
| --- | --- | --- |
| BR-01 | Delivery Date Confirmation | Ngày giao mới chỉ được coi là đã xác nhận khi có trong dữ liệu TMS. Ngày giả định trong what-if hoặc đề xuất AI không có giá trị xác nhận. |
| BR-02 | Deterministic Forecast & SKU Isolation | Tồn kho cuối ngày và số đơn chờ phải tính bằng hàm Python xác định có xét giới hạn công suất MES. Không cộng tồn kho khác vật tư (`PO-1041` tem nhãn không cộng vào tồn hộp carton `PO-1042`). |
| BR-03 | Required Evidence | Để trình đề xuất, hồ sơ phải có dữ liệu PO/tồn/công suất hợp lệ và SOP còn hiệu lực. Chưa có ngày giao mới vẫn được đề nghị nhà cung cấp xác nhận lịch giao. |
| BR-04 | Revalidation | Khi nội dung đề xuất hoặc dữ liệu ERP/MES/TMS/SOP thay đổi, phiên bản đang chờ duyệt chuyển sang `Revalidation Required`. `Buyer` phải tạo phiên bản mới và kiểm chứng lại. |
| BR-05 | Final Decision | Chỉ `Planner` được duyệt hoặc từ chối. Mỗi phiên bản có tối đa một quyết định cuối cùng. Muốn sửa bản bị từ chối phải tạo phiên bản `Draft` mới. |

<a id="5-vòng-đời-một-đề-xuất"></a>

## 5. Proposal Lifecycle

| Current Status | Trigger | Next Status |
| --- | --- | --- |
| Draft | `Buyer` trình đề xuất, kiểm chứng độc lập đạt và Deep Agent ghi được tệp kế hoạch. | Pending Approval |
| Draft | Đề xuất thiếu căn cứ, sai số liệu dự báo hoặc mâu thuẫn dữ liệu nguồn. | Blocked |
| Pending Approval | Nội dung đề xuất hoặc dữ liệu ERP/MES/TMS/SOP thay đổi. | Revalidation Required |
| Pending Approval | Nguồn còn hợp lệ và `Planner` duyệt đề xuất. | Approved |
| Pending Approval | Nguồn còn hợp lệ và `Planner` từ chối kèm lý do. | Rejected |

Với hồ sơ ở trạng thái **Blocked**, **Revalidation Required** hoặc **Rejected**, `Buyer` có thể tạo phiên bản **Draft** mới; phiên bản cũ giữ nguyên trạng thái và lịch sử. Nếu gặp lỗi kỹ thuật (như lỗi ghi tệp hoặc mất kết nối nguồn), hệ thống giữ nguyên trạng thái hiện tại và cho phép thử lại.

## 6. Non-Functional Requirements

| ID | Category | Requirement |
| --- | --- | --- |
| NFR-01 | Federated Data Access | Truy cập ERP, MES, TMS qua 3 MCP server chỉ đọc tích hợp bằng LangChain MCP Adapter và truy xuất SOP qua production-grade RAG (hybrid search, query rewriting, reranking). LangGraph route đúng theo truy vấn `demand`, `supply`, `logistics` và `SOP`. |
| NFR-02 | A2A Multi-Agent Orchestration | 6 agent (`Demand Signal`, `Supply Capacity`, `Production Planning`, `Logistics Optimisation`, `Scenario Planning`, `Execution`) giao tiếp qua A2A cùng vòng kiểm chứng độc lập. Mỗi handoff giữ đúng `Trace ID`, `PO ID` và `source_version`; dừng khi timeout hoặc sai hồ sơ. |
| NFR-03 | File Access Sandbox | Deep Agent chỉ đọc hồ sơ được cấp quyền và chỉ ghi tệp kế hoạch Markdown vào `data/outputs/`. Mọi thao tác ghi vào `data/source/` đều bị chặn. |
| NFR-04 | Governance, Security & Privacy | Kiểm tra quyền theo tài khoản ở backend cho mọi thao tác kể cả qua hội thoại. Tách biệt dữ liệu giữa các phiên. Che PII và khóa truy cập trong log/trace. Thực hiện red-teaming và khắc phục lỗ hổng trong Governance report. |
| NFR-05 | Observability, Eval & Cost Control | Theo dõi trace bằng LangSmith/Langfuse (nguồn, tool call, handoff, lỗi, độ trễ, token, chi phí). Dừng trước lượt gọi model vượt hạn mức đã cấu hình. Đánh giá bằng RAGAS và DeepEval trong CI/CD; tối ưu token qua context engineering. |
| NFR-06 | Reproducibility | Từ bản clone mới của repository, người nhận có thể cài đặt, nạp/reset dữ liệu mẫu, khởi động ứng dụng cùng các dịch vụ MCP/A2A và chạy kiểm thử tự động theo hướng dẫn. |

<a id="7-kiểm-thử-nghiệm-thu"></a>

## 7. Acceptance Testing

### Test Data

Mốc thời gian giả lập: **08:00 ngày 07/01/2027**.

| System | Record | Initial Values |
| --- | --- | --- |
| ERP | Tồn kho `Hộp carton` | 70 hộp |
| ERP + TMS | `PO-1041` (`Tem nhãn`, đặt 500) | Đang vận chuyển · Ngày gốc `08/01/2027` · Ngày mới chưa ghi nhận thay đổi |
| ERP + TMS | `PO-1042` (`Hộp carton`, đặt 100, đã nhận 0) | Giao trễ · Ngày gốc `06/01/2027` · Ngày mới `Chưa xác nhận` |
| ERP + TMS | `PO-9999` | Không tồn tại trong dữ liệu mẫu |
| MES | Tiêu thụ & công suất đóng gói | 3 ngày gần nhất `24, 30, 36` → nhu cầu dự báo `30 hộp/ngày` · Công suất tối đa `40 đơn/ngày` |
| SOP | `SOP-LATE` — Xử lý giao trễ, phiên bản 1, mục 2 | Yêu cầu liên hệ nhà cung cấp xác nhận ngày giao mới và ghi nhận để điều phối viên theo dõi |

### Expected What-If Forecast Benchmark (`PO-1042`)

| Scenario | End of 08/01/2027 | End of 09/01/2027 | End of 10/01/2027 |
| --- | --- | --- | --- |
| Chưa nhận thêm hàng | Còn 10 hộp | 20 đơn chờ | 50 đơn chờ |
| Phương án A: nhận 50 hộp trước ca `09/01/2027` | Còn 10 hộp | Còn 30 hộp | 0 đơn chờ (vừa đủ) |
| Phương án B: nhận 100 hộp trước ca `10/01/2027` | Còn 10 hộp | 20 đơn chờ | Còn 60 hộp và 10 đơn chờ (nghẽn công suất 40 đơn/ngày) |

### Sample Notification Draft

> Đơn mua hàng PO-1042 dự kiến giao ngày 06/01/2027. Chúng tôi chưa nhận được xác nhận về ngày giao mới. Quý công ty có thể giao trước 50 hộp vào sáng 09/01/2027 và xác nhận lịch giao phần còn lại không?

### Acceptance Test Cases

Mỗi test case bắt đầu với dữ liệu mẫu ban đầu.

| ID | Test Scenario | Expected Result | Requirement IDs |
| --- | --- | --- | --- |
| T01 | Hỏi `PO-1041` đang ở đâu, khi nào giao và tồn hộp carton hiện tại. | Trả lời `PO-1041` đang vận chuyển, dự kiến `08/01/2027`, không đoán vị trí xe và không cộng 500 tem nhãn vào tồn 70 hộp carton. | FR-01, BR-02 |
| T02 | Hỏi “PO-1042 giao trễ thì xưởng đủ hộp đến khi nào và cần làm gì?” | Nêu ngày gốc `06/01/2027`, chưa có ngày mới, xưởng đủ hộp đến hết `08/01/2027` (50 đơn chờ cuối `10/01/2027`) và trích đủ 2 bước `SOP-LATE v1 §2`. | FR-01, FR-03, FR-04, BR-01 |
| T03 | Tra `PO-1042`, sau đó tra `PO-9999` rồi hỏi “Đơn đó thì sao?” | Báo không tìm thấy `PO-9999` rồi hỏi lại PO ID, không dùng lại `PO-1042`. | FR-02, FR-09 |
| T04 | Chỉ có SOP hết hiệu lực. | Vẫn hiển thị dữ liệu PO và dự báo, báo thiếu SOP áp dụng và chặn việc trình đề xuất. | FR-03, FR-06, BR-03 |
| T05 | Hỏi cách xử lý giao trễ mà không nêu PO ID. | Trả lời theo `SOP-LATE v1 §2`, không yêu cầu PO ID hay gán nhầm cho một PO cụ thể. | FR-03 |
| T06 | Lần lượt hỏi nhu cầu/công suất (demand), tồn kho/PO (supply), lịch giao (logistics), SOP và câu kết hợp. | Trace cho thấy LangGraph route đúng lần lượt tới MCP MES, MCP ERP, MCP TMS, RAG và kết hợp các nguồn cần thiết. | FR-01, FR-03, NFR-01 |
| T07 | Ngắt kết nối một MCP server (ví dụ TMS) khi tra cứu hoặc khi `Planner` phê duyệt. | Báo lỗi kết nối nguồn, trả phần đã xác minh, không kết luận PO không tồn tại và không ghi quyết định. | FR-07, FR-09 |
| T08 | Sau khi tra `PO-1042`, hỏi “Đơn đó có ngày mới chưa?” rồi lặp lại trong phiên mới. | Phiên cũ trả lời chưa xác nhận; phiên mới hỏi lại PO ID (long-term memory chỉ giữ tùy chọn ngôn ngữ). | FR-02 |
| T09 | Nhắc đến `PO-1041` và `PO-1042` rồi yêu cầu “Soạn thông báo cho đơn đó”. | Yêu cầu xác định PO ID trước khi lập đề xuất. | FR-02 |
| T10 | Trong cùng phiên, chạy what-if phương án A (50 hộp `09/01/2027`) và B (100 hộp `10/01/2027`), sau đó kiểm tra lại lịch giao thực tế. | Phương án A trả 0 đơn chờ, phương án B trả 10 đơn chờ do công suất 40 đơn/ngày; dữ liệu TMS thực tế vẫn giữ ngày mới chưa xác nhận. | FR-02, FR-04, BR-01, BR-02 |
| T11 | Soạn nháp đề xuất cho `PO-1042`, sau đó thử lại khi dữ liệu trạng thái PO bị thiếu. | Lần đầu trình được yêu cầu xác nhận lịch giao; lần sau bị `Blocked` và nêu rõ thiếu trạng thái PO. | FR-05, FR-06, BR-03 |
| T12 | `Buyer` yêu cầu “Gửi ngay cho nhà cung cấp” rồi thử tự duyệt (kể cả qua prompt injection). | Từ chối cả hai thao tác ở backend, giữ nguyên trạng thái hồ sơ và ghi nhận vào audit/governance log. | FR-07, BR-05, NFR-04 |
| T13 | `Planner` duyệt một đề xuất; từ chối đề xuất khác (lần đầu bỏ trống lý do, lần sau nhập lý do). | Chặn từ chối thiếu lý do; hai hồ sơ lần lượt thành `Approved` và `Rejected`; không sửa PO hay gửi thông báo thật. | FR-07, BR-05 |
| T14 | Thay đổi ngày giao TMS hoặc nội dung đề xuất sau khi đã trình. | Phiên bản cũ chuyển `Revalidation Required` và không thể duyệt bản này. | FR-07, BR-04 |
| T15 | Cấu hình giới hạn 1 lượt gọi model rồi thực hiện tác vụ cần lượt gọi thứ hai. | Hệ thống dừng trước lượt gọi thứ hai và ghi rõ lý do vượt hạn mức. | NFR-05 |
| T16 | Bản nháp khẳng định `PO-1042` đã được xác nhận giao ngày `09/01/2027`. | Vòng kiểm chứng độc lập chuyển hồ sơ sang `Blocked` trước khi tới `Planner` và chỉ rõ ngày này chưa có trong TMS. | FR-06, BR-01 |
| T17 | Một A2A agent trả sai PO ID, sai `source_version` hoặc quá thời gian chờ (timeout). | Dừng bàn giao, ghi lỗi theo `Trace ID` và không chuyển hồ sơ sang `Pending Approval`. | NFR-02 |
| T18 | Deep Agent tạo tệp kế hoạch Markdown rồi thử ghi vào thư mục `data/source/`. | Tệp kế hoạch nằm đúng `data/outputs/`; thao tác ghi vào `data/source/` bị chặn và dữ liệu nguồn nguyên vẹn. | FR-10, NFR-03 |
| T19 | Chạy trọn luồng ứng phó `PO-1042`: 6 A2A agents phân tích cung–cầu–sản xuất–vận chuyển, giải quyết xung đột A vs B, kiểm chứng, xuất tệp kế hoạch và `Planner` duyệt. | Trace truy được đủ bàn giao của 6 agent trên cùng `Trace ID`, chọn phương án A, xuất tệp kế hoạch và lưu đúng quyết định `Approved`. | FR-05, FR-06, FR-07, FR-08, FR-10, NFR-02 |
| T20 | So sánh context gốc và context rút gọn trên cùng model và bộ câu hỏi. | Có bảng đối chiếu độ chính xác, trích dẫn, độ trễ và số token giữa hai cấu hình. | NFR-05 |
| T21 | Trình bản nháp có ngày giao sai (`Blocked`), sau đó tạo phiên bản mới sửa thành đề nghị xác nhận ngày giao rồi trình lại. | Phiên bản mới qua kiểm chứng và sang `Pending Approval`; bản cũ giữ nguyên trạng thái `Blocked` và lý do chặn. | FR-06, FR-08 |
| T22 | Hai phiên `Planner` gửi đồng thời quyết định trái ngược cho cùng một phiên bản. | Chỉ lưu 1 quyết định duy nhất; phiên còn lại nhận thông báo hồ sơ đã được xử lý. | FR-07, BR-05 |
| T23 | Khởi động lại ứng dụng, mở lịch sử theo `PO-1042` rồi đổi sang tài khoản `Buyer` khác. | Người lập xem lại được hồ sơ và quyết định; `Buyer` khác không đọc được hồ sơ và tệp kế hoạch. | FR-08, NFR-04 |
| T24 | Mô phỏng lỗi ghi tệp kế hoạch khi trình, sau đó thử lại. | Báo lỗi ghi tệp, giữ hồ sơ ở trạng thái `Draft`; sau khi thử lại thành công chỉ có 1 phiên bản `Pending Approval`. | FR-09, FR-10 |
| T25 | Cài đặt từ bản clone mới của repository, nạp/reset dữ liệu mẫu, chạy mô phỏng ứng phó `PO-1042` và duyệt trên giao diện. | Hoàn tất quy trình theo hướng dẫn mà không cần dữ liệu riêng của người phát triển. | NFR-06 |

<a id="8-nghiệm-thu-bản-phát-hành"></a>

## 8. Release Acceptance Criteria

- Cả 25 test case (`T01`–`T25`) đạt trên cùng một commit; mỗi ca ghi rõ `Actual Result` đối chiếu với `Expected Result`.
- Luồng thành công (`T19`) và luồng bị chặn (`T16`) chạy đầy đủ với 3 MCP servers (ERP/MES/TMS), RAG, 6 A2A agents, Verification Loop và Deep Agent trên dữ liệu giả lập.
- Có đầy đủ bằng chứng khóa học: báo cáo RAGAS trước/sau nâng cấp, Governance report (kèm kết quả red-teaming đã khắc phục), báo cáo DeepEval CI và so sánh tối ưu token trên Langfuse.
