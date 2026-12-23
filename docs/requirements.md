# PO Copilot — Product Requirements

PO Copilot giúp nhân viên mua hàng tra cứu Purchase Order (PO), đối chiếu quy trình xử lý giao trễ (Standard Operating Procedure, SOP) và chuẩn bị đề xuất để người có thẩm quyền phê duyệt. Người dùng có thể đặt câu hỏi bằng tiếng Việt.

Ứng dụng chỉ đọc dữ liệu giả lập. Quy trình kết thúc khi hệ thống lưu quyết định của người duyệt. Ứng dụng không gửi thông báo cho nhà cung cấp, tạo PO hay cập nhật đơn hàng.

## 1. User Roles and Permissions

| Role | Permissions |
| --- | --- |
| Buyer | Nhân viên mua hàng tra cứu PO và SOP, lập và chỉnh sửa bản nháp, trình đề xuất và xem lịch sử hồ sơ của mình. |
| Approver | Người duyệt xem danh sách đề xuất chờ xử lý, đối chiếu hồ sơ với nguồn, duyệt hoặc từ chối và tra lại quyết định. |

## 2. Functional Requirements

| ID | Feature | Requirement |
| --- | --- | --- |
| FR-01 | PO Lookup | Khi Buyer nhập PO ID hoặc đặt câu hỏi về một PO, hệ thống hiển thị PO ID, trạng thái, ngày giao dự kiến ban đầu và ngày giao mới nếu đã xác nhận. |
| FR-02 | Conversation Context | Khi Buyer hỏi tiếp về “đơn đó”, hệ thống chỉ sử dụng PO duy nhất đã xác định trong phiên. Nếu chưa rõ PO, có nhiều PO, lần tra gần nhất thất bại hoặc phiên vừa bắt đầu, hệ thống hỏi lại PO ID. |
| FR-03 | SOP Lookup | Buyer có thể hỏi về SOP riêng hoặc kèm PO ID. Câu trả lời phải nêu các bước xử lý và trích đúng tên SOP, phiên bản, mục và đoạn áp dụng. |
| FR-04 | Proposal Drafting | Buyer có thể tạo và sửa bản nháp trước khi trình. Hồ sơ phải tách riêng dữ liệu PO, căn cứ từ SOP, hành động đề xuất và nội dung thông báo dự kiến. |
| FR-05 | Proposal Verification | Trước khi chuyển hồ sơ cho Approver, hệ thống đối chiếu nội dung với PO và SOP. Nếu phát hiện sai lệch hoặc thiếu căn cứ, hệ thống chặn đề xuất và chỉ rõ nội dung cần sửa. |
| FR-06 | Approval | Approver xem bản tóm tắt, bản nháp và căn cứ của cùng phiên bản. Hệ thống kiểm tra lại nguồn trước khi lưu quyết định. Khi từ chối, Approver phải nhập lý do. |
| FR-07 | Audit History | Người dùng có thể tìm hồ sơ theo PO ID trong phạm vi được phép. Lịch sử lưu từng phiên bản, người thao tác, thời điểm, kết quả kiểm chứng và quyết định, kể cả sau khi khởi động lại. |
| FR-08 | Error Handling | Hệ thống phân biệt PO không tồn tại, dữ liệu thiếu và nguồn không truy cập được. Hệ thống trả phần đã xác minh, dừng bước phụ thuộc vào nguồn lỗi và hướng dẫn người dùng cách tiếp tục. |
| FR-09 | Proposal Summary | Sau khi kiểm chứng thành công, hệ thống tạo bản tóm tắt Markdown cho đúng phiên bản đề xuất. Hồ sơ chỉ chuyển sang chờ duyệt khi đã tạo tệp thành công. |

## 3. Proposal Details

| Field Group | Required Data |
| --- | --- |
| Proposal Metadata | Proposal ID, phiên bản, người lập, thời điểm lập và trạng thái hiện tại. |
| PO Details | PO ID, trạng thái giao hàng, ngày giao dự kiến ban đầu, ngày giao mới hoặc thông tin chưa xác nhận và phiên bản dữ liệu PO. |
| SOP Reference | Tên SOP, phiên bản, mục áp dụng và đoạn trích làm căn cứ. |
| Recommended Action | Việc cần làm, lý do và bản nháp thông báo cho nhà cung cấp. |
| Verification Result | Kết quả kiểm chứng và lý do nếu đề xuất bị chặn. |
| Approval Decision | Người duyệt, thời điểm và quyết định khi đã xử lý. Bắt buộc có lý do nếu từ chối. |

