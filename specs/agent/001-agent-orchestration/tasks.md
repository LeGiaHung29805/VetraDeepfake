# 001 · Công việc sau duyệt

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M001](../metrics.md#m001) · [Hợp đồng điều phối](contracts/orchestration.md)

- [x] T001-1 · Ghim phiên bản và quyền. Đánh dấu P1 còn chờ hoặc đã gắn, cho phép cảnh báo sớm.
- [x] T001-2 · Tạo giao dịch idempotent, mô phỏng hai tab, lỗi trước và sau gửi.
- [ ] T001-3 · Đối chiếu API và duyệt riêng khả năng sinh trước khi nối nhà cung cấp.
- [ ] T001-4 · Chạy ca đối chứng trên phiên bản đã ghim, lưu số quan sát, sai lệch và kết luận cho [M001](../metrics.md#m001).

- [x] T001-EX-1 · Sau duyệt, đặc tả cổng từ snapshot lần chốt đầu, trạng thái tra KB, quyền và lý do từ chối theo [EX001-01–05](explain.md#điều-kiện-xét-lượt).
- [x] T001-EX-2 · Hiện thực lưu V2 trước, đặt chỗ một lần, giao giả lập, thời hạn, đọc lại và thu hồi theo [vòng đời EXPLAIN](explain.md#thao-tác-của-người-dùng-và-vòng-đời-lượt).
- [x] T001-EX-3 · Chạy [ca nghiệm thu](../review-explain.md#ca-nghiệm-thu), báo M001 theo mẫu số và phiên bản fixture. Ghi 0 lượt ra mạng trong cấu hình local.

[OR-T1 đến OR-T4](orchestrator.md#lộ-trình-sau-khi-duyệt) đã được duyệt phạm vi local. [Chi tiết đã duyệt](implementation-review.md) · [Biên bản 24 ca theo tầng](review-24.md). [OR-A01 đến OR-A28](contracts/orchestrator-local.md#ma-trận-nghiệm-thu-được-đề-xuất) là ma trận kiểm mới.

- [x] OR-T1 · OR-01/02/07/09. Ghim [Session.explain_mode, Session.explain_format](data-model.md#ràng-buộc-điều-phối-lần-3), kiểm phiên cũ và quyền trên HTTP. Thử phát lại sau mất quyền và hai lệnh tranh cùng phiên bản. Chỉ 001 điều phối việc ghi phiên.
- [x] OR-T2 và OR-T4, riêng Shadow v1.0 · [Ghim bản, ghi sau phản hồi, kiểm vòng đời OR-A26 và đo các chỉ số DEV_ONLY](../../../reports/vee-risk-shadow.md). Các mục lớn bên dưới vẫn mở cho phần điều phối còn lại và thẩm định độc lập.
- [x] OR-T2 · OR-02/03/04/07/11. Kiểm hai luồng, [Session.asked_count, Decision.action](data-model.md#ràng-buộc-điều-phối-lần-3), nhãn cảnh báo và đọc lại. Kiểm PAUSE khi kho chậm và 008 mất quan sát. Đối chiếu im lặng, HINT và số câu thực phát. Ghim [RiskSnapshot.policy, RiskSnapshot.mode, RiskSnapshot.action_ref, RiskSnapshot.evidence_revision, RiskSnapshot.operation, RiskSnapshot.progress, RiskResult.rule, RiskResult.band, RiskResult.base, RiskResult.status, RiskResult.low, RiskResult.high](data-model.md#risk-policy-v10) cho Shadow đã kiểm riêng ở trên.
- [x] OR-T3 · OR-05/06/08/12. Tích hợp [Lookup.status, Lookup.reason, Attempt.state, Attempt.guidance_revision, Attempt.evidence_revision](data-model.md#ràng-buộc-điều-phối-lần-3), một lượt AUTO_MISS với FLEX_V1, chốt, thu hồi và dự phòng. Thử [lỗi đồng thời](contracts/orchestrator-local.md#thứ-tự-khi-nhiều-điều-kiện-cùng-sai), tiến trình chết sau khi thắng quyền giao và callback lặp.
[Đợt kiểm tại máy 28–29/12](../../../reports/vee-grounding.md) · OR-A23 qua 24 ca theo tầng. AUTO_MISS đạt 12/12 lần đo, M11 còn một lần trượt. Giữ C4 ở tầng hợp đồng và tách chỉ số độc lập.

- [ ] OR-T4 · OR-01–12. Chạy 28 nhóm nghiệm thu, gồm 24 tình huống tại OR-A23 và [RP01–36 và H01–12](risk-score.md#ca-đối-chiếu-cho-or-a26) tại OR-A26. Kiểm Shadow theo [M001-05–12](../metrics.md#risk-policy-v10). Đối chiếu độ trễ, chi phí và chất lượng với V2 và pilot. Đánh dấu phần cần dữ liệu thật riêng. [Đối soát phiên, lượt và trace](implementation-review.md#or-t4--kiểm-quyết-định-và-bằng-chứng) kể cả khi thiếu nguồn. Kiểm đường đọc operator không đổi nghiệp vụ.

T001-1 và T001-2 đã có [API phiên Vee v2](contracts/session-api.md) và [bộ kiểm HTTP/PostgreSQL](../../../backend/tests/test_vee_session_api.py) cho luồng cục bộ. Đã kiểm P1 đến muộn, phiên bản lệnh, hai tab, phản hồi gửi lại và mất quyền. Lượt hồi quy chung ngày 21/12/2026 đạt 102/102. T001-3 và T001-4 vẫn mở cho phiên người dùng. [Demo giáo dục gọi Gemini thật](../007-agent-evaluation/spec.md#vee-và-gemini) nằm ngoài phiên và không cấp quyền nối dịch vụ vào hồ sơ.

**Thử lỗi** · Bấm chốt hai lần, đổi thiết bị, tắt trợ lý, rút nguồn khi đang sinh, hết quyền khi xem lịch sử.
Kiểm mẫu tài liệu không đóng các task triển khai.

- [ ] ENG03 v4.4 · Kiểm đủ 30 cấu hình. Kiểm đúng điều kiện từng chế độ. AUTO_MISS đòi VERIFY + MISS/NO_CARD sau xác nhận đủ điều kiện. Giữ riêng pilot m17. Thử timeout, hai tab và lỗi sau khi đặt. Không cấp lại lượt khi sửa hoặc chốt lại.

[Biên bản chạy thử EXPLAIN](../../../reports/vee-explain-local.md) ghi bốn ca yêu cầu và các ca hồi quy đã chạy. [Đối chiếu đủ 14 nhóm ca và số đo local](../../../reports/vee-explain-acceptance.md) ghi rõ ca kiểm qua runtime, ca tiêm lỗi và ca mới có ở hợp đồng. Mở rộng dữ liệu hoặc chế độ thật cần vòng duyệt riêng.

<a id="or-a01"></a>

## OR-A01 · Cảnh báo sớm

- [x] T001-5 · Sửa [ca PAUSE bị chậm khi đọc kho](../007-agent-evaluation/local-regression.md#pause-kb) trong OR-T2/OR-T4. Giữ kiểm quyền hồ sơ trước khi trả. Khi đủ căn cứ, trả hành động, lời dẫn an toàn và trạng thái P1 mà không phụ thuộc kết quả đọc thẻ. Chỉ bổ sung thẻ còn quyền trên bản ghim sau đó. Kiểm cả kho chậm, lỗi và thu hồi giữa hai thời điểm.
- [x] T001-6 · Kiểm hồi quy HTTP và UI với P1 chờ và đã gắn. Yêu cầu PAUSE nhìn thấy khi kho còn bị giữ, 0 câu chủ động, 0 lượt EXPLAIN, cùng P1 và hành động sau cập nhật. Đo lại M001-04 trên hai cấu hình kết nối. Nếu đổi trình tự đọc hay hợp đồng, đồng bộ schema, frontend và ca tương thích trong cùng thay đổi.

[Bằng chứng OR-A01 và M001-04](../../../reports/vee-early-pause.md) · Đạt trên mẫu. OR-T2 đã hoàn tất trên mẫu. OR-T4 còn mở cho các nhóm khác và thẩm định độc lập.

## Công việc liên quan D08–D10

[Đã duyệt D08–D10](../review-rag-llm-ci.md) · Các dòng dưới phân công bằng chứng cho bốn bước. Trạng thái của từng phần xem tại bảng công việc tương ứng. Chúng không tạo thêm lượt, API hoặc nhóm OR-A.

| Bước | [005](../005-agent-knowledge-base/tasks.md#bổ-sung-d08) | [006](../006-agent-response-templates/tasks.md#bổ-sung-d09) | [Operations](../../operations/001-operations-acceptance/tasks.md#bổ-sung-d10) | Nhóm cần đối chiếu chính |
|---|---|---|---|---|
| OR-T1 | RAG-T1 | LLM-T1 | CI-T1 | OR-A07, 09, 10, 12, 22 |
| OR-T2 | RAG-T2 | LLM-T2 | CI-T2 | OR-A01–06, 13–17, 21 |
| OR-T3 | RAG-T3 | LLM-T3 | CI-T3 | OR-A08, 18–20, 27 |
| OR-T4 | RAG-T4 | LLM-T4 | CI-T4 | OR-A11, 23–26, 28 và kiểm đủ [28 nhóm](contracts/orchestrator-local.md#ma-trận-nghiệm-thu-được-đề-xuất) |
