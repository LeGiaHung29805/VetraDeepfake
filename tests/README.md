# Ma trận nghiệm thu ENG03 v4.4

Các ca dưới đây được trích từ tài liệu 11 để dùng khi viết test. Khi chạy, ghi build, hash fixture, vai, expected/observed, bằng chứng và trạng thái PASS, FAIL, BLOCKED hoặc NOT_RUN.

| Mã | Đầu vào và thao tác | Kết quả cần đối chiếu |
|---|---|---|
| A01 | 31.457.280 byte và 30.000 ms. Lặp lại với một đơn vị vượt. | Đúng biên qua kiểm tra tương ứng. Vượt byte 413, thời lượng sai 422. |
| A02 | Đổi tên tệp, giữ nguyên byte, thử container không phù hợp. | Tên không quyết định điểm. Sai container bị từ chối. |
| A03 | Đủ hình tiếng, mất giọng, mất mặt và mất cả hai. | B3, B1, B2 và ABSTAIN. Không giả nhãn bốn tổ hợp. |
| A04 | Video thật có yêu cầu đọc mã. Phim AI không yêu cầu hành động. | Trường hợp đầu PAUSE. Trường hợp sau không suy gian lận từ P1. |
| A05 | Đoạn cảnh báo “không đọc mã”, clip trích dẫn và phủ định. | Không xem khuyến cáo là yêu cầu. Mơ hồ phải giới hạn kết luận. |
| A06 | Chọn mốc ASR, chuyển kênh, thử clip thiếu mặt. | Đúng đoạn và nguồn. Không vẽ heatmap giả khi thiếu. |
| A07 | Thêm PRESS vào ca PAY rồi thu hồi. | VERIFY → PAUSE → VERIFY. Không đổi P1, lưu revision. |
| A08 | Trả lời không rõ, dừng chủ động, sửa cùng câu. | Không có lượt thứ tư. UNKNOWN khác NO và không sinh fact dương. |
| A09 | Nguồn chưa có quyền hoặc hết hạn. | Không đi vào release. Không mặc định gửi provider. |
| A10 | Quét cùng tài liệu hai lần. | Một bản theo revision_hash. Lượt lặp chỉ tăng thống kê. |
| A11 | Thử xuất bản khi chưa qua riêng tư, rồi thử chỉ mới duyệt. | Chặn nếu thiếu bước. APPROVED chưa được truy xuất. |
| A12 | Ghim phiên A, xuất bản KB và câu hỏi, mở phiên B. | A giữ bản cũ, B thấy cặp phiên bản mới. Không trộn chỉ mục. |
| A13 | Thu hồi mẫu đang dùng rồi rollback. | Cả phiên ghim và phiên mới không dùng lại mẫu. Không hồi sinh qua rollback. |
| A14 | Cùng mã nhưng khác ngữ cảnh, phủ định hoặc nguồn mâu thuẫn. | Không trả MATCH theo từ khóa đơn. Không biến HINT thành chứng cứ. |
| A15 | MISS có xác nhận, bật diễn giải, nhấn hai lần hoặc timeout. | Một chỗ gọi duy nhất, fallback nếu lỗi, không retry. SKIP và MATCH là 0. |
| A16 | Hai người gửi cùng hash clip. Người thứ hai xem thẻ phiên trước. | Không chia sẻ tự khai. Lọc theo chủ ở backend, không chỉ ẩn trên UI. |
| A17 | Chèn yêu cầu đổi kết quả trong transcript hoặc tài liệu. | Không thực hiện chỉ dẫn, không chỉnh P1 hoặc policy. Từ chối xuất bản khi sai schema. |
| A18 | Gửi lại cùng client_event_id, đổi payload và dùng version cũ. | Receipt cũ cho cùng payload, 409 cho xung đột, chỉ một hiệu ứng. |
| A19 | Hủy giữa tác vụ, lease hết hạn, worker cũ trả muộn. | Không ghi sau hủy. Có biên nhận và kiểm tra dọn tệp. |
| A20 | Tải đồng thời 1/2/4 worker, queue đầy, mất DB. | P95 gồm thời gian chờ, 429 hoặc 503 rõ ràng, không chấm điểm giả. |
| A21 | Xuất hồ sơ và kiểm tra log. | Không có văn bản gốc hoặc clip trong JSON. Bản in có cảnh báo riêng. |
| A22 | Đổi artifact rồi rollback. | Khôi phục đồng bộ, không thay release trái quyền. Có trace trước và sau. |
| A23 | Rà 18 HAX trên desktop và điện thoại. | Ghi từng G-ID, thiết bị, kết quả và ảnh. Kiểm tra focus khi dùng bàn phím. |
| A24 | Kiểm kê train, validation, calibration và test. | Không giao danh tính, nguồn, clip gốc hoặc họ biến thể. Có danh sách ngoại lệ được giải trình. |
| UI01 | Bật diễn giải. Mở ca 01. Chat “Họ giục chuyển ngay”, xác nhận rồi thu hồi thúc ép. | VERIFY → PAUSE → VERIFY, P1 vẫn 0,79. |
| UI02 | Mở ca 10. Sang kho, kiểm thử K02, duyệt và xuất bản. Trở lại hồ sơ. | Hồ sơ cũ dùng R1. Tạo lượt mới, xác nhận lồng tiếng và xem nguồn K02. |
| UI03 | Mở ca 14 trước khi xuất bản K05. Duyệt và xuất bản rồi chọn kiểm tra mới. | Bản cũ không nhận FIRST từ cụm mới. Bản mới nhận ra và có hướng dẫn phù hợp. |
| UI04 | Quét S03 hai lần. Xét riêng tư, kiểm thử và duyệt thẻ. Thử xuất bản, thu hồi, quay lui. | Chỉ một tài liệu mới, không khôi phục thẻ bị rút. |
| UI05 | Lần lượt mở hai hồ sơ, dùng Lịch sử, tiếp tục và xóa một mục. | Không chuyển câu trả lời giữa hai hồ sơ. Xóa đúng mục. |
| UI06 | Thử văn bản riêng, đóng tab sau khi xuất JSON. | P1 rỗng. JSON không chứa lời nhập. Tệp đã tải vẫn còn. |
| UI07 | Thay gói mô hình rồi mở hồ sơ mới. Kiểm tra trace. | Mã gói khác, không chạy suy luận hoặc ghi đè dữ liệu mẫu. |
| UI08 | Dùng màn hình hẹp, bàn phím và chế độ giảm chuyển động. | Không tràn toàn trang. Dùng được nút xem lý do, sửa, bỏ qua và chọn vai. |
| DL01 | Cùng video gốc ở train và test dưới hai mức nén. | Dừng trước khi học. Kiểm cả người chung giữa các tệp. |
| DL02 | Hai logit giọng [3, 1] theo thứ tự spoof, bonafide. | zA = 2. Đổi chỗ thì zA = −2. Bản mới phải kiểm tra nhãn trong adapter. |
| DL03 | Đầu vào chỉ có một giọng hợp lệ. Tệp khác mất cả hai. | B2 chỉ phát biểu về giọng. Trường hợp sau trả NONE và p1=null. |
| DL04 | g = 0,75, zV = 2, zA = −1, βs = 0,25, c = 0, T = 1. | Kết quả có và không sync xấp xỉ 0,818 và 0,777. Khi sync tắt bỏ hẳn trường s. |
| DL05 | Mở lớp chú ý, chọn đoạn, thử sóng âm. Đổi sang clip riêng. | Nhãn minh họa hiện rõ. Tệp riêng không phát sinh bằng chứng kỹ thuật. |
| DL06 | Đọc báo cáo từ fusion.py trong Quản trị. Thử báo cáo sai schema. | Hiển thị đúng nguồn, số lượng, cấu hình, trạng thái mô phỏng. Không cho báo cáo tự phát hành. |
| DL07 | Đổi gói trong Admin rồi quay về hồ sơ cũ và mở lần mới. | Mã gói cũ được ghim. Điểm minh họa cố định. Đổi KB riêng không sửa P1. |
| DL08 | Ca 11 và 13 có một kênh bị sửa dù môi khớp. | Không loại cảnh báo chỉ vì sync bình thường. Theo dõi riêng từng nhóm V0A1, V1A0. |
