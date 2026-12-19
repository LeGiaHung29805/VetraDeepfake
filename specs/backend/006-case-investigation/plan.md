# Kế hoạch · Danh sách người dùng và điều tra ca

## Summary

Người vận hành tìm đúng hồ sơ, theo dõi các lần chốt và xuất tóm tắt không có dữ liệu riêng.

## Technical Context

[Hợp đồng dịch vụ](../contracts-v2.md) · Điểm triển khai dự kiến tại backend/app/monitoring/cases.py. Dịch vụ Python, PostgreSQL, kiểm quyền ở từng tài nguyên và kiểm thử hợp đồng độc lập với worker ML.

## Constitution Check

Giữ quyền nguồn, tách điểm kỹ thuật khỏi hướng dẫn, gắn phiên bản. Không ghi tệp hay transcript vào nhật ký. Mẫu không được dùng để báo cáo chất lượng mô hình.

## Project Structure

1. Cần 001, 004 và bản chiếu chốt của 002 để có đầy đủ lịch sử. Có thể thử danh sách trước bằng hồ sơ dựng theo frontend/004.
2. Lọc theo thời điểm mở, mã giả danh, mã tình huống, rủi ro và lỗi. Chi tiết gắn trace, gói và bản phát hành. Không trả raw transcript, đường dẫn kho, nhận diện, thông tin đăng nhập hoặc câu trả lời.
3. Kiểm tại backend/tests/test_case_investigation.py. Hai ca cùng clip có hai mã độc lập. Danh sách chỉ trả ca còn quyền theo bộ lọc. Kiểm phân trang ở SC-03. Xuất trước và sau thu hồi đều không có URL media. Ca đã xóa không còn trong chỉ mục.
4. Thử thêm đổi chủ và thu hồi giữa hai yêu cầu. Ghi kết quả thật riêng với dữ liệu mẫu.

[Đặc tả](spec.md) · [Công việc](tasks.md)

## Tích hợp US2 với nền lưu trữ

- Dùng subject_ref và case_ref do máy chủ cấp. Không tìm trên lời nhập, email hoặc tên tệp. action_risk chỉ là nhóm hướng dẫn có phiên bản, không suy từ P1. Không có quyết định thì để trống.
- Phân trang keyset giảm dần theo opened_at và ID. Cursor có chữ ký, mốc as_of, ranh giới tiếp nhận, bộ lọc, tổ chức, vai trò và hạn. Cố định tập ID tại lần đọc đầu bằng snapshot ngắn hạn nếu có thể chèn ca cùng mốc. Lần đọc sau vẫn kiểm quyền và trạng thái xóa.
- Tách bộ dựng danh sách, chi tiết và JSON tải xuống. Chỉ chọn trường cho phép tại truy vấn. Tránh phép nối nhiều lượt làm nhân số chốt hoặc ca lỗi. Mã người dùng dùng cho điều tra không xuất ra bản tóm tắt.

Áp dụng [mô hình chung](../009-backend-foundation/data-model.md), [giới hạn quyền](../009-backend-foundation/lifecycle.md) và [hợp đồng HTTP](../009-backend-foundation/contracts/http.md). Nghiệm thu độc lập tại `backend/tests/test_case_pagination.py` với OP01–02, A21, CT05, CT09. Ghi riêng phần chưa thể chạy.

## Phạm vi P2

T001–T003 phục vụ một tổ chức, danh sách giới hạn, chi tiết theo mã và tóm tắt theo danh sách trường cho phép. Dùng tổ chức thứ hai trong test để chứng minh cách ly. Không hiển thị kết quả bị cắt như danh sách đầy đủ. Chỉ công bố cursor khi T004–T006 chứng minh snapshot ổn định. Tóm tắt cho chủ ở 009 và bản xuất operator dùng chung bộ chọn trường, kiểm quyền riêng ở từng đường đọc.

## Triển khai US2

[Hợp đồng và giới hạn hiện hành](integration.md): migration m12 lưu tập thành viên có hạn, keyset theo mốc mở/ID, giới hạn 10.000 ca/tập, 32 tập còn hạn và tổng 120.000 thành viên snapshot mỗi operator. Dọn bằng sweep và FK cascade. Phản hồi có cursor đọc lại trang để focus/kiểm quyền không tạo snapshot mới. Quá giới hạn yêu cầu thu hẹp lọc, không cắt tập rồi báo đủ. Danh sách người dùng vẫn giới hạn và báo truncated. Bộ chọn tóm tắt dùng chung ở history/summary.py; mốc này không tạo thêm endpoint chủ. Frontend nối Operator/operatorApi, giữ bộ lọc/trang và xóa chi tiết cũ khi quyền/chủ thay đổi.
