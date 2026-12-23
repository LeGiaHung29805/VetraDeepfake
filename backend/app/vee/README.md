# Vee ENG03 4.4 · Lõi xử lý cục bộ

[API phiên, lưu trữ và quyền truy cập](../../../specs/agent/001-agent-orchestration/contracts/session-api.md) · [Bản R8 đã duyệt](../../../specs/agent/review-r8.md) · [Nghiệm thu nền](../../../specs/agent/acceptance44.md) · [Kiểm thử mã](../../tests/test_vee44_core.py)

Lõi Python nhận dữ kiện đã gắn phạm vi hoặc dùng [ML0 tiếng Việt](ml0.py) để trích từ lời thoại mẫu. [Phép đo N1–N3](../../../reports/vee-ml0-dev.md). Mỗi việc có một action_ref. Policy xét bốn hành động theo thứ tự PAUSE, VERIFY, INSUFFICIENT và NO_MATCH, rồi giữ lý do riêng của từng việc. Câu hỏi và lời dẫn dùng chung bộ đã ghim bằng mã SHA-256. Phản hồi đến từ mẫu tiếng Việt. Phần thử tri thức dùng TEST_R7 hoặc TEST_R8.

## Chạy thử

Từ gốc repo với Python 3.11 trở lên.

Chạy `python -X utf8 -m backend.app.vee.ml0` rồi nhập một dòng lời thoại dựng. Với `--personal-payment`, thử “Chuyển tiền cho A”, sau đó lần lượt nhập YES, NO và RETRACT. Với `--personal-chat`, thử “Gửi mã OTP” rồi SEND để xác nhận hoặc UNKNOWN khi chưa rõ. CLI dùng kho minh họa TEST_R8 và không ghi lời nhập vào kho. Chỉ dùng nội dung giả lập, tránh nhập bí mật hoặc tên thật.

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

## Risk Policy v1.0 trên localhost

[Điểm và ngưỡng](../../../specs/agent/001-agent-orchestration/risk-score.md) · [Số đo DEV_ONLY](../../../reports/vee-risk-p95.md) · [Hợp đồng nội bộ](../../../specs/agent/001-agent-orchestration/contracts/orchestrator-local.md#bản-chiếu-shadow)

Để chạy trên một môi trường mẫu đã có [migration m18](../../migrations/versions/m18_vee_risk_shadow.py), đặt hai cờ trong tiến trình khởi động backend local. Mặc định Shadow tắt. Giữ quy trình sao lưu và nâng schema của [runbook](../../RUNBOOK.md) nếu quản trị một database lâu dài. Bộ kiểm bên dưới tự tạo schema tạm trong vetra_test, không cần nâng database public để xem kết quả thử.

```powershell
$env:VETRA_VEE_V2_SAMPLES = '1'
$env:VETRA_VEE_RISK_SHADOW = '1'
```

Khởi động lại backend và mở phiên V2 mới trên video mẫu. Chọn lo ngại về chia sẻ màn hình, xác nhận Q15, tự mở Q11, báo đã chia sẻ rồi rút Q11. Kết quả nội bộ lần lượt là 45–55, 55 và 45–55. Chỉ người có quyền, trong giao dịch nội bộ và khi còn hiệu lực, mới đọc được bản hiện hành qua `risk_shadow.current_report`. Điểm không có trong giao diện, API hay đầu vào EXPLAIN. Cờ KB và EXPLAIN độc lập.

Tắt bằng `VETRA_VEE_RISK_SHADOW=0` trong cấu hình tiến trình và khởi động lại. Không tự nâng phiên cũ. Bản chạy thử bỏ qua lỗi, tác vụ mất hoặc điểm muộn. Tra mã VEE_RISK_STALE, VEE_RISK_ACCESS_OR_VERSION, VEE_RISK_INVALID_OR_UNAVAILABLE và VEE_RISK_FAILED trong log nội bộ. Không ghi token, lời thoại hay điểm vào log.

Chạy từ gốc repo với backend đã đồng bộ phụ thuộc. Các bài PostgreSQL chạy lần lượt.

```powershell
$py = 'backend/.venv/Scripts/python.exe'
& $py -m pytest -q -s backend/tests/test_vee_risk.py backend/tests/test_vee_risk_shadow.py
$env:VETRA_RISK_BENCH = '1'
$env:VETRA_RISK_PAIRS = '160'
$env:VETRA_RISK_POOL = '0'
& $py -m pytest -q -s backend/tests/test_vee_risk_benchmark.py::test_pending_pause
$env:VETRA_RISK_POOL = '1'
& $py -m pytest -q -s backend/tests/test_vee_risk_benchmark.py
```

### Đo độ trễ trả PAUSE

[Đo lại sau khi tách lượt đọc thẻ](../../../reports/vee-early-pause.md) · [Các phép đo theo cặp trước đó](../../../reports/vee-risk-p95.md) tách thời gian lấy kết nối khỏi phần còn lại của POST. Bài đo mặc định 160 cặp mỗi cấu hình, ít nhất 40, bỏ năm cặp làm nóng. Đầu ra cục bộ trong `artifacts/vee-risk` gồm pause.json, pooled.json và hai tệp .samples.json. Mỗi cặp đổi thứ tự bật và tắt. Bài kiểm dừng với lỗi nếu P95 tăng quá 10%, số lần lấy kết nối trên đường phản hồi khác hai, hoặc kết quả trả về khác nhau sau khi bỏ mã hồ sơ.

Cổng phục hồi dùng một kết nối riêng. Xác thực và xử lý lệnh Vee dùng chung giao dịch với khóa phiên và người dùng đến lúc kết thúc lệnh. FastAPI đóng giao dịch trước phản hồi bằng `Depends(scope="function")`. Tác vụ Shadow và EXPLAIN phải tự xác thực lại và dùng kết nối mới. Chỉ giữ token ngắn hạn cho tác vụ, không truyền kết nối hay quyền đã kiểm từ lệnh trước.
