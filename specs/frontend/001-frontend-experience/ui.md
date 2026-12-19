# Vệt · Hướng dẫn dựng màn hình

**17/12/2026 · Bổ sung FR01–07** · [Tài khoản, giám sát và rà soát hai giao diện](accounts-monitoring.md). T009–T011 và T025–T027 còn mở cho dịch vụ, quyền thật và kiểm thử ngoài trình duyệt tự động.

**Cập nhật 17/12/2026 · UI01–08** · [Tổng quan và bằng chứng](admin-evidence.md). Trên mẫu, Vee liên kết đoạn trích với video, giải thích mục đích câu hỏi, cho bỏ qua hoặc từ chối gợi ý. Chỉ công bố sau khi chốt, tách nguy cơ làm theo yêu cầu khỏi dấu hiệu giả mạo. Tùy chọn diễn giải và kèm mã ca trong bản tải mặc định tắt. Bản rút gọn dùng văn bản cục bộ, không chia sẻ mã với máy chủ. Video riêng chỉ xem trước, cho đổi tệp. Lịch sử mở thêm từng 8 hồ sơ.

**17/12/2026 · US5** · [Bản mẫu theo Workbench](admin-evidence.md). T021–T024 dùng chung Knowledge.tsx, Admin.tsx, Models.tsx và shared/context.ts. Đã thử luồng cục bộ, các mục tích hợp quyền và dịch vụ vẫn mở.

**Cập nhật US3–US4** · [Video và chat Vee](context-chat.md) thay thứ tự công bố kết quả trước hội thoại trong bản mẫu. Giữ nhắc an toàn tức thời khi xin OTP. Chưa nghiệm thu dịch vụ thật.

[Phạm vi](spec.md) · [Dữ liệu](data-model.md) · [Tham chiếu](research.md)

## Điều chỉnh theo [18 HAX](../../../reports/hax.md) · 17/12/2026

Bản mẫu hiện tại ưu tiên quy ước sau khi khác với bố cục dự kiến bên dưới. Trang người dùng chỉ xem trước video tại máy, mở mẫu, xem lý do, sửa dữ kiện, phản hồi và quản lý phiên. Tín hiệu kỹ thuật được diễn đạt bằng lời. Tách bộ nhập JSON, SHA-256, Grad-CAM, P1 và xuất JSON sang trang quản trị mô phỏng #admin chỉ có trên máy chủ phát triển. Chưa kết nối dịch vụ hoặc phân quyền thật. Không hiển thị nút gửi khi chưa thể phân tích.

## 01 · Bắt đầu

Trên nền giấy sáng, đặt chữ Vệt và biểu tượng hai vệt sóng ngắn bên trái. Thanh điều hướng gồm Kiểm tra, Tình huống mẫu và Lịch sử. Chỉ hiện lối sang quản trị nếu có quyền. Nội dung chính rộng tối đa 1200 px, lưới 12 cột, khe 24 px.

| Trái · 5 cột | Phải · 7 cột |
|---|---|
| **Trước khi làm theo lời nhắn** | **Mở trên máy** / Gửi phân tích |
| Xem đoạn đáng chú ý và tìm cách xác minh người gửi. | Chọn báo cáo JSON · Tối đa 16 MiB |
| Thử tình huống người thân nhờ chuyển tiền → | Tệp được đọc trên thiết bị của bạn. |

Trong bản đầu, chọn cục bộ mặc định. Minh họa hai hàng dấu thời gian hình và tiếng dưới lời dẫn, ghi “Minh họa”. Không dùng clip cá nhân làm nền. Chuyển chế độ sẽ xóa lựa chọn tệp, dừng phát và đặt lại đồng ý. Chỉ một nút chính trên mỗi biểu mẫu. Vùng kéo thả luôn có nút chọn tệp.

