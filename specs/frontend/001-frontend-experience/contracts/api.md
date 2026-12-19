# Ranh giới tích hợp frontend/001

Đối chiếu [OpenAPI ENG03 v4.4](../../../../contracts/ENG03_OpenAPI_v4.4.json). Bảng ghi đường dẫn tương đối. Mọi dòng dùng quyền dịch vụ, kể cả khi mở trực tiếp URL. Bộ mẫu không gọi dịch vụ.

## user · /api/v1/deepfake

| Thao tác | Trách nhiệm giao diện |
|---|---|
| GET health, GET ready | Phân biệt dịch vụ còn sống và sẵn sàng nhận clip. Không chặn mở cục bộ. |
| POST analyze | multipart media ≤31.457.280 byte và ≤30.000 ms. Giới hạn pixel do server kiểm. Nhận Accepted 202, giữ request_id. |
| GET jobs/{request_id}, DELETE jobs/{request_id} | Đọc Assessment kể cả kết quả một phần. Xác nhận trước khi hủy/xóa. 202 chỉ báo đã tiếp nhận, ẩn dữ liệu ngay, đối chiếu lịch sử sau đó. |
| GET assessments | Page.items, next_cursor. Mở lại bằng request_id, nối session_id nếu có. |
| POST verify/start, GET verify/sessions/{session_id} | Gửi request_id, lấy phiên. Chỉ dựa trên session_id và version khi các trường khác vắng. |
| POST verify/answer | Turn gồm propose, confirm, reject, quick, retract hoặc skip. Sửa đề xuất bằng từ chối rồi đề xuất lại. Sửa dữ kiện đã nhận bằng thu hồi rồi xác nhận lại. |
| POST verify/finalize | Chốt include_explanation và share_codes theo lựa chọn. Nếu lỗi diễn giải, giữ hướng dẫn luật và không tự tiêu thêm lượt. |
| POST feedback | Gửi request_id, revision, target, reason và evidence_id khi phù hợp. Hiện biên nhận sau thành công. |

## /api/v1/admin

| Vai | Thao tác | Điều kiện hiển thị |
|---|---|---|
| editor | POST knowledge/sources, POST knowledge/scan, GET knowledge/scan/{job_id}, POST knowledge/proposals | Hiện quyền, hash, trạng thái quét và trùng. Chặn chuyển duyệt nếu thiếu quyền sử dụng. |
| reviewer | GET knowledge/proposals, POST knowledge/test, POST knowledge/review, POST feedback/review | Đối chiếu ca dương và âm, kiểm phiên bản trước khi duyệt. |
| publisher | GET knowledge/releases, POST knowledge/publish, POST knowledge/revoke, POST knowledge/rollback | Chỉ phát hành bản đã duyệt. Kiểm trạng thái thu hồi cả khi quay lui. |
| operator | POST models/promote, GET monitoring/overview, GET monitoring/traces/{trace_id} | Xác nhận gói đích, hiện as_of và partial. Không ghi thông tin riêng vào trace. |

## Lỗi và gửi lặp

Mọi POST và DELETE gửi Idempotency-Key. Khóa nút khi chờ. Gửi lại cùng ý định và payload dùng lại khóa. Turn và Finalize giữ cả client_event_id và expected_version. Thao tác mới sau sửa dùng mã mới. Khi 409 do phiên cũ, tải lại phiên, giữ nháp trong đúng phiên và yêu cầu xác nhận lại. Không tự ghi đè.

400/422 đưa lỗi về trường liên quan. 401 yêu cầu xác thực lại. 403/404 xóa nội dung đang hiển thị và báo không truy cập được. 429/503 tôn trọng retry_after_s nếu có, không lặp thao tác ghi ngầm. Hiện message_vi an toàn dạng văn bản và trace_id khi cần hỗ trợ.

## Khoảng trống cần giải quyết trước khi bật chức năng tương ứng

- Assessment thiếu URL media, SHA-256, thời lượng và hạn lưu. Xai43 thiếu ảnh. Cần chính sách lưu đã xác nhận trước khi nhận tệp và nguồn có quyền để ghép hoặc phủ ảnh. Cho đọc văn bản khi thiếu.
- Quick cần question_id mà Session chỉ có question. Turn chưa định nghĩa dừng hỏi riêng. Không suy mã từ câu chữ, không đổi skip thành dừng. Cho đóng bảng cục bộ, ghi rõ chưa kết thúc phiên. Chưa có API danh sách đầy đủ các revision, chỉ trình bày bản đã nhận.
- Monitoring chưa trả độ trễ, coverage, cửa sổ đo hoặc thiết bị. Ghi “Chưa có dữ liệu”. Chọn vai thủ công và ca văn bản riêng chỉ ở mô phỏng. Không giả lập quyền thật.
- Mọi bổ sung phải cập nhật hợp đồng và kiểm thử ở mốc sở hữu trước khi bật. Không tạo endpoint tạm trong client.

[Đề xuất mở rộng quyền, media, truy vết và chuyên viên](../../../backend/contracts-v2.md). Chỉ nối sau nghiệm thu backend/004–008.
