# Nghiệm thu cục bộ backend 009 và 004

18/12/2026 · Nhánh `009-backend-foundation` · Nền Git 165d326, thay đổi chưa commit. **TESTED_SYNTHETIC**. [Hướng dẫn](../backend/RUNBOOK.md) · [009](../specs/backend/009-backend-foundation/tasks.md) · [004](../specs/backend/004-identity-consent/tasks.md)

## Phạm vi đã chạy

- Windows, Python 3.12.14, PostgreSQL 15.14, backend/uv.lock. Hai database vetra và vetra_test trên cụm cục bộ riêng. Alembic m01 → m06. Kiểm catalog mỗi DB có 58 bảng gồm alembic_version, 116 chỉ mục kể cả PK và UNIQUE, 81 FK. Database phát triển có 0 tài khoản, 0 hồ sơ. App không có INSERT, UPDATE hoặc DELETE trên p1_assessments.
- `backend/.venv/Scripts/python.exe -m pytest -q backend/tests tests/contracts --tb=short --durations=3` trả **36 passed in 68.73s**. Không còn schema thử tạm. Ruff check, format --check và compileall qua. Thử EXPLAIN ANALYZE truy vấn lịch sử theo chủ trên bảng trống cho 0,033 ms. Đây chỉ là kiểm truy vấn có chạy, chưa đo tải hay P95.
- HTTPS thật tại loopback 8443 dùng chứng chỉ cục bộ. GET openapi.json trả 200 với 9 đường dẫn, GET hai cổng auth/me thiếu phiên đều trả 401 SESSION_REQUIRED. Kiểm đăng nhập, logout và quyền có dữ liệu thử dùng FastAPI TestClient kết nối PostgreSQL thật. Không tạo tài khoản mẫu trong vetra.
- SHA-256 bản [OpenAPI 4.4](../contracts/ENG03_OpenAPI_v4.4.json) khớp docs/source-manifest.json. [Kiểm hợp đồng](../tests/contracts/test_backend_compatibility.py) đối chiếu tĩnh 26 thao tác, 24 đường dẫn, bearer, vai trò, khóa chống lặp, lỗi và schema gốc. Chín đường dẫn mới tách riêng. Chưa tuyên bố đã triển khai hoặc chạy 26 API gốc.

## Đối chiếu kỳ vọng và kết quả

| Phạm vi | Kiểm thực tế và bằng chứng |
|---|---|
| 009 T001–T005, T012, T017 | [Hạ tầng kiểm thử](../backend/tests/conftest.py) tạo schema UUID từng ca, chặn kết nối Python ra mạng ngoài, từ chối DSN test trỏ dev. [Sáu migration](../backend/migrations/versions) tách vai, ghim, ràng buộc FK cùng hồ sơ, khoảng hiệu lực fact, quyền và hạn. Không có P2 mới. explanation_calls chỉ là cấu trúc dự phòng không cấp quyền chạy. |
| 009 T006–T010, DB01–02, DB11, CT05, CT09 | [Hồ sơ và lease](../backend/tests/test_foundation.py). Hai lần gửi đồng thời cùng khóa có một hiệu ứng. Cùng tệp khác người hoặc khóa tạo hồ sơ độc lập. FK chéo bị từ chối. Worker hết lease không ghi muộn. Hàng đầy, rollback và trùng sự kiện được kiểm. Cursor tách chủ và giới hạn thời gian. Không xuất marker riêng. |
| 009 T011–T014, DB03–05, CT02–04 | [Ngữ cảnh](../backend/tests/test_context_store.py). Ca 01 kết thúc version 6, revision 4, hai lần chốt, P1 mẫu 0,79. Kiểm UNKNOWN, phụ thuộc bắc cầu, chống vòng, hai tab, xung đột và rollback. Khôi phục dữ kiện có cấu trúc theo JSON Schema. Câu, lựa chọn và quyết định do bộ thử truyền vào. Không có agent, sinh nội dung hoặc suy luận thật. |
| 009 T015, 004 T001–T002, T004–T006, ID01–05, CT01, CT06–07 | [Danh tính](../backend/tests/test_identity_consent.py) và [tranh chấp quyền](../backend/tests/test_consent_races.py). Chặn tự cấp staff ở HTTP và SQL, kiểm Argon2id, TOTP chống dùng lại, thu hồi vai, CSRF, giới hạn thử sai và đổi tài khoản. Quyền media/chat/training/share_codes riêng. Hai lần ghi cùng version chỉ một thắng. Rút mã rồi phát lại không cộng lại. |
| 009 T016, T020, DB08–09, DB12 | [Xóa](../backend/tests/test_retention.py) và [migration](../backend/tests/test_migrations.py). Dừng giữa các phiên bản, rollback giao dịch DDL, nâng cấp lặp. Chặn dữ liệu thiếu chủ. Dùng pg_dump và phục hồi ba bảng liên quan tới job dựng trước xóa, kiểm sổ xóa độc lập chặn hồi sinh. Kiểm hết hạn và lỗi kho giả. Chưa diễn tập khôi phục toàn cụm hoặc nâng cấp từ CSDL phục vụ thật. |
| 009 T018, DB06–07, DB10, RV01–05 | [Phân quyền và bản chiếu](../backend/tests/test_access_projections.py). Ghim hai gói và hai release, rút thẻ sau rollback, tranh nhận cùng ca, từ chối truy cập của người khác, hủy khi sửa hoặc rút, chốt lặp không thêm ý kiến. Đọc lại quyền trước cấp khóa tài sản, không truyền byte HTTP. Đếm đúng 3 ca, 4 chốt, 2 timeout, 1 ca lỗi. Không lộ chuỗi đánh dấu qua biên nhận, outbox hoặc tóm tắt. |
| 009 T019 | Kiểm tĩnh v4.4 và schema context, đối chiếu các tình huống ở mức lưu trữ như trên. CT08 mới kiểm cấu trúc Monitoring và phân tách số liệu. Thương lượng ops-v2, heartbeat và hồi quy HTTP v4.4 để các mốc tích hợp thực hiện. |

## Chưa nghiệm thu

**004 T003** chờ backend/001 tạo hồ sơ qua HTTP và frontend/005 nối quyền thực tế. Chưa có API upload, phát video, Range, hội thoại, kiểm duyệt, vận hành hay lịch chạy dọn định kỳ. Chưa xác nhận TTL ngoài fixture-v1. Không nhận media thật. Không có thay đổi agent, huấn luyện hay frontend trong đợt triển khai này. Cụm phát triển dùng cùng tài khoản Windows, dịch vụ thực tế cần tách bí mật và cơ chế lưu sổ xóa độc lập.