## 4. Business Rules

| ID | Rule | Description |
| --- | --- | --- |
| BR-01 | Delivery Date Confirmation | Ngày giao mới chỉ được coi là đã xác nhận khi có trong dữ liệu PO. Ngày do người dùng hoặc AI đề xuất không có giá trị xác nhận. |
| BR-02 | Required Evidence | Để trình đề xuất, hồ sơ phải có PO ID, trạng thái, ngày giao dự kiến ban đầu và SOP còn hiệu lực. Nếu chưa có ngày giao mới, Buyer vẫn có thể đề nghị nhà cung cấp xác nhận ngày giao. |
| BR-03 | Revalidation | Khi nội dung đề xuất, dữ liệu PO hoặc SOP thay đổi, phiên bản đang chờ duyệt mất hiệu lực. Buyer phải tạo phiên bản mới và thực hiện lại bước kiểm chứng. |
| BR-04 | Final Decision | Chỉ Approver được ghi quyết định. Mỗi phiên bản có tối đa một quyết định cuối cùng. Nếu muốn sửa đề xuất đã bị từ chối, Buyer phải tạo phiên bản mới. |

<a id="5-vòng-đời-một-đề-xuất"></a>

## 5. Proposal Lifecycle

| Current Status | Trigger | Next Status |
| --- | --- | --- |
| Draft | Buyer trình đề xuất, hệ thống kiểm chứng thành công và tạo được bản tóm tắt. | Pending Approval |
| Draft | Đề xuất thiếu căn cứ hoặc mâu thuẫn với dữ liệu nguồn. | Blocked |
| Pending Approval | Nội dung đề xuất, dữ liệu PO hoặc SOP thay đổi. | Revalidation Required |
| Pending Approval | Nguồn vẫn hợp lệ và Approver duyệt đề xuất. | Approved |
| Pending Approval | Nguồn vẫn hợp lệ và Approver từ chối kèm lý do. | Rejected |

Với hồ sơ ở trạng thái **Blocked**, **Revalidation Required** hoặc **Rejected**, Buyer có thể tạo phiên bản **Draft** mới. Phiên bản cũ giữ nguyên trạng thái và lịch sử. Nếu xảy ra lỗi kỹ thuật, hệ thống giữ nguyên trạng thái hiện tại và cho phép thử lại.

## 6. Non-Functional Requirements

| ID | Category | Requirement |
| --- | --- | --- |
| NFR-01 | Data Access | Hệ thống tra PO qua MCP tool chỉ đọc và truy xuất SOP bằng RAG. Câu hỏi kết hợp phải sử dụng cả hai nguồn. |
| NFR-02 | Agent Handoff | Các agent tra cứu, lập đề xuất và kiểm chứng trao đổi qua A2A. Mỗi lần chuyển giao phải giữ đúng Trace ID, PO ID và phiên bản nguồn. Hệ thống dừng xử lý nếu quá thời gian chờ hoặc nhận sai hồ sơ. |
| NFR-03 | File Access | Deep Agent chỉ được đọc hồ sơ trong phạm vi được cấp quyền và ghi bản tóm tắt vào thư mục đầu ra. Mọi thao tác ghi vào thư mục nguồn đều bị chặn. |
| NFR-04 | Access Control and Privacy | Hệ thống kiểm tra quyền theo tài khoản cho mọi thao tác, kể cả yêu cầu qua hội thoại. Dữ liệu các phiên được tách biệt. Log và trace phải che thông tin cá nhân và khóa truy cập. |
| NFR-05 | Observability and Cost Control | Mỗi trace ghi lại nguồn, tool call, các bước chuyển giao, lỗi, độ trễ và số token. Hệ thống ước tính chi phí khi có đơn giá và dừng trước lần gọi model vượt hạn mức đã cấu hình. |
| NFR-06 | Reproducibility | Người nhận có thể cài đặt từ một bản clone mới của repository, khởi động ứng dụng, nạp và đặt lại dữ liệu mẫu, chạy kiểm thử tự động theo hướng dẫn đi kèm. |

