# frontend/001 · Giao diện Vệt — từ một đoạn clip đến hành động tiếp theo

**17/12/2026 · Bổ sung FR01–07** · [Tài khoản, giám sát và rà soát hai giao diện](accounts-monitoring.md). T009–T011 và T025–T027 còn mở cho dịch vụ, quyền thật và kiểm thử ngoài trình duyệt tự động.

**17/12/2026 · US5** · [Bản mẫu theo Workbench](admin-evidence.md). T021–T024 dùng chung Knowledge.tsx, Admin.tsx, Models.tsx và shared/context.ts. Đã thử luồng cục bộ, các mục tích hợp quyền và dịch vụ vẫn mở.

**Cập nhật US3–US4** · [Video và chat Vee](context-chat.md) thay thứ tự công bố kết quả trước hội thoại trong bản mẫu. Giữ nhắc an toàn tức thời khi xin OTP. Chưa nghiệm thu dịch vụ thật.

17/12/2026 · Nhánh `001-frontend-experience` · Đề xuất giao diện tiếng Việt. [Thiết kế](ui.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Kiểm thử](quickstart.md)

Người nhận video cần biết “Tôi nên làm gì trước khi làm theo lời nhắn?” và có thể tự kiểm tra căn cứ. Người quản trị cần biết hướng dẫn nào được phép phát hành. Hai không gian tách riêng. P1 chỉ đo dấu hiệu chỉnh sửa kỹ thuật, không xác minh danh tính hay ý định.

Bản mẫu 17/12/2026 theo [18 HAX](../../../reports/hax.md) tách US1 và SC01 sang trang quản trị thử nghiệm. Người xem dùng sáu tình huống mẫu, xem trước video cục bộ và chỉ nhận hướng dẫn bằng lời. US2 và quyền quản trị thật chờ dịch vụ.

## Tình huống và nghiệm thu độc lập

| Mã và ưu tiên | Bối cảnh và thao tác | Điều quan sát được |
|---|---|---|
| US1 · P1 | Khi chưa có dịch vụ, mở báo cáo mẫu, chọn video tương ứng rồi mở báo cáo hỏng | Thấy 5 giây, phiên bản, trạng thái chưa hiệu chuẩn. Lỗi mới xóa kết quả cũ. Tệp ở nguyên trên máy. |
| US2 · P1 | Người dùng chọn clip, đồng ý gửi, theo dõi rồi hủy một lần chạy | Biết giới hạn và thời hạn lưu trước khi gửi. Có thể đọc cảnh báo sớm. Không thấy lại hồ sơ đã xóa khi phản hồi cũ tới. |
| US3 · P1 | Mở ca người thân nhờ chuyển tiền, tìm lý do và chọn đoạn | Đọc hành động trước, quay đúng đoạn nếu có video khớp. Phân biệt điều nghe được với điều tự khai. |
| US4 · P2 | Xác nhận rồi rút dữ kiện bị thúc ép, chốt, mở lại từ lịch sử và phản hồi | Xem được thay đổi và lý do. Điểm kỹ thuật giữ nguyên. Biên nhận thuộc đúng hồ sơ. |
| US5 · P3 | Các vai lần lượt quét nguồn, duyệt, phát hành, thu hồi và kiểm tra dấu vết | Hồ sơ cũ giữ phiên bản, thẻ bị rút không được dùng lại. Người thiếu quyền bị từ chối. |

### Trường hợp biên

Ca 02 công khai dùng AI vẫn có thể không khớp yêu cầu nguy hiểm. Ca 03 có thể xin mã dù clip thật. Nếu chỉ có văn bản, để trống P1. Khi mất tiếng hoặc hình, nêu kênh còn dùng được. Nếu cả hai thiếu, vẫn cho đọc lý do và bổ sung ngữ cảnh. Khi hai cửa sổ cùng sửa, giữ nháp riêng và yêu cầu xác nhận sau khi tải bản mới.

## Yêu cầu chức năng

| Mã | Hành vi bắt buộc | Kiểm |
|---|---|---|
| FR01 | Phân biệt Mở trên máy, Tình huống mẫu và Gửi phân tích. Ghi nhãn mẫu xuyên suốt. Không tự gửi tệp đã mở. | SC01 |
| FR02 | Cho xem trước, đổi tệp, đọc mục đích và thời gian xóa, đồng ý rồi mới gửi. Phân biệt chờ, đang chạy, lỗi, hủy và xong. | SC02 |
| FR03 | Đặt hành động, lý do và căn cứ trước chi tiết điểm. Hiện trạng thái thiếu, lý do từ chối đánh giá và nguồn từng đoạn. Chặn ghép sai video. | SC03 |
| FR04 | Tách đề xuất và xác nhận. Cho sửa, chưa rõ, bỏ qua, thu hồi và dừng hỏi. Tối đa ba câu chủ động. Không hỏi giá trị mã bí mật. | SC04 |
| FR05 | Cho xem thay đổi, chọn diễn giải và chia sẻ mã trước khi chốt, tiếp tục, xuất bản rút gọn, xóa và xem trước phản hồi. | SC04 |
| FR06 | Tách quyền biên tập, duyệt, phát hành và vận hành. Hiện phạm vi tác động trước khi đổi bản, thu hồi hoặc quay lui. | SC05 |
| FR07 | Mọi thao tác chính dùng được với bàn phím, nhãn chữ, trình đọc màn hình và giảm chuyển động. | SC06 |

### Đối tượng chính

Hồ sơ liên kết video, kết quả kỹ thuật và các căn cứ. Phiên xác minh gắn với một hồ sơ, ghi dữ kiện và từng lần đổi hướng dẫn. Bản tri thức và gói mô hình được theo dõi riêng.

## Tiêu chí thành công

- SC01 · Đúng toàn bộ ca tệp hợp lệ, lỗi, quá cỡ và sai video. Không có lượt gửi dữ liệu cục bộ.
- SC02 · Một lần bấm kép tạo tối đa một lượt gửi. Không có phản hồi trễ nào làm đổi hồ sơ đang xem.
- SC03 · Chọn đúng tất cả đoạn có mốc hợp lệ. Mục tiêu thử nghiệm đề xuất là ít nhất 4/5 người tìm thấy lý do trong 15 giây và giải thích đúng vì sao điểm thấp chưa bảo đảm an toàn.
- SC04 · Ca 01 đổi hướng dẫn hai lần, giữ P1 ở 0,79. Chốt lặp không nhân lượt. Không lộ lời nhập trong bản xuất.
- SC05 · Ca 10 và 14 phân biệt bản cũ và mới. Không có thao tác vượt quyền hay tái dùng thẻ đã rút.
- SC06 · Hoàn thành luồng chính ở 360, 768 và 1440 px, không cuộn ngang toàn trang, không cần chuột hay hiệu ứng.

## Giả định và phạm vi

Bổ sung cho [nền tảng và các mốc tích hợp](../../README.md), có thể dựng bằng mẫu trong lúc chờ mô hình. Không thay ngưỡng nghiên cứu, luật quyết định hay quyền dịch vụ. Chỉ mở tính năng trực tuyến khi có dịch vụ tương ứng. Chỉ tiêu trải nghiệm trên là đề xuất để đo, chưa có kết quả khảo sát.
