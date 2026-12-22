# 005 · Công việc sau duyệt

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M005](../metrics.md#m005) · [Đọc 40 thẻ](catalog.md)

- [ ] T005-1 · Chốt sổ nguồn, phạm vi, lịch kiểm và quy trình đồng ý.
- [ ] T005-2 · Thử nhập chênh lệch, trùng, bất đồng, chỉ thị độc và rút quyền.
- [ ] T005-3 · Diễn tập phát hành, đổi bản, xóa cache phụ thuộc và rollback không hồi sinh thẻ.
- [ ] T005-4 · Chạy ca đối chứng trên phiên bản đã ghim, lưu số quan sát, sai lệch và kết luận cho [M005](../metrics.md#m005).

- [x] T005-LOCAL · Kiểm Q15, Q11, link gốc trên TEST_R8 và ẩn cả thẻ lẫn link khi thu hồi trên phiên đã chốt.

Phần mô phỏng đã nối qua [API Vee V2](sample-integration.md). Ca mẫu kiểm Q15, chủ hồ sơ, tách tổ chức, tắt cờ, thu hồi nguồn mẫu, thẻ hoặc release, phát lại lệnh và đọc lại sau khởi động.

[Phát hành có quyền](authorized-release.md) đã có quy trình nhập, duyệt, kích hoạt, ghim, rút và quay lui cho nhóm K35/K39. Bộ kiểm dùng biên nhận giả lập. T005-1 và T005-R8-1 còn phần đối chiếu chứng từ thật và ký duyệt nguồn. T005-3 đã diễn tập nhóm đầu trên schema thử. Đánh giá thực nghiệm M005 tiếp tục theo kế hoạch.

**Thử lỗi** · Nguồn mới, trùng, đổi, từ chối, gián đoạn, thu hồi, nội dung có chỉ thị và phản hồi rút đồng ý.
Kiểm mẫu tài liệu không đóng các task triển khai.

- [ ] ENG03 v4.4 · Kiểm bản nhập thủ công, đồng ý chia sẻ chủ đề, nguồn độc lập và thu hồi trên bản ghim. Mô phỏng K21 trước và sau phát hành. Để tự động hóa thu thập sau thí điểm.

## R8 · Sau khi duyệt thiết kế

- [ ] T005-R8-1 · Đối chiếu từng khẳng định, họ nguồn, phiên bản và quyền. Chặn xuất bản khi còn một bước chưa ký.
- [ ] T005-R8-2 · Đối chiếu 162 điều kiện và 20 cặp trên môi trường thử. Kiểm cache và thu hồi chéo phiên bản.
- [ ] T005-R8-3 · Thử rút đồng ý, xóa dữ liệu dẫn xuất, đóng hàng chờ dưới ngưỡng và đo M005-06 đến M005-13.
