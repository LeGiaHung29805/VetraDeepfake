# 007 · Xác nhận dữ kiện và chốt hướng dẫn

**Trạng thái** Đã đặc tả · chờ triển khai/nghiệm thu. **Nguồn đối chiếu** 03 Protocol, 08 Agent, 10 AgentOps.

## User story US1 · Ưu tiên P1

Người dùng có thể xác nhận, sửa, bỏ qua dữ kiện hoặc dừng sớm và xem lý do hướng dẫn thay đổi.

## Điều kiện bắt đầu

Hồ sơ có căn cứ của bước 006 và policy-4.4. Bàn giao trước bước này: [Hiển thị căn cứ theo đoạn và kết quả kỹ thuật](../006-evidence-ui/tasks.md).

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Trong backend/ phân loại yêu cầu theo nguồn ASR/OCR/MANUAL cùng polarity; chỉ dùng dữ kiện đã xác nhận để cập nhật theo giao thức. | SC-01 · Chạy ca 02 phim AI công bố nguồn và ca 03 clip thật xin mã; kết quả nội dung và P1 độc lập. |
| FR-02 | Triển khai verify/start, answer, sessions và finalize; lưu phiên bản và sự kiện trong giao dịch. | SC-02 · Ca 01 thêm rồi gỡ thúc ép làm thay đổi revision và lý do; P1 và release_id ban đầu giữ nguyên. |
| FR-03 | Trong frontend/src/ thêm xác nhận, sửa, chưa rõ, dừng hỏi và xem lịch sử; lưu feedback theo hợp đồng. | SC-03 · Tải lại nối đúng phiên; chốt lặp không nhân đôi lượt. Khi diễn giải timeout, hướng dẫn theo luật vẫn đọc được. |

## Trường hợp biên

Hai tab gửi cùng expected_version chỉ được một ghi mới; gửi lại client_event_id phải nhận kết quả nhất quán.

## Đầu ra để chuyển bước

### Module thực hiện

- [frontend/src/features/preferences](../../frontend/src/features/preferences/README.md) — Tùy chọn hỗ trợ.

- [backend/app/content_events](../../backend/app/content_events/README.md) — Trích sự kiện nội dung.

- [backend/app/verification](../../backend/app/verification/README.md) — Điều phối phiên xác minh.
- [backend/app/decision_policy](../../backend/app/decision_policy/README.md) — Ra quyết định và OneCall.
- [frontend/src/features/verification](../../frontend/src/features/verification/README.md) — Hỏi và sửa dữ kiện.
- [backend/app/feedback](../../backend/app/feedback/README.md) — Tiếp nhận phản hồi.
- [frontend/src/features/feedback](../../frontend/src/features/feedback/README.md) — Gửi phản hồi.

### Điều kiện bàn giao

Session có version, revision, dấu vết dữ kiện và lượt diễn giải. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.
