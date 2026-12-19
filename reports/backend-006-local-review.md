# Backend/006 · Review tìm kiếm, phân trang và xuất hồ sơ trong Codex

20/12/2026 · **TESTED_SYNTHETIC · Chờ review**. Nhánh `fix/backend-006-local-search-review`, từ `feature/backend-006-case-search-export` tại `8598cde`. Worktree `C:/Users/Acer/.codex/worktrees/backend-006-local-search-review/VetraDeepfake`.

## Phạm vi và môi trường

Đã tương tác trực tiếp qua trình duyệt tích hợp Codex (iab), không mở hoặc điều khiển Chrome cá nhân. URL review là https://localhost:5191/staff/#van-hanh qua API loopback8463, chứng chỉ sẵn có. Khác với lần trước chỉ gửi open_in_codex và smoke headless, lượt này quan sát DOM/ảnh và bấm các điều khiển ngay trong tab Codex, tải JSON thật.

Dữ liệu thử có 43 ca trong schema UUID riêng của vetra_test, gồm hai ca cùng clip 01, một ca thiếu điểm kỹ thuật 08 và 40 ca timeout dựng để kiểm trạng thái/bộ lọc. Không dùng hồ sơ hoặc tài khoản thực. Chỉ xóa hai ca tự tạo trong fixture đầu để kiểm đồng bộ; fixture đầu được dọn khi khởi động lại API, fixture cuối giữ cho review. Không sửa public data, không nâng migration, agent/training hoặc CA. Schema public vẫn m12/72 bảng.

## Lỗi đã tái hiện và sửa

1. **Chi tiết biến mất làm mất cả danh sách.** Khi đang mở ca 01, xóa đúng ca thử rồi chờ cập nhật định kỳ: giao diện đóng chi tiết nhưng báo Không có kết quả dù còn một ca khớp. Nguyên nhân Promise.all làm lỗi 404 của chi tiết hủy kết quả danh sách hợp lệ. Chỉ xử lý 404 của nhánh đọc chi tiết thành đóng ca; giữ các lỗi 401/403/503 và lỗi danh sách theo luồng chặn cũ. Kiểm lại thấy thông báo ca không còn khả dụng, modal đóng và ca còn lại vẫn hiển thị.
2. **Giới hạn tìm bị chạm quá sớm.** Đổi/tắt bộ lọc trong một phiên review chạm 12 snapshot, bị 429 và phải đợi225 giây. Tăng số tập nhỏ lên32 nhưng giới hạn tổng120.000 thành viên/operator, giữ nguyên mức lưu tối đa cũ12×10.000, TTL10 phút và tối đa10.000 ca/tập. Advisory lock bảo vệ cả hai ngân sách; quá giới hạn rollback và Retry-After tính khi đủ tập cũ hết hạn. Đã tìm13 lượt liên tiếp trong Codex không bị chặn, sau đó chủ động lấp đầy quota của riêng fixture để xác nhận vẫn429.
3. **Thử lại sai bộ lọc và báo rỗng sai.** Khi tìm bị429, Làm mới dùng bộ lọc thành công trước đó: ô mã vẫn chứa mã không tồn tại nhưng có20 kết quả. Ghi nhận ý định tìm ngay khi gửi, để thử lại đúng bộ lọc; lỗi tải hiện Chưa thể tải danh sách thay vì Không có kết quả. Kiểm lại sau giải phóng quota: giữ đúng mã đã nhập,0 hàng, không có lỗi; Xóa lọc trả về danh sách bình thường.

## Bằng chứng tương tác Codex

