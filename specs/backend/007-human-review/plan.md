# Kế hoạch · Tiếp nhận và phản hồi chuyên viên

## Summary

Chủ hồ sơ xin đánh giá độc lập sau khi chốt và xem ý kiến theo đúng revision.

## Technical Context

[Hợp đồng dịch vụ](../contracts-v2.md) · Điểm triển khai dự kiến tại backend/app/feedback_review/cases.py. Dịch vụ Python, PostgreSQL, kiểm quyền ở từng tài nguyên và kiểm thử hợp đồng độc lập với worker ML.

## Constitution Check

Giữ quyền nguồn, tách điểm kỹ thuật khỏi hướng dẫn, gắn phiên bản. Không ghi tệp hay transcript vào nhật ký. Mẫu không được dùng để báo cáo chất lượng mô hình.

## Project Structure

1. Dùng quyền 004, tài sản 005, chốt 002 và danh sách 006. Kiểm chung với frontend/006.
2. Tối đa một yêu cầu hoạt động cho mỗi lần chốt. Tiếp nhận nguyên tử. Chỉ chuyên viên được giao có quyền đọc theo từng phạm vi. Hoàn tất, hủy, mở lại hoặc rút hết quyền làm đóng truy cập.
3. Kiểm tại backend/tests/test_human_review.py. Hai người nhận cùng lúc chỉ một người thắng. Gửi lại cùng khóa không sinh phản hồi thứ hai. Rút video vẫn cho đọc chat nếu còn quyền. Chốt lại không nhận nhầm ý kiến cũ. P1 không đổi.
4. Thử thêm đổi chủ và thu hồi giữa hai yêu cầu. Ghi kết quả thật riêng với dữ liệu mẫu.

[Đặc tả](spec.md) · [Công việc](tasks.md)

## Tích hợp US2 với nền lưu trữ

- POST tạo yêu cầu so expected_version với session.version của phiên đã chốt. Claim và resolve so với review.version. DELETE dùng If-Match theo review.version. Kiểm lại R, S, quyền và review theo thứ tự chung của 009.
- Tạo, nhận, hủy, đóng đều ghi sự kiện. Hàng chờ PENDING chỉ lộ mã tối thiểu. ASSIGNED mới kiểm quyền mở từng phần. Khi viewer mất vai trò, thu hồi phân công và hủy ca đang giao, chủ được gửi lại nếu đủ điều kiện.
- Kết quả chỉ có outcome và reason theo hợp đồng. Ghi review_outcomes, CLOSED và outbox trong một giao dịch. Thông báo không có lời thoại. Khóa trùng theo review_id và version. Không sửa hướng dẫn tự động, điểm hoặc KB.

Áp dụng [mô hình chung](../009-backend-foundation/data-model.md), [giới hạn quyền](../009-backend-foundation/lifecycle.md) và [hợp đồng HTTP](../009-backend-foundation/contracts/http.md). Nghiệm thu độc lập tại `backend/tests/test_review_races.py` với RV01–05, DB07, CT04. Ghi riêng phần chưa thể chạy.

## Điều kiện mở P3

Cần người nhận ca, quy trình đánh giá và kiểm quyền theo từng bản chốt. Khi chỉ còn chat đã xác nhận, cho xem đúng phần đó. Cờ đồng ý mà thiếu dữ liệu còn hạn không được tính là nguồn xem. Chỉ mở media khi EV01–04 đạt. Không tự kéo dài lưu video. Hủy khi mất nguồn cuối, thu hồi vai trò hoặc hết hạn phiên. Có thể kiểm bằng phân công dựng 009 trước khi có giao diện quản trị.

## Bản triển khai 19/12/2026

[Thiết kế tích hợp](integration.md) mô tả các DTO HumanReview riêng với schema Review ENG03, bảy thao tác, nguồn chat theo bản ghim, cùng state machine và chỉ mục m07. [Bằng chứng](../../../reports/backend-007.md) tách kiểm nguồn media dựng khỏi các API byte 005 chưa mở.
