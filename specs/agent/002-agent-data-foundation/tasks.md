# 002 · Công việc sau khi duyệt thiết kế

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

## Công việc nền

[Biên bản ngày 24/12](../../../reports/vee-ml0-dev.md) · [Số đếm theo nguồn](../../../reports/vee-ml0-dev.json) · [Kiểm thử](../../../backend/tests/test_vee_ml0.py). Dấu hoàn thành chỉ áp dụng cho triển khai và kiểm tra trên mẫu cục bộ.

- [X] N1 · Kiểm nguồn, mốc rỗng, bằng chứng trùng, xung đột và dữ kiện chờ xác nhận.
- [X] N2 · Chạy cặp yêu cầu trực tiếp với phủ định, trích dẫn và khác người nhận. Kiểm APP, MISMATCH theo 003.
- [X] N3 · Đối chiếu hành động sau xác nhận và rút. Không gọi LLM tại 002, không đổi P1. Báo lỗi theo nguồn với 007.

## Kế hoạch mở rộng lưu để duyệt

[Tổng quan](spec.md) · [Danh mục dễ đọc](catalog.md) · [Năm kho](data-model.md) · [Nguồn](research.md) · [Tình huống](quickstart.md) · [Đánh giá](evaluation.md)

Giữ T002-1 đến T002-4 của bản cũ. Các mục dưới đây chưa hoàn thành bằng việc có dữ liệu mẫu.

- [ ] T002-1 · Gắn nhãn độc lập vai, cực tính, nguồn, bằng chứng và phạm vi. Đo nhất trí và phân xử.
- [ ] T002-2 · Kiểm SET, REPLACE, RETRACT và xóa dẫn xuất. Không đổi bằng chứng độc lập hoặc P1.
- [ ] T002-3 · Đo kết quả trích thực với nhãn chuẩn, báo độ phủ từng kênh.
- [ ] T002-4 · Chạy đối chứng đã ghim, lưu số quan sát và nguyên nhân sai theo M002-01 đến M002-20.
- [ ] T002-5 · Duyệt 12 định nghĩa và kiểm chuyển FIRST, AUTH, PAY, DUBBED cùng ba mã SELF_ONLY từ bộ mẫu cũ.
- [ ] T002-6 · Kiểm quyền, danh sách người nói, dữ liệu gần trùng, nhóm nguồn và ranh giới các tập. Đóng băng tập kiểm trước khi chỉnh ngưỡng.
- [ ] T002-7 · Chọn ASR và OCR tiếng Việt. Đo lỗi mất phủ định, số tiền, chữ chạy, dấu và phụ đề. Kiểm thông báo thiếu kênh.
- [ ] T002-8 · Kiểm E1 với từ điển, mẫu, tách mệnh đề, vai, lời trích, phủ định và nhiều hành động.
- [ ] T002-9 · So E2 với E1 trên cùng cấu hình. Duyệt hay loại bộ mã hóa theo độ phủ, lỗi quan trọng và tài nguyên.
- [ ] T002-10 · Hiệu chỉnh hoặc vô hiệu nhánh chưa đủ dữ liệu. Tách đánh giá SYNC khỏi quyết định 003.
- [ ] T002-11 · Kiểm luồng video → 002 → 003 → 004 → 006, lỗi mạng, quyền và giới hạn lượt. Kiểm số lần sinh văn bản tại 002 bằng 0.
- [ ] T002-12 · Duyệt vận hành, kiểm quay lui, khóa phiên bản và công bố cả nhóm thất bại. Không tự duyệt bằng các ca đã công khai.

### Công việc quản trị KLTN

- [ ] T002-13 · Duyệt [mục tiêu và người chịu trách nhiệm](governance/DATASET_CARD.md). Chốt biểu mẫu, ngày lưu, người nhận yêu cầu rút và phạm vi cấp quyền.
- [ ] T002-14 · Lập [sổ nguồn và lịch tuyển](governance/DATA_COLLECTION_PROTOCOL.md). Dành người, họ kịch bản và nguồn riêng cho từng vùng trước khi thu. Lưu số đủ quyền, bị loại và thiếu.
- [ ] T002-15 · Chạy pilot 55 ô với [hướng dẫn nhãn](governance/ANNOTATION_GUIDELINES.md), bổ sung ca SYNC, khóa phiên bản và hoàn thành gắn đôi, phân xử.
- [ ] T002-16 · Lập [manifest và tách theo nhóm](governance/DATA_SPLIT_PROTOCOL.md). Bàn giao đầu vào riêng, khóa đáp án và ghi lịch sử truy cập.
- [ ] T002-17 · Ký [biên bản L01–L08 và kiểm theo nhóm](governance/BIAS_LEAKAGE_AUDIT.md). Kiểm cả M1/M2, dữ liệu tham khảo cũ và các bản dẫn xuất.
- [ ] T002-18 · Chốt G0–G4, [bốn bộ kiểm độc lập](governance/EVALUATION_PROTOCOL.md) và báo cáo từng M002 theo phiên bản. Ghi BLOCKED nếu chưa đủ cơ sở.

T002-13 đến T002-18 là các sản phẩm quản trị đi kèm T002-1 đến T002-12. Thứ tự thực hiện theo G0–G4, không theo số thứ tự công việc.