| Luồng | Kết quả quan sát |
|---|---|
| Phân trang | 20+20+3,43 mã khác nhau; trang3 tắt Trang sau. Quay lại trang2 khôi phục đúng thứ tự. |
| Chi tiết/Escape | Mở từ trang2, thiếu P1 hiện lý do; Escape giữ trang2. |
| Tìm mã | Tiền tố mã hồ sơ viết hoa tìm đúng1 ca, về trang1. Mã người dùng viết hoa tìm đúng chủ và mở đúng ca. |
| Bộ lọc kết hợp | Tình huống01 trả2 ca trước khi xóa thử; trạng tháiCOMPLETED + thời gian từ00:00 trả đúng các ca trong ngày. |
| Lần mở/lần chốt | Chủ có1 ca/1 lần chốt đếm riêng; AI Trace của ca còn lại có hai lần chốt ở revision2 và3, P1=0,79 giữ nguyên. |
| Xuất thật | File JSON tải qua Codex ở ổD; bản revision3 có đúng chín trường/P1=0,79, bản08 giữ p1=null. Không có marker tên/tệp/URL riêng. Không đưa file/credential fixture vào Git. |
| Quyền nội dung | Video/Âm thanh/Hội thoại đều bị khóa với operator. |
| Xóa đang mở | Tái hiện lỗi, sửa rồi xóa ca thử thứ hai: modal đóng, báo đã cập nhật và còn1 ca đúng bộ lọc. |
| Tìm liên tiếp/quota |13 lượt hợp lệ không có kết quả đều báo đúng, không có alert. Cố tình chạm trần thì429 và trạng thái chưa thể tải, không báo rỗng thành công. |
| Cursor hết hạn | Tự động bỏ hàng cũ, báo hết hạn; Làm mới lấy trang1 hợp lệ. |
| Mất vai trò | Rút grant của riêng operator fixture khi đang mở ca: trở về đăng nhập,0 dialog/0 hàng. Đã cấp grant mới cho chính fixture để tiếp tục review. |

## Kiểm thử và giới hạn

- Backend/hợp đồng liên quan: **21/21 đạt trong106,92 giây**, gồm phân trang, xóa/thu hồi, bộ lọc, quota mới, rollback ngân sách, đọc cursor cũ khi không được mở tập mới và các hợp đồng API.
- Bổ sung kiểm cạnh tranh theo cả số tập và ngân sách thành viên: **2/2 đạt trong8,94 giây**. Ca giới hạn số tập có chạy trùng với lượt21; không cộng thành23 ca riêng biệt.
- Frontend typecheck/build đạt sau thay đổi cuối. Ruff, Prettier, git diff --check và checksum42 tệp tham chiếu được kiểm khi bàn giao.
- Kiểm UI dùng chính Codex tại kích thước khung hiện hành, không thay viewport hoặc chạy Chrome cá nhân. Không chạy lại toàn bộ187 ca vì thay đổi chỉ ở điều phối giao diện và ngân sách snapshot; báo cáo lượt rộng cũ nằm ở backend-006-pagination.md.
- Đây là kiểm chức năng trên dữ liệu tổng hợp, không phải nghiệm thu tải, mô hình hoặc suy luận thật. Chưa merge develop/main.

Tái lập phần tự động từ gốc bằng venv có sẵn: `python -m pytest backend/tests/test_case_pagination.py backend/tests/test_case_investigation.py tests/contracts -q` (bản cuối có22 ca do tham số hóa thêm ngân sách cạnh tranh), rồi `npm --prefix frontend run build`. Không chạy nhiều lượt DDL test song song. Review UI tiếp bằng tab Codex5191; thay đổi dữ liệu phục vụ ca phủ định chỉ nhắm schema fixture được ghi trong artifacts, không dùng public.

Preview cuối từ cây này: frontend5191 (exec70254/PID4996), API8463 (exec96855/PID25364). Kiểm listener/cmdline hiện tại trước thao tác dừng; không dùng PID ghi ở đây nếu đã đổi. Hai profile cũ5190/8462 và5180/8452 giữ nguyên. Fixture chỉ nằm trong vetra_test; helper/khóa TOTP lưu tại artifacts/backend-006-review ngoài Git. Khi dừng helper bình thường, generator dọn schema; nếu tiến trình bị ngắt cưỡng bức, chỉ dọn đúng schema đã ghi trong private-fixture.json, không chạm public hoặc schema khác.
