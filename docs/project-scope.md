# PO Copilot — Project Scope

PO Copilot là trợ lý AI giúp nhân viên mua hàng kiểm tra tình trạng đơn mua hàng (Purchase Order, PO), tra cứu quy trình xử lý giao trễ và chuẩn bị đề xuất để người có thẩm quyền phê duyệt.

## 1. Functional Scope

| Feature | Capability |
| --- | --- |
| PO Lookup | Hỏi về một đơn hàng bằng mã PO, xem trạng thái, ngày giao dự kiến ban đầu và ngày giao mới nếu đã được xác nhận. |
| SOP Lookup | Xem các bước cần thực hiện khi đơn hàng giao trễ, kèm trích dẫn từ quy trình áp dụng. |
| Proposal Drafting | Yêu cầu trợ lý tổng hợp thông tin đơn hàng, đề xuất cách xử lý và soạn nháp thông báo giao trễ. |
| Approval | Người duyệt xem bản tóm tắt, đối chiếu đề xuất với dữ liệu PO và quy trình, sau đó duyệt hoặc từ chối. |

## 2. Pre-Approval Verification

Các AI agent phối hợp tra cứu, lập đề xuất và kiểm chứng nội dung. Chỉ đề xuất có đủ căn cứ mới được chuyển cho người duyệt.

- Nếu PO thiếu thông tin cần thiết, trợ lý nêu rõ dữ liệu còn thiếu để nhân viên mua hàng kiểm tra.
- Nếu đề xuất mâu thuẫn với dữ liệu nguồn, hệ thống chặn đề xuất và ghi lại lý do. Ví dụ, khi nhà cung cấp chưa xác nhận ngày giao mới, bản nháp có thể yêu cầu xác nhận nhưng không được khẳng định đã có lịch mới.

## 3. Out of Scope & Constraints

Ứng dụng sử dụng dữ liệu PO và quy trình giả lập. Quy trình kết thúc khi hệ thống lưu quyết định duyệt hoặc từ chối. Việc phê duyệt chỉ cập nhật trạng thái đề xuất trong ứng dụng.

Dự án không bao gồm tạo hoặc sửa PO, gửi thông báo cho nhà cung cấp hay kết nối với hệ thống doanh nghiệp thật.
