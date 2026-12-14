# Backend VetraDeepfake

Hợp đồng mục tiêu gồm 26 thao tác trên 24 đường dẫn. Khi triển khai [bước 005](../specs/005-analysis-api/plan.md), đặt mã dịch vụ và worker ở đây. Tách lớp HTTP, lưu trữ phiên/job và adapter inference để kiểm thử từng phần. Dùng PostgreSQL theo tài liệu 03 cho các cập nhật cần giao dịch.

Thứ tự tích hợp là job phân tích → bằng chứng → xác minh → quản trị tri thức → vận hành. Mỗi thay đổi API cần đối chiếu request, response, mã lỗi, quyền và phiên bản trong [OpenAPI](../contracts/ENG03_OpenAPI_v4.4.json).
