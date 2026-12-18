# Backend/002 · Giao diện và điểm mở rộng

[Đặc tả](spec.md) · [Hợp đồng gốc](../../../contracts/ENG03_OpenAPI_v4.4.json) · [Phần bổ sung 009](../009-backend-foundation/contracts/http.md) · [Kiểm thử](../../../backend/tests/test_verification_history.py) · [Chạy thử](../../../backend/RUNBOOK.md)

## Đường dẫn

Tiền tố U là `/api/v1/deepfake`. Người dùng API gốc cần bearer của phiên USER. Giao diện cùng nguồn thêm `/web` trước U cho bảng dưới. [Lớp xác thực](../../../backend/app/access/http.py) kiểm cookie và tạo bearer nội bộ. Mọi POST dùng Idempotency-Key. Lớp web kiểm Origin và X-CSRF-Token khi ghi. Đăng nhập và PUT quyền vẫn dùng U trực tiếp. Không truyền owner, P1, hành động, mã cha, policy hoặc release từ trình duyệt.

| Thao tác sau U | Nội dung | Kết quả 200 |
|---|---|---|
| POST /verify/start | Start chứa request_id. Có thể gửi header Verification-Mode bằng MANUAL_ONLY | Session mới hoặc phiên hiện hành. Không tự cấp thêm câu khi mở lại |
| GET /verify/sessions/{sid} | Mã phiên từ start hoặc Summary.session_id | Session theo v4.4. Phiên hết hạn chỉ trả ID, version, EXPIRED |
| GET /verify/sessions/{sid}/context | Chỉ chủ trong hạn | [Context](../009-backend-foundation/contracts/context.schema.json) chứa câu chờ, đề xuất, dữ kiện, phiên bản quyền và số bản hướng dẫn |
| POST /verify/answer | Turn theo v4.4. Hỗ trợ quick, propose, confirm, reject, retract, skip | Session. Quick phải dùng đúng question_id từ context cùng version |
| POST /verify/sessions/{sid}/stop | expected_version và client_event_id | Session dừng hỏi. Không xóa các câu đã xác nhận |
| POST /verify/finalize | Finalize theo v4.4, hai header bên dưới khi góp mã | Assessment có Decision. Nếu yêu cầu diễn giải, trả template và llm_calls bằng 0 |
| POST /verify/sessions/{sid}/reopen | expected_version, client_event_id và revision đã chốt | Session với bản hướng dẫn mới, giữ ngân sách câu hỏi và trạng thái dừng |
| GET /assessments/{request_id}/revisions | limit từ 1 đến 100, mặc định 20. Cursor có chữ ký theo chủ, hồ sơ và kích thước trang | items giảm dần, next_cursor nếu còn. Mỗi mục có mã lý do, dữ kiện thay đổi, bản cha, thời điểm chốt nếu có và availability |
| POST /feedback | Feedback gắn đúng request_id, revision và evidence_id cùng hồ sơ nếu phản hồi SEGMENT | Receipt. Không sửa câu trả lời, điểm hoặc quyết định |

GET /jobs/{request_id} giữ nguyên Assessment của 001. Trước khi mở phiên, trường events có thể chứa quan sát AUTH từ đoạn mẫu đã có. Chỉ khi đã mở phiên mới có decision. Hướng dẫn mới không thay đổi dữ liệu trong p1_assessments. Các trường hợp hết hạn hoặc xóa phải qua kiểm quyền ở mỗi lần đọc. Khi chuyển tab, giao diện tải thông tin chủ từ phiên rồi đọc lại dữ liệu. Tham chiếu hồ sơ trong history.state chỉ giúp điều hướng.

## Ghi nguyên tử và phát lại

