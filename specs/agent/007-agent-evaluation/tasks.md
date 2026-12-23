# 007 · Công việc sau duyệt

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M007](../metrics.md#m007) · [60 ca](../examples.md)

- [ ] T007-1 · Khóa kịch bản, nhãn độc lập, phiên bản và tiêu chí chặn.
- [ ] T007-2 · Chạy đối chứng ghép cặp, phân nhóm và chấm mù.
- [ ] T007-3 · Xuất báo cáo lỗi, chi phí, CI và quyết định tiếp tục hoặc quay về cục bộ.
- [x] T007-4 · Chạy ca đối chứng trên phiên bản đã ghim, lưu số quan sát, sai lệch và kết luận cho [M007](../metrics.md#m007).

**Thử lỗi** · Cặp khác quyền, ca không có mẫu số, trùng nhóm và chênh lệch kết quả giữa hai người chấm.
Kiểm mẫu tài liệu không đóng các task triển khai.

- [ ] ENG03 v4.4 · So V0–V3 theo tài liệu 10. Chạy kb_replay và đo trên cùng nhóm, công bố số hồ sơ 0 lượt, 1 lượt và số vi phạm. Tách các phép thử EE1 sau phần nền.

[Nghiệm thu cục bộ T007-4](local-regression.md) ghi số quan sát, sai khác và mã cấu hình. Các mục chấm mù thật, tổng hợp và đánh giá nhóm độc lập vẫn mở.

[Lượt phát lại ngữ cảnh T007-4](../../../reports/vee-007-labeled-context.md) chạy 33 ca qua phiên Vee, ghi từng câu hỏi, thẻ chính, quyết định và kết quả trước/sau trả lời. Đối chiếu thêm 20 cặp R7/R8 và 100 ca mức cảnh báo. Chỉ số chấm với người xem và trên tập kín còn mở.

## R8 · Sau khi duyệt thiết kế

- [ ] T007-R8-1 · Rà 20 họ với QA và người dùng tiếng Việt, tách lỗi nhận dạng khỏi lỗi hành động.
- [ ] T007-R8-2 · Khóa kế hoạch đo, lấy quyền, chia tập theo cụm, chấm hai vòng độc lập và phân xử trước khi chạy.
- [ ] T007-R8-3 · Đo M003-05 đến M003-08, M007-05 đến M007-08 và kiểm tra ngưỡng chặn theo nhóm cùng các chỉ số M005.
