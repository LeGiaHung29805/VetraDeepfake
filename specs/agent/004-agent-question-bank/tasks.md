# 004 · Công việc sau duyệt

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M004](../metrics.md#m004) · [Đọc 18 câu nền](catalog44.md)

- [x] T004-1 · Duyệt từng câu và điều kiện trong catalog.
- [ ] T004-2 · Thử mọi lựa chọn, bàn phím, đọc màn hình, bỏ qua, sửa và đóng câu cũ.
- [ ] T004-3 · Đo câu bị hỏi thừa và cơ hội bị mất trên cùng đầu vào QB-B và QB-C.
- [x] T004-4 · Chạy ca đối chứng trên phiên bản đã ghim, lưu số quan sát, sai lệch và kết luận cho [M004](../metrics.md#m004).

**Thử lỗi** · Chọn mã sai câu, chọn nhiều trái phép, tự mở sau PAUSE và thử lặp câu bằng diễn đạt khác.
Kiểm mẫu tài liệu không đóng các task triển khai.

[Kiểm câu hỏi có thể đổi thẻ chính](../../../reports/vee-question-card-gates.md) bổ sung bằng chứng M004-06 cho Q16, Q17 và Q19 trên TEST_R7/TEST_R8, kiểm cả khi rút thẻ trong phiên HTTP đang mở. Phần chấm với người xem và đối chứng QB-B còn mở.


[Đối chứng T004-4](../007-agent-evaluation/local-regression.md) dùng 33 ca ENG03_44. Q07 và Q11 đã nối luồng tự mở, có kiểm lựa chọn Q11 theo thao tác, chặn PARTIAL, không tính thêm lượt và giữ PAUSE. [Phần giao diện của T004-2](../../../docs/next_turn/README.md#vee-v2--bàn-phím-và-phục-hồi-thao-tác) đã kiểm bàn phím và cây trợ năng trong Chromium ở hai hồ sơ mẫu. Phần đọc toàn bộ lựa chọn qua trình đọc màn hình còn mở. T004-3 cần ánh xạ QB-B vào tập có nhãn trước khi tính chênh lệch.

## Bổ sung trước khi triển khai

- [ ] Hai người độc lập gắn nhãn câu nên hỏi, tập câu thay thế và trường hợp cần im lặng, phân xử bất đồng trước khi xem kết quả.
- [ ] Kiểm thử người xem có hiểu Q14 khác Q15, Q02 khác Q17, nhãn Q08 khác so sánh Q18.
- [ ] Duyệt gợi ý Q15 và Q18, kiểm tra mất quyền KB, rút thẻ giữa phiên và gửi trùng ở hai tab.
- [ ] Đo M004-01 đến M004-07 trên tập độc lập trước khi thay QB-C.1.

- [x] ENG03 v4.4 · Dùng questions44 thay trọn ba dòng của bộ thử, tách cách đọc theo phiên bản. Kiểm im lặng khi đã đủ căn cứ, cả khi có HINT. Không gọi LLM khi hỏi.

[Đối chiếu bản ghim 004](../../../reports/vee-grounding.md) · Q04, Q14, Q15 trên TEST_R7 và TEST_R8. Kiểm đủ dữ kiện, gợi ý bật/tắt, lựa chọn cũ và lượt đã trả lời. Chưa chấm với người dùng.