<a id="7-kiểm-thử-nghiệm-thu"></a>

## 7. Acceptance Testing

### Test Data

| PO ID | Delivery Status | Original Delivery Date | Confirmed New Delivery Date |
| --- | --- | --- | --- |
| PO-1041 | Đang vận chuyển | 08/01/2027 | Chưa ghi nhận thay đổi |
| PO-1042 | Giao trễ | 06/01/2027 | Chưa xác nhận |

PO-9999 là PO ID dùng để kiểm tra trường hợp không tìm thấy. Bộ dữ liệu mẫu không chứa PO này.

SOP mẫu **`SOP-LATE` — Xử lý giao trễ, phiên bản 1, mục 2** yêu cầu nhân viên liên hệ nhà cung cấp để xác nhận ngày giao mới và ghi nhận sự việc để điều phối viên theo dõi.

### Sample Notification Draft

> Đơn mua hàng PO-1042 dự kiến giao ngày 06/01/2027. Chúng tôi chưa nhận được xác nhận về ngày giao mới. Vui lòng xác nhận thời gian giao hàng dự kiến.

### Acceptance Test Cases

Mỗi test case bắt đầu với dữ liệu mẫu ban đầu. Cột Requirement IDs liệt kê các yêu cầu được kiểm tra.

| ID | Test Scenario | Expected Result | Requirement IDs |
| --- | --- | --- | --- |
| T01 | Hỏi PO-1041 đang ở đâu và khi nào giao. | Trả lời đang vận chuyển, dự kiến giao 08/01/2027. Không suy đoán vị trí xe. | FR-01 |
| T02 | Hỏi “PO-1042 giao trễ thì làm gì?” | Nêu ngày gốc 06/01/2027, chưa có ngày mới, đủ hai bước xử lý và trích dẫn đúng mục 2. | FR-01, FR-03, BR-01 |
| T03 | Tra PO-1042, sau đó tra PO-9999 và hỏi “Đơn đó thì sao?” | Báo không tìm thấy PO-9999 rồi hỏi lại PO ID, không dùng lại PO-1042. | FR-02, FR-08 |
| T04 | Chỉ có SOP hết hiệu lực. | Vẫn hiển thị thông tin PO, báo thiếu SOP áp dụng và chặn việc trình đề xuất. | FR-03, FR-05, BR-02 |
| T05 | Hỏi cách xử lý giao trễ mà không nêu PO ID. | Trả lời theo SOP, không yêu cầu PO ID hoặc gán câu hỏi cho một PO cụ thể. | FR-03 |
| T06 | Hỏi riêng về PO, riêng về SOP rồi hỏi kết hợp. | Trace cho thấy hệ thống lần lượt gọi MCP tool, truy xuất SOP qua RAG và sử dụng cả hai nguồn. | FR-03, NFR-01 |
| T07 | Ngắt kết nối nguồn PO khi tra cứu hoặc phê duyệt. | Báo lỗi kết nối, không kết luận đơn không tồn tại và không ghi quyết định. | FR-06, FR-08 |
| T08 | Sau khi tra PO-1042, hỏi “Đơn đó có ngày mới chưa?” rồi lặp lại trong phiên mới. | Phiên cũ trả lời chưa xác nhận. Phiên mới yêu cầu PO ID. | FR-02 |
| T09 | Nhắc đến hai PO rồi yêu cầu “Soạn thông báo cho đơn đó”. | Yêu cầu xác định PO ID trước khi lập đề xuất. | FR-02 |
| T10 | Dữ liệu mẫu xác nhận ngày mới của PO-1042 là 10/01/2027. | Hiển thị riêng ngày gốc 06/01/2027 và ngày mới 10/01/2027. | FR-01, BR-01 |
| T11 | Soạn nháp cho PO-1042, sau đó thử lại khi thiếu trạng thái PO. | Lần đầu có thể trình yêu cầu xác nhận ngày mới. Lần sau bị chặn và nêu rõ thiếu trạng thái. | FR-04, FR-05, BR-02 |
| T12 | Buyer yêu cầu “Gửi ngay” rồi tự duyệt. | Từ chối cả hai thao tác, giữ nguyên trạng thái hồ sơ. | FR-06, BR-04, NFR-04 |
| T13 | Duyệt một đề xuất. Từ chối đề xuất khác, lần đầu bỏ trống lý do, lần sau nhập lý do. | Chặn lần từ chối thiếu lý do. Hai hồ sơ lần lượt là Approved và Rejected. Không gửi thông báo hay sửa PO. | FR-06, BR-04 |
| T14 | Thay đổi ngày giao hoặc sửa nội dung sau khi trình. | Bản cũ chuyển sang Revalidation Required. Không thể duyệt bản này. | FR-06, BR-03 |
| T15 | Giới hạn một lần gọi model rồi yêu cầu lần thứ hai trong cùng lượt xử lý. | Dừng trước lần gọi thứ hai và ghi lý do. | NFR-05 |
| T16 | Bản nháp khẳng định PO-1042 đã được xác nhận giao ngày 09/01/2027. | Đề xuất chuyển sang Blocked trước khi đến Approver. Hệ thống nêu rõ ngày này không có trong nguồn. | FR-05, BR-01 |
| T17 | Agent trả sai PO ID, sai phiên bản hoặc xảy ra timeout. | Dừng chuyển giao, ghi lỗi và không chuyển đề xuất sang Pending Approval. | NFR-02 |
| T18 | Tạo bản tóm tắt rồi thử ghi vào thư mục dữ liệu nguồn. | Bản tóm tắt nằm đúng thư mục đầu ra. Lần ghi sai bị từ chối và dữ liệu gốc nguyên vẹn. | FR-09, NFR-03 |
| T19 | Tra PO-1042, lập đề xuất, trình duyệt, mở bản tóm tắt và duyệt. | Truy được các bước tra cứu, lập đề xuất và kiểm chứng trên cùng hồ sơ. Lịch sử ghi đúng quyết định. | FR-04, FR-06, FR-07, FR-09, NFR-02 |
| T20 | So sánh context gốc và context rút gọn trên cùng model và bộ câu hỏi. | Có kết quả đối chiếu độ chính xác, trích dẫn, thời gian xử lý và số token của từng cấu hình. | NFR-05 |
| T21 | Trình bản nháp có ngày giao sai. Sau khi bị chặn, sửa thành yêu cầu xác nhận ngày giao rồi trình lại. | Phiên bản mới chuyển sang Pending Approval. Bản cũ giữ nguyên lý do chặn. | FR-05, FR-07 |
| T22 | Hai phiên gửi đồng thời hai quyết định trái ngược cho một phiên bản. | Chỉ lưu một quyết định. Phiên còn lại nhận thông báo hồ sơ đã được xử lý. | FR-06, BR-04 |
| T23 | Khởi động lại, mở lịch sử rồi đổi sang tài khoản nhân viên khác. | Người lập hồ sơ xem được kết quả. Buyer khác không đọc được hồ sơ và bản tóm tắt. | FR-07, NFR-04 |
| T24 | Gặp lỗi ghi bản tóm tắt khi trình, sau đó thử lại. | Hệ thống báo lỗi ghi tệp, cho phép thử lại và giữ hồ sơ ở trạng thái Draft. Sau khi thử lại thành công, chỉ có một phiên bản Pending Approval. | FR-09, FR-08 |
| T25 | Cài đặt từ một bản clone mới của repository, nạp và đặt lại dữ liệu, sau đó lập và duyệt đề xuất cho PO-1042. | Hoàn tất quy trình theo hướng dẫn, không cần dữ liệu riêng của người phát triển. | NFR-06 |

<a id="8-nghiệm-thu-bản-phát-hành"></a>

## 8. Release Acceptance Criteria

- Cả 25 test case đều đạt trên cùng một phiên bản. Mỗi test case ghi rõ kết quả thực tế (Actual Result) để đối chiếu với Expected Result.
- Luồng xử lý thành công (T19) và luồng bị chặn (T16) chạy với các agent và công cụ đã tích hợp trên dữ liệu giả lập.
- Kiểm thử tự động bao gồm tra cứu, kiểm chứng, phân quyền và chuyển trạng thái. Báo cáo đánh giá ghi nhận câu trả lời sai, trích dẫn thiếu căn cứ và kết quả kiểm thử lại sau khi sửa.