- [Store](../../../backend/app/verification/store.py) khóa hồ sơ rồi phiên trong PostgreSQL m06. Phiên tăng version theo lệnh được nhận. Chỉ thay đổi căn cứ hoặc mở sửa mới tạo revision. Các snapshot tham chiếu fact, sự kiện và đoạn minh họa cùng hồ sơ. Mỗi bản chỉ được chốt một lần.
- Mỗi thao tác với phiên có expected_version và client_event_id. Retry giữ cả khóa lẫn nội dung. Một sự kiện đã biết trả lại phiên bản đã ghi kể cả khi đổi khóa HTTP. Không phát lại quyền đã rút. Khi nhận 409, đồng bộ phiên và đề nghị người dùng kiểm tra thay đổi trước khi ghi lại.
- Propose.text dài 1–350 ký tự. Giao diện gửi lựa chọn dạng PRESS=YES, DUBBED=UNKNOWN. API cũng đối chiếu một số cụm tiếng Việt dựng sẵn. Không nhận diện được trả 422 CHOOSE_STRUCTURED. PostgreSQL chỉ lưu mã đề xuất và MAC của ý định. Confirm mới tạo dữ kiện. Không đặt lại bộ đếm ba câu khi mở sửa.
- Client mới chọn share_codes gửi cả Consent-Version và Notice-Version từ GET U/assessments/{request_id}/consents. Thiếu cả hai thì chốt và giữ góp mã tắt. Thiếu một header trả 422. Phiên bản cũ trả 409. Chỉ góp tối đa một mã từ YES đã xác nhận thuộc AUTH, PAY, APP, RECOVER hoặc DUBBED. Rút ngay bằng PUT U/assessments/{request_id}/consents/share_codes. Không dựa vào quyền xem video, chat hay cải thiện mô hình.

## Ranh giới triển khai

[Worker](../../../backend/app/jobs/runner.py) tạo đoạn minh họa cho mẫu có kịch bản, cùng giao dịch hoàn thành job. Các mốc thời gian và nhãn ASR/OCR là ví dụ dựng sẵn. Hồ sơ cũ chưa có đoạn được đối chiếu với danh sách SHA-256 và gắn NO_SEGMENT. API không chấp nhận ID của sự kiện đó làm evidence_id. Khi 005 có nguồn thật, dùng evidence_items đã đo và tham chiếu event_evidence tương ứng, giữ provenance, polarity và phạm vi truy cập.

[FixturePolicy](../../../backend/app/verification/service.py) giới hạn môi trường fixture, policy-4.4 và default-v1. [Luật](../../../backend/app/decision_policy/rules.py) chỉ nhận quan sát và dữ kiện hiệu lực. Không truyền điểm P1 vào quyết định. Gói chưa hỗ trợ bị chặn. Khi có phiên bản mới, thêm bộ xử lý theo khóa đã ghim và duy trì bộ đọc bản cũ. Không thay đổi chính sách của hồ sơ đang mở. Dữ liệu hiện dùng bảng 009 sẵn có, chưa cần migration mới.

Chưa chạy ASR/OCR thật, lựa chọn câu tự động, gọi mạng sinh văn bản, review của chuyên viên hoặc thay đổi training.

## Ngoại lệ OTP · T007

- GET hồ sơ kiểm chủ rồi đọc căn cứ mẫu để hiển thị cảnh báo. Thao tác này không tạo phiên, thay đổi P1, cấp câu hay chốt thay người dùng. Giao diện dựa vào label AUTH và polarity DIRECT, không suy từ mã tình huống, điểm P1 hoặc riêng hành động PAUSE.
- Khi start mặc định, AUTH trực tiếp chặn cấp câu từ đầu. Cả Session và context giữ asked_count bằng 0, Session.question rỗng và context không có current_question. Người dùng được bổ sung, xác nhận, rút, chốt và mở sửa. AUTH=NO trái quan sát thêm CONFLICT, giữ PAUSE. NEGATED, QUOTED, UNCERTAIN và tự khai đơn thuần không tự kích hoạt ngoại lệ. PAY kèm PRESS vẫn có câu tiếp theo nếu còn ngân sách.
- Khi bổ sung nguồn muộn, gọi reconcile_direct_auth trong giao dịch giữ khóa hồ sơ. Hàm cũng chạy khi tiếp tục qua start hoặc ghi vào phiên hiện có. Câu chờ được đóng với lý do DIRECT_AUTH, số đã phát được giữ nguyên. Nếu bản hiện tại chưa có quan sát này, lưu thêm một revision cùng P1 và phiên bản lượt người dùng. Đọc lại không cấp câu hoặc sửa lịch sử.
- [Kiểm thử dịch vụ](../../../backend/tests/test_verification_history.py) và [kiểm thử giao diện](../../../frontend/tests/server.mjs) đối chiếu [SC-06](spec.md) và [CT03](../009-backend-foundation/quickstart.md).

## Sai khác cần kiểm lại

Mốc 0–1 giây của dữ liệu dựng hiện chưa khớp [timeline 005](../005-media-evidence/plan.md). Trước khi nối trình phát, kiểm mã đoạn và thời gian trên cùng manifest. Không sử dụng mốc minh họa để chấm dữ liệu thật.
