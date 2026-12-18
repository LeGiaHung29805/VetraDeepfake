# backend/002 · Xác nhận dữ kiện và chốt hướng dẫn

**Trạng thái** [Đã tích hợp trên hồ sơ mẫu](integration.md) · [nghiệm thu](../../../reports/acceptance.md). **Nguồn đối chiếu** 03 Protocol, 08 Agent, 10 AgentOps.

## User story US1 · Ưu tiên P1

Người dùng có thể xác nhận, sửa, bỏ qua dữ kiện hoặc dừng sớm và xem lý do hướng dẫn thay đổi.

## Điều kiện bắt đầu

Cần P1 cuối của 001 và ngân hàng câu hỏi đã ghim. Bản mẫu dùng chuỗi dựng 009. Khi nối thật cần 005 và 010. [Giao diện bằng chứng](../../frontend/002-evidence-ui/tasks.md) dùng để đối chiếu khi tích hợp.

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Trong backend/ phân loại yêu cầu theo nguồn ASR/OCR/MANUAL cùng polarity; chỉ dùng dữ kiện đã xác nhận để cập nhật theo giao thức. | SC-01 · Chạy ca 02 phim AI công bố nguồn và ca 03 clip thật xin mã; kết quả nội dung và P1 độc lập. |
| FR-02 | Triển khai verify/start, answer, sessions và finalize; lưu phiên bản và sự kiện trong giao dịch. | SC-02 · Ca 01 thêm rồi gỡ thúc ép làm thay đổi revision và lý do; P1 và release_id ban đầu giữ nguyên. |
| FR-03 | Trong frontend/src/ thêm xác nhận, sửa, chưa rõ, dừng hỏi và xem lịch sử; lưu feedback theo hợp đồng. | SC-03 · Tải lại nối đúng phiên; chốt lặp không nhân đôi lượt. Diễn giải mẫu có 0 cuộc gọi ngoài. |

## Trường hợp biên

Hai tab gửi cùng expected_version chỉ được một ghi mới; gửi lại client_event_id phải nhận kết quả nhất quán.

## Đầu ra để chuyển bước

### Module thực hiện

- [frontend/src/features/preferences](../../../frontend/src/features/preferences/README.md) — Tùy chọn hỗ trợ.

- [backend/app/content_events](../../../backend/app/content_events/README.md) — Trích sự kiện nội dung.

- [backend/app/verification](../../../backend/app/verification/README.md) — Điều phối phiên xác minh.
- [backend/app/decision_policy](../../../backend/app/decision_policy/README.md) — Ra quyết định và OneCall.
- [frontend/src/features/verification](../../../frontend/src/features/verification/README.md) — Hỏi và sửa dữ kiện.
- [backend/app/feedback](../../../backend/app/feedback/README.md) — Tiếp nhận phản hồi.
- [frontend/src/features/feedback](../../../frontend/src/features/feedback/README.md) — Gửi phản hồi.

### Điều kiện bàn giao

Session có version, revision, dấu vết dữ kiện và lượt diễn giải. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.

## US2 · Sửa dữ kiện sau khi chốt (P1)

Người xem cần biết dữ kiện nào làm thay đổi hướng dẫn khi sửa câu đã trả lời và điều gì vẫn còn sau khi dừng hỏi.

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-04 | Tách đề xuất khỏi xác nhận. Dừng khác bỏ qua. Chỉ loại dữ kiện bị rút và các câu cần dữ kiện đó. Giữ tối đa ba câu chủ động trong cả phiên. | SC-04 · Ca 10 sửa DUBBED từ có sang chưa rõ không còn hướng dẫn dựa trên xác nhận lồng tiếng. Câu phụ thuộc mất hiệu lực, câu độc lập còn. Tải lại không thêm câu và không đổi P1. |
| FR-05 | Cho chốt, mở sửa và xem từng lần chốt theo bản hướng dẫn. Tách quyền góp mã khỏi quyền xem chat và khỏi ý kiến chuyên viên. | SC-05 · Hai lần chốt sau một lần mở sửa có hai bản riêng. Rút mã sau lần thứ hai còn 0 đóng góp. Replay không tạo lượt, ngân sách diễn giải đang tắt. |

Đối chiếu A04–05, A07–08, A17–18, DB03–05, CT02–04, CT06–07 trong [bộ gốc](../../../tests/README.md), [ma trận dịch vụ](../contract-tests.md) và [ca nền](../009-backend-foundation/quickstart.md). Xem [kế hoạch](plan.md) và [task](tasks.md).

## US3 · Nhận cảnh báo ngay và biết nguồn căn cứ (P1)

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-06 | Với AUTH trực tiếp, hiện cảnh báo ngay khi có căn cứ, bỏ qua toàn bộ câu chủ động. Cho tự bổ sung và chốt sau P1. | SC-06 · Mẫu 03 mặc định PAUSE, asked_count=0, không có current_question kể cả tải lại, xác nhận trái quan sát và mở sửa. AUTH bị phủ định, trích dẫn hoặc chưa chắc không tự kích hoạt ngoại lệ này. |
| FR-07 | Dùng sự kiện có nguồn từ 005 theo bản ghim được hỗ trợ, tách đường mẫu. | SC-07 · Cùng clip và hồ sơ cho đúng nguồn, đoạn và evidence_id. Thiếu nguồn không bù bằng kịch bản. Thử sai digest, khác chủ và thiếu đoạn. Không có dữ kiện dùng được thì INSUFFICIENT. |
