# Vee ENG03 4.4 · Lõi xử lý cục bộ

[API phiên, lưu trữ và quyền truy cập](../../../specs/agent/001-agent-orchestration/contracts/session-api.md) · [Bản R8 đã duyệt](../../../specs/agent/review-r8.md) · [Nghiệm thu nền](../../../specs/agent/acceptance44.md) · [Kiểm thử mã](../../tests/test_vee44_core.py)

Lõi Python nhận dữ kiện ML0 đã gắn phạm vi. Mỗi việc có một action_ref. Policy xét bốn hành động theo thứ tự PAUSE, VERIFY, INSUFFICIENT và NO_MATCH, rồi giữ lý do riêng của từng việc. Câu hỏi và lời dẫn dùng chung bộ đã ghim bằng mã SHA-256. Phản hồi đến từ mẫu tiếng Việt. Phần thử tri thức dùng TEST_R7 hoặc TEST_R8.

## Chạy thử

Từ gốc repo với Python 3.11 trở lên.

```powershell
python -X utf8 -m backend.app.vee.replay --case SPLIT
python -X utf8 -m backend.app.vee.replay --case SCREEN --release TEST_R8 --interactive
```

Ở ca SPLIT, người gửi đề nghị chuyển tiền và lời thúc ép thuộc hai việc khác nhau. Kết quả chung là VERIFY. Ở ca SCREEN, chọn YES cho Q15. Vee chuyển từ INSUFFICIENT sang VERIFY và trả mã thẻ minh họa K35. Dùng NO, UNKNOWN hoặc SKIP để so sánh, hoặc STOP để dừng.

```powershell
python -m pytest -q -c backend/pyproject.toml backend/tests/test_vee44_core.py
python -B specs/agent/validate_review.py
```

## Bằng chứng theo specs

| Mô-đun | Phần có mã và bộ kiểm | Việc tiếp theo |
|---|---|---|
| 001 | API Vee v2 lưu phiên qua m15, kiểm chủ hồ sơ, chống lặp lệnh và gắn P1 đã lưu | Tích hợp giao diện, giữ nhiều bản cấu hình khi nâng cấp và nghiệm thu cổng EXPLAIN |
| 002 | Chiếu quan sát đã gắn nhãn và đủ điều kiện theo từng việc. Tách cài đặt khỏi chia sẻ màn hình. | Adapter nguồn thật, chất lượng ASR/OCR và căn cứ theo đoạn |
| 003 | 14 luật theo việc. So 128 tổ hợp đơn phạm vi với chính sách backend, kiểm 33 ca phạm vi và 100 ca đối chứng | Đo trên dữ liệu độc lập |
| 004 | 18 câu, 88 lựa chọn. Có HTTP và giao diện để sửa lựa chọn, tự mở Q07/Q11 và kiểm ngân sách | So QB-B trên cùng ca đã ánh xạ và kiểm đọc màn hình với người dùng |
| 005 | Chọn thẻ TEST_R8 trong Vee V2 mẫu, ghim phiên và áp thu hồi ở mỗi lần đọc. Đối chiếu 20 cặp R7/R8. | Phát hành tri thức được cấp quyền cho hồ sơ thật. Kho đề xuất thiếu tri thức để sau MVP. |
| 006 | Lời dẫn cục bộ theo hành động và căn cứ. Với VERIFY có xung đột, dùng SOURCE_CHECK theo spec 006. | Tích hợp giao diện trình bày căn cứ và kiểm quyền tại lúc trả |
| 007 | [Đối chứng cục bộ](../../../specs/agent/007-agent-evaluation/local-regression.md) trên 100 ca chính sách, 33 ca hỏi và 20 cặp KB. Số đo thực nghiệm giữ NOT_RUN. | Thu tập kín có quyền và chạy đánh giá thực nghiệm |

API Vee v2 dùng chung lõi với CLI. API lưu phiên theo hồ sơ, còn CLI dùng bản diễn tập trong bộ nhớ. Khi rút một câu, bản này vô hiệu cả các câu đến sau trong cùng việc để tránh giữ dẫn xuất đã mất căn cứ. Khi triển khai đồ thị phụ thuộc, cần thu hẹp việc vô hiệu theo căn cứ thực tế. CLI chỉ hiển thị mã thẻ mô phỏng. Quyền cấp cho thẻ và dữ liệu thật đi qua quy trình phát hành riêng.
