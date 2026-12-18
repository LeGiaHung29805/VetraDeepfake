# Kế hoạch · Tài khoản và quyền theo mục đích

## Summary

Người dùng đăng ký, đăng nhập, xem quyền đang cấp và rút quyền riêng từng hồ sơ.

## Technical Context

[Hợp đồng dịch vụ](../contracts-v2.md) · Điểm triển khai dự kiến tại backend/app/access/consent.py. Dịch vụ Python, PostgreSQL, kiểm quyền ở từng tài nguyên và kiểm thử hợp đồng độc lập với worker ML.

## Constitution Check

Giữ quyền nguồn, tách điểm kỹ thuật khỏi hướng dẫn, gắn phiên bản. Không ghi tệp hay transcript vào nhật ký. Mẫu không được dùng để báo cáo chất lượng mô hình.

## Project Structure

1. Bắt đầu xác thực với 009 trước 001. Nối quyền vào R sau khi có đường nhận hồ sơ của 001. Đối chiếu frontend/005.
2. Tách phiên người dùng và nhân viên. Đăng ký chỉ cấp vai trò user. Chính chủ cấp hoặc rút media, chat, training bằng phiên bản kỳ vọng. Mặc định từ chối và lưu biên nhận. Không cấp quyền đọc từ training.
3. Kiểm tại backend/tests/test_identity_consent.py. A chỉ cấp media, chuyên viên được giao chỉ lấy được tham chiếu media. B không thể cấp thay. Rút quyền rồi thử xin lại tham chiếu tài sản phải bị chặn. Truyền byte do 005 kiểm riêng ở EV02. Đăng xuất vô hiệu phiên cũ.
4. Thử thêm đổi chủ và thu hồi giữa hai yêu cầu. Ghi kết quả thật riêng với dữ liệu mẫu.

[Đặc tả](spec.md) · [Công việc](tasks.md)

## Tích hợp US2 với nền lưu trữ

- Tách principal, vai trò và auth_session khỏi verification_session. Chuẩn hóa handle theo cùng thuật toán lúc đăng ký và đăng nhập. Từ chối role trong body, không tạo staff qua đăng ký. Phân biệt danh tính thực và alias dùng tra cứu.
- Tách cookie đăng nhập hai miền, kiểm CSRF và hiệu lực máy chủ theo [đề xuất HTTP](../009-backend-foundation/contracts/http.md). Giới hạn thử sai, không tiết lộ tài khoản có tồn tại khi đăng nhập thất bại.
- Đọc và cập nhật quyền bằng version chung consent_heads. Chạy kiểm ngay trong giao dịch trước claim, resolve và đọc từng tài sản. Sau thu hồi hủy quyền đọc cả trên đường trả kết quả đã lưu đệm.

Áp dụng [mô hình chung](../009-backend-foundation/data-model.md), [giới hạn quyền](../009-backend-foundation/lifecycle.md) và [hợp đồng HTTP](../009-backend-foundation/contracts/http.md). Nghiệm thu độc lập tại `backend/tests/test_consent_races.py` với ID01–05, DB07, CT01, CT06–07. Ghi riêng phần chưa thể chạy.
