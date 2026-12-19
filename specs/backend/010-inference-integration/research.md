# Quyết định thiết kế 010

| Quyết định | Căn cứ và phương án đã cân nhắc |
|---|---|
| Dùng gói cuối được training bàn giao | [Training/004](../../training/004-fusion-evaluation/plan.md) chỉ dùng điểm ngoài fold để học Fusion. V1/V2 và lệnh phân tích cũ là đối chứng, chưa chứng minh tương thích với cặp mới. |
| Dùng worker riêng trong cùng dự án | Tái dùng [lease](../../../backend/app/jobs/leases.py) và giao dịch 009. Một tiến trình ban đầu đủ để đối chiếu. Chỉ tăng sau đo tài nguyên. Chưa cần dịch vụ mô hình riêng. |
| Tách hàng việc bằng điều kiện chính xác | Cờ `synthetic_only=False` hiện bỏ bộ lọc. Chỉ đổi giá trị cờ có thể lấy nhầm job mẫu. Kiểm đồng thời môi trường, nguồn và gói ở ba thời điểm nhận, nhận việc của worker và hoàn tất. |
| Không trả số từ kênh đơn trong bản đầu | Nền m06 và đường hoàn tất mới đối chiếu một phiên bản hiệu chuẩn của gói. Cần mở rộng ánh xạ theo đích trước khi cung cấp điểm M1 hoặc M2. |
| Giữ giao diện phân tích hiện có | [Technical](../../../contracts/ENG03_OpenAPI_v4.4.json) đủ cho điểm và trạng thái. Tệp dẫn xuất và quyền đọc do 005 quản lý. Không thêm dịch vụ lấy điểm trực tiếp từ trình duyệt. |
