# Backend/003 · Bộ thủ công US3

**Lịch sử triển khai US3 tại m09.** Hiện US1/US2 đã được bổ sung theo yêu cầu mới: xem [thiết kế m10](workflow.md) và [báo cáo mới](../../../reports/knowledge-management-workflow.md). Các giới hạn “còn hoãn”, quyền app chỉ SELECT và API chưa bật bên dưới chỉ mô tả thời điểm bàn giao US3; không dùng làm trạng thái hiện hành.

Nhánh `feature/003-knowledge-release`, từ develop `742ca0d`, có snapshot phụ thuộc 007–008 chưa commit. [Bằng chứng](../../../reports/backend-003.md) · [Manifest schema](contracts/manual-manifest.schema.json) · [OpenAPI](contracts/manual-knowledge.openapi.json).

## Phạm vi

Thực hiện T007–T008/FR-06 trước theo spec: bộ thẻ và câu hỏi được duyệt thủ công, bộ đọc có phiên bản, pin riêng cho mỗi hồ sơ, quyền nguồn/hạn/thu hồi và mẫu cơ bản khi thiếu nguồn. Nối frontend người dùng và danh sách vận hành. T001–T006 vẫn hoãn: không quét web, không mở quy trình đề xuất/duyệt/publish trực tuyến, không tự biến phản hồi thành thẻ hoặc phát hành. Không triển khai agent, gọi dịch vụ sinh văn bản, suy luận thật hoặc training.

## Manifest và công cụ quản trị

`manual-v1` chỉ dùng môi trường fixture và locale vi; không mở đường nhận dữ liệu thật. Manifest chứa label, hạn, editor_id/reviewer_id, nguồn có quyền dùng và trích đoạn đã rà, thẻ có version và ca dương/loại trừ, câu hỏi theo mã của bộ luật đang hỗ trợ. Người soạn và người duyệt phải khác nhau, đang ACTIVE và có vai trò editor/reviewer trong cùng tổ chức publisher. Công cụ này nhập kết quả duyệt ngoài luồng; luồng duyệt tương tác thuộc US1/US2 còn hoãn.

`backend.knowledge` chạy tại terminal riêng có cấu hình migrate, xác thực publisher bằng mật khẩu/TOTP qua lời nhắc kín. Không truyền bí mật trên command line. App/worker không được ghi kho thủ công. Không tạo tài khoản mặc định. Có thể cấp tài khoản STAFF bằng công cụ backend.staff hiện có.

```powershell
python -m backend.knowledge check path/to/manifest.json
python -m backend.knowledge install path/to/manifest.json --initial
python -m backend.knowledge install path/to/r2.json --expected-current <release-uuid>
python -m backend.knowledge activate <release-uuid> --expected-current <current-uuid>
python -m backend.knowledge revoke CARD K05 --reason SOURCE_WITHDRAWN
python -m backend.knowledge revoke SOURCE S01 --reason SOURCE_WITHDRAWN
python -m backend.knowledge revoke RELEASE <release-uuid> --reason INCORRECT_CONTENT
```

`check` chỉ kiểm cấu trúc và ca logic, không xác nhận quyền DB hoặc phê duyệt. Install kiểm lại tất cả trong một giao dịch; nguồn không đủ quyền, hết hạn, tự duyệt, vai trò mất hiệu lực, ca âm khớp hoặc pointer khác dự kiến đều bị từ chối. Import cùng manifest chỉ trả lại release cũ, không đổi pointer đang chạy. Muốn quay về bản cũ dùng activate với expected-current. Card cùng ID/version phải giữ nguyên nội dung và điều kiện; muốn sửa phải tăng version và có manifest duyệt mới. Hạn thẻ/nguồn/bộ được kiểm riêng, không kéo dài hồ sơ.

Hash SHA-256 trên JSON chuẩn hóa UTF-8, thứ tự khóa ổn định, thời gian UTC; ba hash thành phần thẻ/câu hỏi/chỉ mục đi cùng hash manifest. Chỉ mục manual-v1 là danh mục alias có kiểu, không phải vector index. Ca dương/âm kiểm điều kiện mã; không đo chất lượng nhận biết dữ liệu thật. Nguồn chỉ được đọc từ manifest thủ công, không tự mở host/URL hoặc gửi trích đoạn tới nhà cung cấp.

Giới hạn manifest 250 KB, 50 nguồn, 100 thẻ và 11 câu hỏi; chuỗi có giới hạn. Alias là gợi ý HINT, không tạo fact hoặc MATCH. MATCH chỉ khi các mã căn cứ của snapshot thỏa required_codes, không vướng excluded_codes và action đúng bộ luật. Không dùng điểm P1 để chọn hoặc sửa hướng dẫn.

## Database m09

