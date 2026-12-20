# Tích hợp Vee trên nền develop

[Hồ sơ duyệt](README.md) · Mốc đối chiếu `574729c` · 20/12/2026 · Đọc mã, hợp đồng và trạng thái công việc. Chưa chạy dịch vụ.

Mục tiêu là thay đổi nhỏ nhất để một Vee sử dụng được các thành phần đã có. Cột mốc trong tài liệu backend ghi bằng chứng của nhánh nền. Mỗi yêu cầu bổ sung bên dưới vẫn là thiết kế chờ duyệt.

## M001

**Đã có** · [Dịch vụ xác minh](../../backend/app/verification/service.py) quản lý phiên, ghi lệnh chống trùng và dùng SCRIPTS cho sáu kịch bản dựng. [Lớp trình bày](../../backend/app/verification/presentation.py) chiếu trạng thái theo hợp đồng hiện hành. Không đưa trường Vee mới vào DTO đóng.

**Cần nối** · [Hợp đồng 001](001-agent-orchestration/contracts/orchestration.md) tách trạng thái media, phiên, bản quyết định và lần hiển thị. Tái kiểm chủ, hạn, version và bộ ghim trong giao dịch. Lệnh lặp trả cùng hiệu lực, lệnh muộn bị từ chối. Thử X08–09 với hai cửa sổ và xóa giữa lượt. Không cấp phiên thứ hai cho một luồng sửa.

## M002

**Đã có** · [Bộ nhận dạng](../../backend/app/content_events/rules.py) dùng mẫu chữ và nghĩa FIRST cũ. [Biên đoạn](../../backend/app/evidence/media.py) đã có [kiểm thử](../../backend/tests/test_evidence_boundaries.py). Kiểm biên không chứng minh trích đúng nghĩa câu.

**Cần nối** · Lưu các [quan sát](002-agent-data-foundation/contracts/observations.schema.json) riêng trước phép chiếu rút gọn. Khóa phiên bản cho toàn chuỗi. Kiểm kênh, vai, phủ định và phạm vi trước khi cấp dữ kiện trực tiếp. Dùng X03, X04, X07, X10. Chặn phát hành nếu bộ đọc cũ làm mất nghĩa mới.

## M003

**Đã có** · [Policy](../../backend/app/decision_policy/rules.py) nhận cặp nhãn và cực tính. Phép đọc theo request và hợp mã trực tiếp với câu trả lời hiệu lực chưa chứng minh các mã thuộc cùng một yêu cầu.

**Cần nối** · Tính từng phạm vi trước khi rút gọn, sau đó chọn hành động theo [bảng ưu tiên](003-agent-rule-base/data-model.md). Một hồ sơ đơn nghĩa phải qua kiểm hồi quy trên bộ mã tương ứng. X04 cố ý tách hai kết quả của cùng tập mã. Không tuyên bố tương thích tuyệt đối với hành vi gom mã cũ.

## M004

**Đã có** · [Kho phiên](../../backend/app/verification/store.py) giữ session_id, question_id, ordinal, question_bank_version, intent_code, reason_code, issued_version và closed_version. Hàm next_question đang dừng theo direct_auth. [Hồi quy A07](../../backend/tests/test_verification_history.py) có nhánh hai câu sau PAY và PRESS.

**Cần nối** · [Lần phát câu](004-agent-question-bank/contracts/issuances.schema.json) gắn thêm bản quyết định, phạm vi và nguyên văn tái lập được. Giữ question_id hiện hành trên đường truyền khi đủ để tìm đúng lần phát trong phiên. Thử phát trùng, câu đã đóng và sửa đồng thời. Với vi-2 dừng sau một câu nếu câu đó đã đủ R02. Khóa kỳ vọng lịch sử theo phiên bản, không thay âm thầm kết quả A07.

## M005

