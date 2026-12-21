# 004 · Ca duyệt

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M004](../metrics.md#m004) · [Đọc 18 câu nền](catalog44.md)

TRANSFER_3 trả UNKNOWN ở Q03 vẫn cho phép Q04. DEVICE_6 không hỏi trong hướng dẫn chung. MEDIA_2 không mở Q06. EXT_6 chọn DUB ở Q08 chỉ ghi lời công bố. Sau Q07 FILE không suy REPOST. Chọn NONE cùng AI_VOICE phải bị từ chối.

**Phản ví dụ cần chạy thêm** · Chọn mã sai câu, chọn nhiều trái phép, tự mở sau PAUSE và thử lặp câu bằng diễn đạt khác.

[Tra tình huống](../examples.md) · Chạy `python specs/agent/validate_review.py` từ gốc dự án để kiểm tra mẫu. Ghi kết quả quan sát riêng sau khi có triển khai.


## Đọc thử ba luồng

- **TO_PAUSE** · Có tin riêng kèm video, chưa rõ người nhận. Q12 xác nhận nhờ chính người xem. Q13 xác nhận chuyển tiền. Q03 xác nhận bị giục ngay. R02 cho PAUSE và K03 có thể được chọn. Không hỏi thêm về QR.
- **FAMILY_CONTACT** · Đã rõ PAY. Q10 ghi không liên lạc được. Q16 ghi người gửi tự nhận là người thân. K17 có thể được chọn trong TEST_R7. Nếu đã biết quan hệ thì bỏ qua Q16.
- **QR_INFO** · Đã rõ yêu cầu trả tiền nhưng mã đi kèm chỉ để xem thông tin. Q19 không cấp STORE_QR. PAY vẫn giữ, không chọn K18.

Xem [đầu vào và kết quả mong đợi](../007-agent-evaluation/samples/question_paths.json).

Với Q15 của bản nền, câu trả lời Có xác nhận yêu cầu chia sẻ màn hình. Nếu còn PRESS cùng hành động, R04 cho PAUSE. Kiểm không có APP_INSTALLED, không đề xuất kiểm nguồn cài đặt, không phát câu tiếp.