Khi gửi, thay khối phải bằng ô video, giới hạn MP4/MOV/WebM · 30 MiB · 30 giây, mục đích, thời hạn xóa đã xác nhận, ô đồng ý mặc định bỏ trống và nút “Gửi phân tích”. Sau chọn, hiện tên rút gọn, dung lượng, thời lượng, xem trước, đổi tệp. Lỗi ngay dưới trường và focus về lỗi đầu. Thiếu dịch vụ hoặc chính sách lưu thì giải thích và dẫn về Mở trên máy.

## 02 · Tác vụ và kết quả

Đang xử lý dùng cùng bố cục với kết quả. Giữ vị trí trình phát. Hiện trạng thái thực từng kênh khi có, dòng “Đang chờ kết quả” khi chưa có, nút hủy nêu rõ phạm vi xóa. Không chạy phần trăm giả. Cảnh báo nội dung có thể đến trước điểm. Không giành focus khi cập nhật.

**Ca 01 · minh họa sau khi xác nhận bị thúc ép**

```text
Vệt    Kiểm tra    Tình huống mẫu    Lịch sử           MÔ PHỎNG
───────────────────────────────────────────────────────────────
Tạm dừng chuyển tiền                         [Xem lý do]
Gọi lại qua số đã lưu trước khi tiếp tục.    [Bổ sung thông tin]
───────────────────────────────────────────────────────────────
7 cột                                      5 cột
┌──────────────────────────────────┐       Vì sao?
│                                  │       01  Lời nhờ chuyển tiền
│      Khung phát · nhấn để xem    │           00:06–00:12 · Lời nói
│                                  │       02  Có giục chuyển ngay
└──────────────────────────────────┘           Bạn xác nhận · Thu hồi
▶  00:06   ━━━●━━━━━━━━━━━                 [Xem thay đổi]
Hình   ────────▰───────────
Tiếng  ──────▰▰▰▰──────────                ▸ Chi tiết kỹ thuật
[Danh sách đoạn] [Vùng chú ý]                P1 0,79 · Cao
───────────────────────────────────────────────────────────────
[Phản hồi]     [Xem trước báo cáo]                 [Xóa hồ sơ]
```

Sơ đồ mô tả vị trí, chỉ dựng thanh phát và mốc tương tác khi có media đối chiếu được. Ca mẫu thiếu video dùng khung câu dẫn tĩnh. Không gắn mốc 6–12 giây vào probe dài 5 giây.

- **Xem lý do** chuyển focus tới căn cứ đầu. Chọn bằng Enter hoặc chạm để đồng bộ con trỏ, dòng đang chọn và mô tả. Không tự phát. Có danh sách chữ tương đương, bộ lọc Tất cả / Hình / Tiếng / Nội dung. Tự khai đứng riêng.
- **Chi tiết kỹ thuật** mở tại chỗ. Hiện kênh, chất lượng, phiên bản, giới hạn và lớp đích khi có. Vùng chú ý mặc định tắt. Thiếu dữ liệu ghi lý do. Tránh diễn đạt bản đồ nhiệt như vị trí chắc chắn bị sửa.
- **Mở JSON** chỉ hiện những trường đã đọc được. Nếu chưa có quyết định, tiêu đề là “Báo cáo kỹ thuật”, không sinh cảnh báo hay lời thoại.
- **Gợi ý nhãn hành động** PAUSE → Tạm dừng, VERIFY → Xác minh thêm, INSUFFICIENT → Chưa đủ thông tin, NO_MATCH → Chưa khớp tình huống đã biết. Luôn dùng lý do từ hồ sơ. Không gắn nhãn “An toàn”.

## 03 · Bổ sung và báo cáo

Mở ngay dưới lý do, giữ đường quay lại đoạn đang xem. Mỗi lần một câu, Có / Không / Chưa rõ, Bỏ qua và Dừng hỏi. Ô văn bản nhắc “Đừng nhập mật khẩu hoặc mã xác thực”. Sau khi gửi, hiển thị “Bạn muốn xác nhận điều này?” kèm Sửa, Xác nhận, Từ chối. Dữ kiện đã nhận có Thu hồi. Nhật ký ghi hướng dẫn cũ → mới và nguyên nhân. Không tự xác nhận khi đóng bảng.

