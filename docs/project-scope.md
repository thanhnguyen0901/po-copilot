# PO Copilot — Project Scope

PO Copilot là trợ lý AI theo **Topic 14 (Demand-Supply Planning & Disruption Response)** giúp nhân viên mua hàng (`Buyer`) tra cứu đơn mua hàng (Purchase Order, PO), dự báo thiếu vật tư, so sánh kịch bản lịch giao thay thế (what-if) và trình phương án ứng phó cho điều phối viên kế hoạch (`Planner`) phê duyệt.

## 1. Functional Scope

| Feature | Capability |
| --- | --- |
| Federated Lookup (ERP / MES / TMS / SOP) | Tra cứu PO và tồn kho (ERP), tiêu thụ và công suất đóng gói (MES), lịch giao hàng (TMS) cùng quy trình xử lý giao trễ có trích dẫn (`SOP-LATE`). |
| Forecast & What-If Simulation | Chạy công cụ dự báo xác định (deterministic) để biết ngày cạn tồn kho và so sánh các kịch bản giao hàng thay thế trong phiên mà không làm thay đổi dữ liệu nguồn. |
| Multi-Agent Disruption Planning | Phối hợp 6 agent qua A2A để phân tích cung–cầu–sản xuất–vận chuyển, giải quyết xung đột phương án, kiểm chứng độc lập với nguồn gốc và xuất tệp kế hoạch Markdown. |
| Planner Approval (HITL) | `Planner` xem tệp kế hoạch, bản nháp thông báo và căn cứ của cùng phiên bản, sau đó duyệt hoặc từ chối có lý do và tra lại lịch sử quyết định. |

## 2. Pre-Approval Verification

Trước khi chuyển hồ sơ cho `Planner`, hệ thống thực hiện kiểm chứng độc lập trên dữ liệu nguồn ERP, MES, TMS, SOP và tính lại kết quả dự báo.

- Nếu dữ liệu nguồn thiếu hoặc SOP hết hiệu lực, hệ thống nêu rõ phần thiếu và chặn việc trình đề xuất.
- Nếu đề xuất mâu thuẫn với dữ liệu nguồn hoặc sai kết quả tính (ví dụ khẳng định nhà cung cấp đã xác nhận ngày giao mới 09/01/2027 khi TMS còn trống), hệ thống chuyển đề xuất sang `Blocked` và ghi rõ lý do cần sửa.

## 3. Out of Scope & Constraints

Phạm vi dữ liệu giữ ở mức tối giản cho kịch bản giao trễ `PO-1042` (hộp carton) và `PO-1041` (tem nhãn) trên các hệ thống ERP, MES, TMS và SOP giả lập.

Ứng dụng không kết nối hệ thống doanh nghiệp thật, không sửa PO thật, không thay đổi lịch sản xuất thật và không gửi thông báo cho nhà cung cấp. Quy trình kết thúc khi lưu quyết định mô phỏng của `Planner` và tệp kế hoạch Markdown.
