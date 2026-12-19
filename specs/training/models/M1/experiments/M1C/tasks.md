# M1 · Nhóm thử nghiệm M1C · Công việc và bằng chứng

[M1 · Tổng quan](../../tasks.md) · [Mục lục training](../../../../README.md) · [Đặc tả](spec.md) · [Kế hoạch](plan.md) · **Công việc**

Đối chiếu [training/002 T001–T002](../../../../002-media-branches/tasks.md). Mã bên dưới chỉ áp dụng cho nhóm M1C.

- [x] T001 [US1] Đối chiếu số clip có hình và số clip đủ đôi với chỉ mục của phiên V1/V2.
- [x] T002 [US1] Đối chiếu mã clip và nhãn của 3.946 hàng validation với M1A trước khi tính AP.
- [ ] T003 [US1] Lưu ca kiểm tra mất mặt, nhiều mặt và dấu logit để nghiệm thu trích xuất.

## US2 · Đối chứng Deepfake cùng kiến trúc · FR-01 / SC-01

- [ ] T004 [US2] Lập danh sách X-C, E-C, R-C theo [ma trận M1](../../../../m1-comparison.md). Xác minh checkpoint, kiến trúc, nguồn đã học, quyền sử dụng và khả năng trùng clip. Ghi N/A cho ô thiếu.
- [ ] T005 [US2] Kiểm hash trước và sau suy luận. Đối chiếu cùng ảnh với A/B và xuất điểm B1/B3 riêng, kể cả clip test tạm B1 khi đến bước đánh giá.
- [ ] T006 [US2] Khóa ngưỡng C và báo chênh lệch A−C, B−C. Kiểm điểm đóng băng chỉ được tính là một kết quả cho mỗi kiến trúc và không ghi đè đầu vào Fusion.

- [ ] T007 [US2] [Chọn M1 cho Fusion](../../../../model-selection.md) · Bàn giao điểm cố định, nguồn và hash trọng số. Kiểm trùng nguồn dữ liệu tiền huấn luyện trước khi dùng cho Fusion mới.

## Căn cứ

`artifacts/vetra-result-1/index.json`, `scores.csv` và `probe/clip.json` trong cùng thư mục.

[Trạng thái và tiêu chí nghiệm thu](spec.md) · [Nhật ký](../../../../../../docs/rut_kinh_nghiem/README.md)
