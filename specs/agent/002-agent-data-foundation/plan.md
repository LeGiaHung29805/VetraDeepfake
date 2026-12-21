# 002 · Kế hoạch thực hiện sau duyệt

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

## Thứ tự triển khai nền

1. Chốt nguồn MANUAL và SELF_REPORT, dữ kiện có thể rút, quy tắc thiếu kênh và P1 bất biến.
2. Dò cục bộ bằng từ điển nhỏ, kiểm vai, phủ định, trích dẫn và phạm vi. Ưu tiên lựa chọn có cấu trúc khi mơ hồ.
3. Nối 003–006, kiểm các luồng ở 007. Sau khi nền đạt nghiệm thu, mới xin duyệt kế hoạch bên dưới.

## Kế hoạch mở rộng lưu để duyệt

[Tổng quan](spec.md) · [Danh mục dễ đọc](catalog.md) · [Năm kho](data-model.md) · [Nguồn](research.md) · [Tình huống](quickstart.md) · [Đánh giá](evaluation.md)

| Mốc | Công việc | Bằng chứng hoàn thành |
|---|---|---|
| 1. Duyệt dữ liệu | Duyệt EE1, nguồn, quyền, 12 mã, năm kho và giới hạn ngôn ngữ | Biên bản duyệt, bản khóa, bộ kiểm qua, danh sách câu cần sửa |
| 2. Chuẩn bị tập độc lập | Chốt quyền, đơn vị nhãn, vai, nhóm trùng, phân xử và cách tính | Manifest theo nhóm, kiểm rò rỉ, phiếu đồng thuận hai người gán nhãn |
| 3. Đường cơ sở | Đóng băng E0. Đo ASR, OCR và xác nhận từ người xem trên bản chuẩn và video thật. Tách SYNC | Báo cáo theo kênh, sai lệch do nhận dạng và những nhánh còn thiếu |
| 4. So E1 và E2 | Thử từ điển, mẫu và bộ mã hóa cục bộ. Không đưa dữ liệu kiểm vào chỉ mục | Cấu hình, phiên bản, lỗi mới và lỗi đã sửa, chi phí trên cùng thiết bị |
| 5. Hiệu chỉnh | Chọn ngưỡng theo mã và kênh trên dữ liệu riêng, quyết định dùng hay tắt nhánh | Đường precision–recall, độ phủ, kiểm tra sai nguồn và bất đồng |
| 6. Tích hợp | Phát lại 003, 004 và hướng dẫn theo cùng hồ sơ, sửa và rút ngữ cảnh qua 001 | P1 bất biến, không ghi chéo giao dịch, không phát sinh gọi LLM từ 002 |
| 7. Duyệt phát hành | Chạy tập kiểm đã khóa theo [giao thức đo](evaluation.md) | Phiếu đo 007 và biên bản độc lập. Thiếu quyền hay thất bại ca bắt buộc thì dừng |

### Quyết định về nhánh ngữ nghĩa

Chọn bộ mã hóa hỗ trợ tiếng Việt có giấy phép và giới hạn lưu trữ phù hợp. Không dùng một ngưỡng cosine cho mọi mã. Lập chỉ mục chỉ từ mẫu đã duyệt cho phát triển hoặc dữ liệu TRAIN có quyền. So ví dụ dương với phủ định, trích dẫn và âm tính khó. Nếu chỉ có tương đồng cao nhưng thiếu động từ, đối tượng hoặc vai cần thiết, giữ chưa rõ. Cấu hình phải ghi top-k, mô hình, bộ tách từ, phiên bản chỉ mục, hàm tính điểm, ngưỡng từng mã, kênh và phương án dự phòng.

Khi một nhánh không khả dụng, giữ nguyên bằng chứng độc lập. Không sử dụng lại ngưỡng đã hiệu chỉnh cho cấu hình khác. Quay lại phiên bản tương thích gần nhất có quyền, nếu chưa có thì chỉ chạy ngoại tuyến. Khi thay đổi hợp đồng bên ngoài, cập nhật schema, kiểm thử tích hợp, tài liệu giao diện và quy tắc tương thích trong cùng thay đổi.

[Danh sách công việc](tasks.md) · [Điều kiện duyệt](checklists/requirements.md)

### Lộ trình KLTN sau duyệt

| Vòng | Biến thể | Cấu trúc | Câu phát triển | Video kiểm đã dành riêng, chưa mở đáp án |
|---|---:|---:|---:|---:|
| 1 · Kiểm khả thi | 500 | 60 | 2.200 | 100 |
| 2 · Tăng độ phủ | 800 | 100 | 3.300 | 200 |
| 3 · Mục tiêu chính | 1.200 | 170 | 5.500 | 500 |

Đây là mốc lũy kế. Thử trên DEV sau mỗi vòng, báo độ phủ và đường học. Giữ DEV cố định khi so kích thước TRAIN hoặc dùng từng bản DEV có mã riêng và không so điểm trực tiếp qua bản khác. Không dùng video kiểm trong bất kỳ lần chọn cấu hình nào. Thu riêng dữ liệu phát triển nghe nhìn có quyền. CALIBRATION chỉ dùng sau khi chốt cấu hình. Mở rộng tới 11.000 câu nếu kết quả DEV cho thấy còn lợi ích và có kế hoạch dữ liệu mới được duyệt.

Chỉ bắt đầu thu sau G0 của [quy trình nghiệm thu](governance/EVALUATION_PROTOCOL.md). [Chia tập](governance/DATA_SPLIT_PROTOCOL.md) quy định phần nào phải khóa trước tinh chỉnh. Ghi ngày cắt nguồn của bộ ngoài trước khi tiếp nhận. Trường hợp chưa thu đủ, dừng ở báo cáo tính khả thi và ghi giới hạn.