**Đã có** · [Đường đọc](../../backend/app/knowledge_releases/routes.py) `GET /api/v1/deepfake/assessments/{request_id}/knowledge`, [dịch vụ](../../backend/app/knowledge_releases/service.py), [mô hình](../../backend/app/knowledge_releases/models.py) và [OpenAPI](../backend/003-knowledge-release/contracts/manual-knowledge.openapi.json) có bộ ghim, thông tin nguồn và phản hồi MATCH hoặc NONE. Xem [kiểm thử quy trình](../../backend/tests/test_knowledge_workflow.py). [T007–T008](../backend/003-knowledge-release/tasks.md) đã có dấu hoàn thành cho bộ thủ công.

**Cần nối** · Ràng buộc bản quyết định với phiên bản thẻ và vị trí dẫn chứng hiện còn quyền. Thêm hợp đồng có phiên bản nếu cần mở rộng DTO. NONE trên đường đọc không chứng minh đã tìm hết thẻ hợp lệ. Chỉ kết luận MISS khi kiểm đủ điều kiện nội bộ. Khi nguồn bị thu hồi, ẩn phần phụ thuộc, giữ mẫu nền và căn cứ độc lập. Thử X06, X08, X10.

## M006

**Đã có** · [Giao diện xác minh](../../frontend/src/features/verification/Verification.tsx) dùng dữ liệu hiện hành. Giữ nguyên cách đọc context_state và result_state, kể cả INCONCLUSIVE.

**Cần nối** · Tạo [hai phần hiển thị](006-agent-response-templates/data-model.md) từ dữ liệu có quyền. Chỉ ra đâu là đầu ra detector, lý do luật và khuyến nghị bổ sung. Thiếu slot, mất nguồn hoặc màn hình cũ thì hạ về mẫu nền đúng hành động. Kiểm bàn phím, đọc màn hình, X01–02, X05 và X12.

## M007

**Đã có** · Ca dựng của backend và [48 ca phát triển](examples.md) có thể kiểm hồi quy trên dữ kiện đã mã hóa. [Biên bản](review.md) tách kiểm cấu trúc khỏi đo sản phẩm.

**Cần nối** · Chốt bản kê tập, nhãn độc lập, giao thức so cặp, ngưỡng chặn và [chỉ số](metrics.md) trước khi mở tập kín. Mỗi kết quả gắn đúng tổ hợp phiên bản, tầng đầu vào và mẫu số. Để NOT_RUN nếu chưa chạy. Không chuyển con số kiểm schema thành độ chính xác Vee.

<a id="media"></a>
## Điều kiện kiểm từ video thật

1. [005 T004](../backend/005-media-evidence/tasks.md) đã kiểm biên. Đối chiếu tiếp [010 T009 và T012](../backend/010-inference-integration/tasks.md) cho gói suy luận và worker, [002 T008](../backend/002-verification-policy/tasks.md) cho bộ trích sự kiện được duyệt. T009 và T008 còn mở ở mốc nền. Worker chạy dữ liệu dựng chưa đủ để xác nhận luồng thật.
2. Lập bản kê clip được phép dùng, kênh dự kiến, mốc đoạn, nhãn độc lập và thời hạn xóa. Chạy lần lượt đủ hai kênh, thiếu tiếng, thiếu mặt, cả hai kênh không dùng được, tệp hỏng, quá hạn, thử lại, hủy, xóa và trả muộn. Không bù dữ liệu cho kênh thiếu.
3. Với mỗi lượt ghi ID thử, trạng thái, tham chiếu đoạn, phiên bản, hành động, lần hỏi, bằng chứng nguồn hoặc lý do hạ về mẫu nền. So từ tải tệp tới chốt, đọc lại và xóa. Không ghi clip, mật khẩu, mã xác thực hay toàn văn riêng tư vào báo cáo. Tách lỗi detector, trích xuất và policy.
4. Dùng hai tài khoản kiểm quyền ở đọc, sửa, phát câu và dẫn nguồn. Đưa câu ra lệnh giả vào lời thoại, OCR và thẻ thử. Chúng chỉ là dữ liệu, không cấp quyền, kích hoạt công cụ hoặc thay chính sách. Mọi rò chéo hồ sơ hay ghi sau xóa đều chặn mở thử.

**Trạng thái** · Chờ duyệt thiết kế. Tích hợp thật và đo độc lập chưa chạy trong lượt rà này.
