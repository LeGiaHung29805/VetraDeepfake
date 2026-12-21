# 29 mẫu tiếng Việt

[Điều kiện](spec.md) · [Mẫu](samples/templates.json) · [Đối chiếu WCAG](../standards.md)

| Mã | Ưu tiên hiển thị | Hành động | Điều kiện | Lời hiển thị |
|---|---|---|---|---|
| BASE_PAUSE | URGENT | PAUSE | Mặc định | Tạm dừng yêu cầu này để kiểm tra thêm. |
| BASE_VERIFY | RESULT | VERIFY | Mặc định | Hãy xác minh yêu cầu trước khi tiếp tục. |
| BASE_INSUFFICIENT | RESULT | INSUFFICIENT | Mặc định | Chưa đủ thông tin để kết luận. |
| BASE_NO_MATCH | RESULT | NO_MATCH | Mặc định | Chưa thấy yêu cầu thuộc nhóm cần cảnh báo. Bạn vẫn cần thận trọng khi làm theo yêu cầu. |
| AUTH_NOW | URGENT | PAUSE | AUTH | Tạm dừng. Đừng đọc hoặc gửi mã xác thực hay mật khẩu cho người liên hệ. |
| PAY_NOW | URGENT | PAUSE | PAY + PRESS | Tạm dừng chuyển tiền. Lời nhờ chuyển kèm thúc ép cần được kiểm tra lại. |
| PAY_CHECK | RESULT | VERIFY | PAY | Có yêu cầu thanh toán cần được đối chiếu. |
| SOURCE_CHECK | RESULT | VERIFY | CONFLICT | Các nguồn đang mâu thuẫn. Hãy đối chiếu thông tin trước khi tiếp tục. |
| LIMIT_SYNC | STATUS | * | SYNC + DUBBED | Bạn đã xác nhận đây là bản lồng tiếng. Độ lệch đo được chưa cho biết nguyên nhân. |
| ABSENT | STATUS | * | MISSING_CHANNEL | Chưa đủ tín hiệu để đánh giá {channel}. |
| PROPOSE | STATUS | * | PENDING | Bạn xác nhận nội dung “{fact}” đúng với trường hợp của mình chứ? |
| ACCEPT | STATUS | * | CONFIRMED | Đã ghi nhận lựa chọn bạn xác nhận. |
| DECLINE | STATUS | * | REJECTED | Đã bỏ đề xuất. Hướng dẫn giữ nguyên. |
| RETRACT | STATUS | * | RETRACTED | Đã rút dữ kiện “{fact}”. Bạn có thể xem lại căn cứ hiện tại. |
| UNCLEAR | STATUS | * | PARSE_FAILED | Vee chưa xác định được ý này. Bạn có thể chọn một mục phù hợp hoặc bỏ qua. |
| SECRET | STATUS | * | SENSITIVE | Hãy bỏ mã hoặc thông tin riêng trước khi gửi lại. Bạn cũng có thể bỏ qua. |
| STOP | STATUS | * | STOPPED | Đã dừng hỏi. Bạn vẫn có thể bổ sung hoặc rút dữ kiện. |
| CHANGE | STATUS | * | CHANGED | Hướng dẫn đã đổi từ {before} sang {after}. Xem lại dữ kiện vừa thay đổi. |
| WITHDRAWN | STATUS | * | REVOKED | Nguồn từng được dẫn đã bị rút. Chỉ hiển thị căn cứ còn hiệu lực. |
| TIMEOUT | STATUS | * | TIMEOUT | Phần giải thích bổ sung chưa sẵn sàng. Bạn vẫn có thể xem hướng dẫn hiện có. |
| RELOAD | STATUS | * | STALE | Phiên đã thay đổi ở nơi khác. Hãy tải lại và kiểm tra trước khi gửi. |
| FINAL | STATUS | * | FINALIZED | Đã lưu bản hướng dẫn. Bạn có thể mở sửa nếu cần. |
| PAID_STOP | URGENT | PAUSE | PAY + MONEY_SENT | Tạm dừng các bước tiếp theo của giao dịch. Bạn cho biết mình đã chuyển tiền. |
| PAID_VERIFY | RESULT | VERIFY | PAY + MONEY_SENT | Bạn cho biết mình đã chuyển tiền. Hãy kiểm tra lại giao dịch đã thực hiện. |
| SHARED_STOP | URGENT | PAUSE | AUTH + SECRET_SHARED | Dừng chia sẻ thêm thông tin. Bạn cho biết mình đã cung cấp thông tin đăng nhập. |
| APP_DONE | URGENT | PAUSE | APP + APP_INSTALLED | Tạm dừng làm theo hướng dẫn tiếp theo trong ứng dụng bạn đã cài. |
| APP_REVIEW | RESULT | VERIFY | APP + APP_INSTALLED | Kiểm tra lại nguồn ứng dụng bạn cho biết đã cài. |
| DENIAL | RESULT | VERIFY | CHECK_DENIED | Bạn cho biết người được liên hệ qua kênh khác đã phủ nhận yêu cầu. Hãy đối chiếu sự khác biệt này. |
| MISMATCH_NOW | URGENT | PAUSE | PAY + MISMATCH | Tạm dừng chuyển tiền. Bạn cho biết bên nhận khác với dự kiến. |