Thêm `manual_release_manifests` chứa payload đã chuẩn hóa, publisher, tổ chức, format, thời điểm và hạn; `manual_release_heads` giữ pointer/version theo (org,environment,locale), FK ghép bảo đảm head thuộc tổ chức. Các bảng nguồn/thẻ/câu hỏi/release/test có sẵn được sử dụng lại. App chỉ SELECT hai bảng mới. Dữ liệu này không chứa hội thoại hoặc lời người dùng nhập.

ID nguồn và thẻ lưu với namespace tổ chức; UI dùng ID trong manifest như S01/K05. Question bank và index version gắn hash manifest. Dùng advisory lock cho install/head, khóa pointer, so expected-current và kiểm lại nguồn ngay trước đổi pointer. Thu hồi qua cùng khóa head; thay quyền nguồn trực tiếp phải đợi khóa nguồn hoặc được phát hiện ở lần kiểm lại. Thành phần và pointer commit cùng nhau; lỗi không để lại release dở. Có outbox tham chiếu khi đổi head.

Admission ưu tiên pointer thủ công của tổ chức, sau đó giữ đường pin cũ tương thích. Phiên đã tạo không đọc pointer mới. Mất bảng phụ hoặc reader không xác minh được hash chuyển sang mẫu cơ bản; không ước lượng nội dung đã mất. Không tự nạp hoặc kích hoạt manifest trong database phát triển khi nâng schema.

## Bộ đọc và thu hồi

Mỗi lần phục vụ đọc lại bản ghim, hash thành phần, nguồn APPROVED, quyền/hạn, privacy_state, thẻ và CARD/SOURCE/RELEASE revocation. Bộ đọc chưa hỗ trợ phiên bản khác dùng dự phòng an toàn. R1/R2 giữ riêng câu hỏi và thẻ; không đổi snapshot lịch sử hoặc P1. Nội dung đã bị thu hồi không xuất hiện trong giải thích, API nguồn hướng dẫn hoặc câu hỏi phụ thuộc, kể cả quay lui pointer.

Câu hỏi đã phát từ thẻ bị thu hồi bị giấu khi đọc và đóng ở lệnh kế tiếp, không tăng ngân sách ba câu. Gửi câu trả lời cũ bị chặn. Dữ kiện FIRST do người dùng tự xác nhận vẫn là dữ kiện độc lập và được giữ. Bản chiếu chuyên viên cũng đọc lại quyền nguồn trước hiện prompt. Snapshot giữ tham chiếu cũ để đối soát, không phát lại văn bản của thẻ hết hiệu lực.

## API và frontend

| GET | Quyền | Phản hồi |
|---|---|---|
| `/api/v1/deepfake/assessments/{request_id}/knowledge` | Chủ USER còn hạn | Bản ghim, label, trạng thái AVAILABLE/PARTIAL/FALLBACK, lý do, matched_card nullable và alias còn dùng được |
| `/api/v1/admin/knowledge/manual/releases` | STAFF operator/editor/reviewer/publisher | Tối đa 100 bộ của tổ chức, pointer hiện hành, hạn, số thẻ/câu hỏi đang dùng được và truncated |

Đường gốc yêu cầu bearer đúng realm. Alias `/web` dùng cookie cùng nguồn và từ chối Authorization; GET không yêu cầu CSRF. Không nhận org_id/role từ query. Đọc kiểm lại vai trò, phiên và chủ; ngoài quyền hoặc hồ sơ đã xóa/hết hạn trả 404. Lỗi dùng Error, no-store. Hai đường mới dùng schema Manual*, giữ nguyên mọi component và đường gốc ENG03; không coi API publish đầy đủ đã bật.

Frontend hiển thị nguồn hướng dẫn và thẻ khớp ở kết quả đã chốt; danh sách bộ trong Vận hành → Bộ hướng dẫn dùng máy chủ. Bộ xác minh và danh sách cập nhật 15 giây/khi trở lại, bỏ phản hồi cũ và xóa dữ liệu khi mất phiên. Thu hồi phía server có hiệu lực ở lần đọc kế tiếp; UI đang mở được đồng bộ ở lần cập nhật kế tiếp. Không thể lấy lại nội dung người xem đã đọc. Không lưu dữ liệu nguồn riêng hoặc bí mật trong localStorage.

## Bước phát triển tiếp theo

Giữ reader manual-v1 và quy tắc mẫu số/phiên bản khi bổ sung adapter mới. Thêm định dạng bằng reader riêng; không nới điều kiện để bundle lạ chạy. Khi mở US1/US2, dùng cùng transaction/CAS/namespace/kiểm nguồn, nhưng cần hợp đồng riêng cho vòng duyệt, kiểm riêng tư, thay đổi version và index build. Giám sát 008 đọc KB match từ snapshot; không thay nguồn số đo. Tải quy mô lớn, cursor cho danh sách bộ và bằng chứng trên nguồn thật chưa nghiệm thu ở lượt này.