Trước khi chốt, hiển thị riêng hai tùy chọn diễn giải và chia sẻ mã, mặc định tắt. Báo cáo cho xem trước nội dung xuất. Phản hồi có đối tượng, lý do, xem trước, gửi và biên nhận. Lỗi mạng giữ lựa chọn. Xóa cần xác nhận đúng mục, nêu tệp đã tải vẫn còn.

## 04 · Hai danh sách và quản trị

- **Tình huống mẫu** dùng thẻ 3/2/1 cột, bộ lọc theo chủ đề, số kết quả và Xóa lọc. Mỗi thẻ có mã, nhãn Mô phỏng, câu hỏi ngắn và Mở ca. Quay lại giữ bộ lọc, vị trí và focus. Kiểm tra mới tạo hồ sơ riêng.
- **Lịch sử** dùng ngày, trạng thái, kênh và hành động Tiếp tục / Xóa. Tải thêm giữ vị trí. Trống có nút Kiểm tra đầu tiên. Tách mẫu và hồ sơ thật. Mục đã xóa không xuất hiện khi quay lại.
- **Quản trị** có thanh bên theo quyền. Nguồn → lần quét → đề xuất → kiểm thử → duyệt → phát hành. Danh sách bên trái, chi tiết bên phải hiện quyền sử dụng, bằng chứng trùng, kết quả dương/âm, phiên bản và lý do chặn. Phản hồi trong hàng duyệt riêng. Xác nhận phát hành, thu hồi và quay lui ghi bản hiện hành, đích, tác động và lý do.
- **Vận hành** tách Gói mô hình và Theo dõi. Hiện mốc cập nhật, số đếm, cờ thiếu dữ liệu và tra cứu trace theo mã. Không tự chọn bản tốt nhất. Khi quyền thay đổi, đóng chi tiết cũ và làm mới điều hướng.

## 05 · Quy chuẩn trình bày đề xuất

| Thành phần | Giá trị và cách dùng |
|---|---|
| Nền và chữ | Nền #F5F7F6, mặt thẻ #FFFFFF, chữ #142622, chữ phụ #475B56. Trình phát #101D1B. |
| Hành động | Nút chính #075D50 chữ trắng. Tạm dừng #922F20 trên #FFF1EB. Chưa rõ #714600 trên #FFF5D9. Mọi trạng thái có chữ và biểu tượng. |
| Chữ | system-ui có dấu Việt, tiêu đề đầu 48/56 px, màn nhỏ 32/40, mục 24/32, nội dung 16/24, nhãn 14/20. Số thời gian dùng tabular-nums. |
| Hình học | Bước 4/8/12/16/24/32/48 px, bo thẻ 16 px, nút 10 px, đích chạm ít nhất 44×44 px. Viền focus 3 px #165DCC cách 3 px. |
| Chuyển động | Hover 120 ms, mở chi tiết 180 ms ease-out, dịch tối đa 4 px. Chỉ nhấn viền vùng thả khi kéo vào. Không đếm chạy P1, không tự cuộn. Giảm chuyển động thì đổi tức thì. |

Từ 1024 px dùng hai cột. 768–1023 px xếp dọc, lưới danh sách hai cột, lề 24 px. Dưới 768 px lề 16 px, một cột, menu thu gọn. Thứ tự đọc trên điện thoại là hành động → lý do và lối tắt bổ sung → video → các đoạn → kỹ thuật → báo cáo. Quản trị mở chi tiết thành trang có nút quay lại. Mã dài xuống dòng. Đảm bảo tương phản chữ thường ≥4,5:1, thành phần điều khiển ≥3:1. Hộp thoại giữ focus, Escape đóng và trả focus. Thông báo thay đổi trạng thái qua vùng live, bỏ qua lần poll không đổi.
