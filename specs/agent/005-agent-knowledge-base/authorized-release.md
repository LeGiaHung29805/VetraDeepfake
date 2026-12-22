# 005 · Phát hành nhóm thẻ có quyền trên Vee V2

Chủ dự án duyệt phần phát hành trong [phiếu mở rộng Vee V2](https://github.com/LeGiaHung29805/VetraDeepfake/blob/docs/agent-vee-next-review/specs/agent/review-next.md). Với preview localhost, dùng [chế độ TEST_R8](sample-integration.md) để kiểm tình huống Vetra tự viết và link gốc. Nhóm đầu tiên của quy trình phát hành gồm K35 và K39 của [R8](release-r8.md). Hai thẻ dùng cùng chủ đề để kiểm trước và sau khi người dùng thực hiện thao tác.

| Thẻ | Tình huống đủ điều kiện | Nguồn cần đủ quyền |
|---|---|---|
| K35 v1 | Q15 xác nhận yêu cầu chia sẻ màn hình. Giữ điều kiện ứng dụng trên cùng thao tác. Xung đột, đã chia sẻ hoặc đã kiểm xong chặn thẻ. | D02, US06, D03 |
| K39 v1 | Q11 ghi nhận đã chia sẻ màn hình theo cùng yêu cầu và có dữ kiện ứng dụng. Xung đột hoặc sự cố đã đóng chặn thẻ. | D02, US02, US06 |

Vee chỉ lấy thẻ phù hợp với hành động đã chọn bởi chính sách ENG03 v4.4. Thẻ có thể hỗ trợ VERIFY hoặc PAUSE. Q15 Có trên fixture 01 giữ R08 VERIFY. Khi Q11 ghi nhận đã chia sẻ, Vee đổi lời hướng dẫn tham khảo từ K35 sang K39, giữ quyết định R08 và kết quả kỹ thuật đính kèm.

## Nhập và phê duyệt

Các vai trò xác thực bằng tài khoản nhân sự. Ba thao tác biên tập, xác nhận và kích hoạt dùng ba danh tính khác nhau trong cùng tổ chức. Đường dẫn bên dưới có tiền tố `/api/v1/admin/knowledge/vee` cho bearer. Cùng đường dẫn có tiền tố `/web` thêm vào cho cookie nhân sự, Origin và CSRF. Lệnh POST yêu cầu `Idempotency-Key`.

| Thao tác | Vai trò | Nội dung |
|---|---|---|
| `POST /stage` | `editor` | Gửi `environment` là `fixture` hoặc `research`, danh sách `cards` trong nhóm đầu và `source_rights` đủ mọi nguồn, mỗi nguồn một bản ghi. |
| `GET /releases/{release_id}` | `reviewer` | Đọc snapshot nội dung và biên nhận quyền đã ghim. Đối chiếu văn bản, nguồn, mục dẫn và phạm vi trước khi xác nhận. |
| `POST /review` | `reviewer` | Gửi `release_id`, `digest`, `review_ref` và `confirmed: true`. `review_ref` trỏ tới hồ sơ đã kiểm ngoài API. Mỗi release chỉ có một xác nhận. |
| `POST /activate` | `publisher` | Gửi `release_id`, `digest` và `expected_version` của đầu phát hành trong môi trường tương ứng. Dùng 0 cho lần đầu. |
| `POST /revoke` | `publisher` | Gửi `kind` là `CARD`, `SOURCE` hoặc `RELEASE`, `target` là mã tương ứng và `reason` là `SOURCE_WITHDRAWN`, `INCORRECT_CONTENT` hoặc `EXPIRED`. |

Mỗi mục `source_rights` gồm `source_id`, `version`, `receipt_ref`, `starts_at`, `expires_at` và ba cờ `display`, `research`, `provider` mặc định false. `receipt_ref` chỉ ghi mã tham chiếu. Nhân sự giữ bản chứng nhận bên ngoài payload và kiểm bằng chứng có thật, quyền áp dụng cho đúng tổ chức, môi trường, phiên bản và thời hạn. Hợp đồng hiển thị dùng cờ display. Hai cờ còn lại ghi phạm vi đã xác nhận cho mục đích nghiên cứu dữ liệu hoặc gửi nhà cung cấp theo quy trình riêng.

Migration m16 thêm bảng release, xác nhận, đầu phát hành và lịch sử kích hoạt. Version thẻ gắn với nội dung và bộ điều kiện từ R8. Release chứa snapshot bất biến của thẻ, mục dẫn, quyền và phiên bản nguồn. Kiểm digest ở các điểm duyệt, kích hoạt và đọc. Nhật ký thu hồi theo tổ chức dùng chung cơ chế audit với kho biên tập. ID quyền, chứng từ và thông tin nhân sự chỉ có trong phạm vi nhân sự được phân quyền.

## Hiển thị, thu hồi và quay lui

Áp dụng theo [runbook backend](../../../backend/RUNBOOK.md#agent-005--phát-hành-nhóm-thẻ-có-quyền). Phiên mới ghim release đang hoạt động của đúng tổ chức và môi trường, với ngôn ngữ vi. `fixture` cần khớp danh sách video mẫu. `research` áp dụng hồ sơ nghiên cứu đã được phân loại từ nghiệp vụ có sẵn. Trên đường đọc và đường lệnh, quyền chủ hồ sơ được xác thực trước. Phản hồi chỉ gồm nội dung thẻ, mã release và trích dẫn nguồn. Web kiểm lại trong lúc đang hiển thị thẻ.

Lệnh thu hồi có hiệu lực với lần đọc hoặc xử lý lệnh kế tiếp, kể cả phiên đã chốt, replay, và release cũ. Rút nguồn ẩn mọi thẻ phụ thuộc vào nguồn trong tổ chức, bất kể phiên bản quyền. Rút thẻ ẩn mã thẻ qua mọi release trong tổ chức. Rút release chỉ ẩn release đó. Khi thiếu quyền, quá hạn, môi trường sai hoặc kiểm dữ liệu phát hành thất bại, API trả lời hướng dẫn Vee cục bộ. Chỉ dẫn thu hồi áp dụng cho phản hồi sau thời điểm thu hồi, kể cả thẻ đang mở sẽ được gỡ khi giao diện kiểm lại.

Quay lui bằng cách kích hoạt lại release đã duyệt trước đó với version đầu phát hành mới nhất. Phiên mới dùng release được chọn. Phiên cũ giữ pin ban đầu và đọc trạng thái thu hồi hiện hành. Release có nguồn hoặc thẻ đã thu hồi, hoặc quyền hết hạn, bị chặn kích hoạt. Cờ phát hành mặc định tắt. Kho có quyền và kho mô phỏng dùng chế độ chạy riêng.

## Bộ kiểm nghiệm thu nhóm đầu

| Chỉ số | Mẫu số và ngưỡng |
|---|---|
| Hiển thị đúng thẻ | Q15 Có và Q11 Đã thực hiện đủ quyền, 2/2 chọn đúng K35/K39 với đủ trích dẫn. |
| Hiển thị sai quyền | Tất cả ca chưa duyệt, quyền hiển thị false, nguồn hết hạn, hồ sơ khác chủ, khác tổ chức hoặc Q15 Không. Mục tiêu 0 thẻ sai quyền trên toàn bộ các ca này. |
| Thu hồi trên bản ghim | Ba kiểu thu hồi thẻ, nguồn, release. Cả ba phải ẩn thẻ phụ thuộc khi đọc phiên đã chốt và replay. Ca thu hồi K35 kiểm riêng rằng K39 vẫn hiện khi nguồn K39 còn quyền. |
| Giữ quyết định và P1 | Cả ba cặp trước và sau thu hồi giữ nguyên quyết định, P1, trạng thái, số hỏi và đáp án. |
| Quay lui | Phiên mới chọn đúng release sau quay lui. Ca kích hoạt lại đã mất quyền phải bị từ chối. |
| Kiểm giao diện | Cả hai chế độ mô phỏng và có quyền. Kiểm Q15, chuyển K39, sửa về K35, chốt, tự ẩn thẻ khi thu hồi và giữ P1. |

Bộ kiểm dùng biên nhận `TEST-ONLY` trên schema thử. Nhóm K35 và K39 trong danh mục R8 hiện vẫn có trạng thái nháp, chờ chứng từ thật của D02, D03, US02, US06 và phê duyệt từ người phụ trách. Bộ kiểm này bổ sung bằng chứng kỹ thuật cho M005.
