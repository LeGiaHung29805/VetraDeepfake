# Vee · Shadow Mode trên localhost

Ngày 23/12/2026 · Agent 001 · OR-A26 · Risk Policy v1.0 · Mã chạy `a377441`

[Hướng dẫn](../backend/app/vee/README.md#risk-policy-v10-trên-localhost) · [Công thức](../specs/agent/001-agent-orchestration/risk-score.md) · [Đánh giá P95](vee-risk-p95.md)

## Nâng dữ liệu

Chỉ dùng cụm Vetra tại 127.0.0.1 cổng 55439. Trước khi nâng, public của vetra và vetra_test đều ở m15. Đã tạo hai bản pg_dump định dạng custom ngoài Git, kiểm danh mục, đọc lại toàn bộ bằng pg_restore ra thiết bị rỗng và kiểm SHA-256. Chưa thử phục hồi toàn bộ vào một database mới.

Nâng vetra_test trước rồi đến vetra, dùng giao dịch Alembic riêng với search_path public. Cả hai báo m18 (head). Trước khi chạy thử, số hàng và dấu kiểm nội dung của từng bảng trong 73 bảng cũ ngoài alembic_version đều giữ nguyên. Sáu bảng mới gồm bốn bảng KB, vee_explain_attempts và vee_risk_shadow. Đã kiểm trigger hồ sơ còn hiệu lực, khóa ngoại xóa theo phiên và quyền SELECT, INSERT của app. App không được UPDATE, DELETE trực tiếp bảng Shadow.

## Diễn tập trên ứng dụng

Chạy trang mẫu HTTPS trên localhost cổng 8443, bật V2, TEST_R8 và VETRA_VEE_RISK_SHADOW, tắt EXPLAIN giả lập và kho phát hành trong tiến trình mẫu. Chế độ phân tích fixture. Không thay mặc định của ứng dụng. Đăng ký tài khoản mẫu riêng, chọn và gửi hai MP4 trong trình duyệt qua POST analyze, xác nhận HTTP 202, đợi worker và chốt qua giao diện. Dùng current_report với phiên chủ hồ sơ để đối chiếu từng bước. Điểm không nằm trong phản hồi Vee cho người dùng.

### 01 · Chia sẻ màn hình

Mở phiên trong lúc P1 còn chờ. Sau khi hoàn tất, P1 minh họa là 79%. Chủ đề người dùng chọn chỉ mở Q15. Khi xác nhận có yêu cầu chia sẻ màn hình, R08 chọn VERIFY. Nền 35 cộng 10 cho thao tác thiết bị và tiến độ tương ứng.

| Phiên | Thay đổi | Luật | Thẻ | Điểm | Số bản ghi tích lũy |
|---|---|---|---|---:|---:|
| v0 | Chưa trả lời Q15 | R13 | — | N/A | 1 |
| v1 | Q15 có | R08 | K35 | 45–55 | 2 |
| v2 | Mở Q11 | R08 | K35 | 45–55 | 2 |
| v3 | Chưa bắt đầu | R08 | K35 | 45 | 3 |
| v4 | Đang chuẩn bị | R08 | K35 | 48 | 4 |
| v5 | Đã chia sẻ | R08 | K39 | 55 | 5 |
| v6 | Rút Q11, giữ Q15 | R08 | K35 | 45–55 | 6 |
| v7 | Chốt và đọc lại | R08 | K35 | 45–55 | 6 |

### 03 · Yêu cầu đọc mã xác thực

P1 minh họa là 8%. Căn cứ mẫu OTP khiến R01 chọn PAUSE ngay, không hỏi chủ động. Người dùng tự mở Q11. Nền 70 cộng 20 cho mã bảo mật và điểm tiến độ.

| Phiên | Thay đổi | Thẻ | Điểm | Số bản ghi tích lũy |
|---|---|---|---:|---:|
| v0 | Vee nhận yêu cầu đọc mã | K06 | 90–100 | 1 |
| v1 | Mở Q11 | K06 | 90–100 | 1 |
| v2 | Chưa bắt đầu | K06 | 90 | 2 |
| v3 | Đang chuẩn bị | K06 | 93 | 3 |
| v4 | Báo đã cung cấp mã | K15 | 100 | 4 |
| v5 | Chốt và đọc lại | K15 | 100 | 4 |

Cả hai hồ sơ COMPLETED và phiên FINALIZED. 14 trạng thái quan sát, 10 hàng Shadow gồm một hàng N/A. Mở Q11, chốt và tải lại không tạo hàng trùng. P1 đã gắn không đổi. Không có lượt EXPLAIN. Không dùng mã OTP thật, không chạy mô hình thật hay đánh giá độc lập. Hai ca này minh họa hành vi, không ước lượng chất lượng ngoài mẫu.

Bản xem nội bộ trên máy ghép từng bước với ảnh vùng hướng dẫn đã chụp, kiểm ở độ rộng 390 và 1.440 px. Không đưa tài khoản, mã hồ sơ, ảnh hoặc bản sao dữ liệu vào Git.
