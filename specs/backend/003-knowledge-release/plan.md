# Kế hoạch · Duyệt nguồn, xuất bản và thu hồi tri thức

**19/12/2026 · US1–US2** · [Quy trình quản trị đã triển khai](workflow.md), nhánh `feature/knowledge-management-workflow`; nguồn → scan → biên tập/riêng tư/test/duyệt → build/publish → revoke/rollback, frontend HTTPS và m10. [Bằng chứng](../../../reports/knowledge-management-workflow.md). Nguồn tổng hợp, adapter thật chưa cấu hình; không triển khai agent/training.

## Đầu vào và ranh giới

Dùng pin mặc định từ 009 và bộ ca kiểm thử của [backend/002](../002-verification-policy/tasks.md). Không cần agent hoặc dịch vụ bên thứ ba để kiểm duyệt nguồn thủ công. Đối chiếu 12 Knowledge Update, 03 Protocol, Workbench ca 14. Rollback về bản chứa thẻ đã thu hồi vẫn phải chặn thẻ; quét lặp chỉ tăng bộ đếm trùng.

## US3 · Làm trước

Dùng bộ mặc định có phiên bản và manifest duyệt thủ công. Kiểm nguồn và thu hồi ở mỗi lần đọc, cả thẻ, alias và câu phụ thuộc. Chạy ca 01/03/10/14 với gói dựng trước khi nối bộ mới vào 002. Nếu reader chỉ hỗ trợ default-v1, giữ bộ mặc định đến khi kiểm được cả hai bản.

## US1–US2 · Quy trình đã mở theo yêu cầu T001–T006

### 1. Trong backend/ thực hiện đăng ký nguồn, scan, poll scan và proposals; lưu quyền dùng, hash và dấu vết trùng.

Kiểm tra trước khi tiếp tục: Quét S03 hai lần có một đề xuất; nguồn S04 thiếu quyền không vào hàng xuất bản.

### 2. Tạo test, review và feedback/review theo vai trò; ghi ca khẳng định, phủ định và expected_version.

Kiểm tra trước khi tiếp tục: K05 qua cả ca dương/âm mới đủ điều kiện duyệt; quyền editor không thể tự phát hành.

### 3. Triển khai publish/releases/revoke/rollback và UI quản trị tương ứng; ghim release theo lần kiểm tra.

Kiểm tra trước khi tiếp tục: Với ca 14, hồ sơ cũ hiện R1, kiểm tra mới dùng R2 và P1 giữ 0,62 trong demo; thu hồi K05 chặn truy xuất ở cả hai bản.

## Tách ghim phiên bản và thu hồi khẩn

Snapshot của phiên trỏ một release_id và question_bank_version. Publish xác nhận manifest đã dựng và đổi con trỏ active trong cùng giao dịch. Khi truy xuất, áp dụng danh sách thu hồi cả với release cũ. Rollback chỉ đổi bản active; recheck tạo assessment mới với bản mới và ngân sách riêng.

Đối chiếu A09–A14, UI02–UI04, DL07 trong [ma trận nghiệm thu ENG03](../../../tests/README.md).

## Bàn giao

Nguồn, đề xuất, báo cáo kiểm thử, manifest bản phát hành và danh sách thu hồi. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.

## Tích hợp US2 với nền lưu trữ

- Luồng quét giữ checkpoint sau lưu document. Dedupe bằng nguồn, external_id và revision_hash. Kiểm fingerprint gần trùng riêng. Không tự mở URL do clip hay chat cung cấp. Thiếu quyền chỉ giữ tham chiếu tối thiểu hoặc từ chối.
- PENDING_PRIVACY → DRAFT → APPROVED → PUBLISHED. REJECTED khi không qua duyệt. Sửa nội dung phải kiểm riêng tư và test lại trên version mới. Khóa test_ref với hash nội dung và bản đang duyệt. Không phục vụ APPROVED trước publish.
- Dựng manifest và chỉ mục ngoài giao dịch. Khóa pointer, so expected_current, quyền và hạn nguồn, kết quả test, hash rồi đổi cả bộ. Sai một điều kiện giữ nguyên bản đang chạy. Lọc CARD/SOURCE/RELEASE bị thu hồi trước tra, trước trả và khi xem lịch sử. HINT không là MATCH. Mất dịch vụ tra cứu thì dùng mẫu an toàn.

Áp dụng [mô hình chung](../009-backend-foundation/data-model.md), [giới hạn quyền](../009-backend-foundation/lifecycle.md) và [hợp đồng HTTP](../009-backend-foundation/contracts/http.md). Nghiệm thu độc lập tại `backend/tests/test_release_integrity.py` với A09–14, UI02–04, DB06, CT06. Ghi riêng phần chưa thể chạy.
