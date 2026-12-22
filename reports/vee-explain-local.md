# EXPLAIN local · Bằng chứng chạy thử

Preview [localhost:8446](https://localhost:8446/#mau) chạy trên schema thử m17 của `vetra_test`. Fixture EXPLAIN_PAY_V1 dùng video mẫu Nhờ chuyển tiền, chủ đề Thanh toán hoặc chuyển tiền và câu trả lời Q10 xác nhận đã liên hệ qua kênh quen thuộc. Điểm P1 gắn sẵn với clip này là 79%.

| Ca | Trạng thái quan sát | Hành động và P1 |
|---|---|---|
| Thành công | READY. Hai câu đúng căn cứ. Tải lại vẫn xem được. | R06 VERIFY, 79%. |
| Sai căn cứ | FALLBACK · INVALID_GROUNDING. Mã câu quan sát gắn nhầm bí danh câu trả lời. Giữ V2. | R06 VERIFY, 79%. |
| Timeout | FALLBACK · TIMEOUT. Trả về V2, không phát lại. | R06 VERIFY, 79%. |
| Thu hồi | FALLBACK · SOURCE_REVOKED trên chính phiên đã chốt. Câu bổ sung biến mất sau thao tác và khi tải lại. | R06 VERIFY, 79%. |

API tạo ngân sách theo request gốc. Bộ hồi quy mới kiểm hai tab chốt, phát lại POST, khác chủ, KB MATCH, thiếu căn cứ/opt-in, trường JSON dư, ref không hợp lệ, lỗi sai ngữ nghĩa và thu hồi nguồn sau chốt. Đo logic giả lập thực hiện bằng DB thử, 0 lần ra mạng. Bộ kiểm không mở nhà cung cấp.

Chromium có ba phép đo quan sát từ lúc bấm nút đến khi giao diện hiển thị kết quả. Thành công 1.090 ms, sai căn cứ 1.074 ms, timeout 3.243 ms. Các thời gian này gồm thao tác HTTP và chu kỳ đọc lại của UI. Ngưỡng xử lý backend được kiểm riêng từ thời điểm đặt chỗ đến kết thúc từng ca trong bộ API. Chưa có mẫu đủ để công bố P95 hoặc so độ trễ toàn tuyến với V2. M006-03 và đánh giá độc lập ghi NOT_RUN.

Ảnh trong `artifacts/vee-explain/` theo thứ tự 01 đến 04. File `ket-qua.json` ghi các trạng thái và số đo Chromium.

12 ca API và hợp đồng của lượt triển khai đạt. 35 ca hồi quy phiên Vee, KB và hợp đồng đạt. Kiểm tĩnh Agent và build frontend đạt.
