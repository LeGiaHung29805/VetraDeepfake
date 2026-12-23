# Frontend 007 · Công việc sau khi duyệt

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Phiếu duyệt](checklists/requirements.md) · [Cách bật thử](../../../backend/RUNBOOK.md#frontend-007--bật-thử-phiên-vee-trên-hồ-sơ-mẫu) · [Bộ kiểm Chromium](../../../frontend/tests/vee-v2.mjs)

- [x] T007-01 · Kết nối GET, POST và lệnh phiên V2. Kiểm bearer web, CSRF, khóa chống lặp và trạng thái tải lại.
- [x] T007-02 · Hiện khu kỹ thuật riêng, hướng dẫn ưu tiên PAUSE và câu hỏi một lần phát. Nối lựa chọn chủ đề, bỏ qua, dừng, chốt và mở lại để rút câu.
- [x] T007-03 · Kiểm hai tab, mạng gián đoạn, phiên cũ, mất quyền và cấu hình quay lui. Ghi kết quả SC-01 đến SC-03 và SC-05.
- [x] T007-04 · Kiểm bàn phím, focus, đọc màn hình và chiều rộng 360px. Chạy test, build và lưu ảnh thử cho SC-04.

Bằng chứng giao diện nằm trong `artifacts/frontend-007/` sau khi chạy bộ kiểm Chromium với backend TLS và schema PostgreSQL test. Bộ kiểm đối chiếu cây trợ năng và focus trong Chromium. Kết quả B2/PENDING được kiểm bằng phản hồi cố định ở trình duyệt và bằng API trong bộ kiểm backend. [Kiểm phục hồi bằng bàn phím](../../../docs/next_turn/README.md#vee-v2--bàn-phím-và-phục-hồi-thao-tác) bổ sung bỏ qua, sửa, hủy sửa, rút, dừng và chốt khi mạng gián đoạn.
