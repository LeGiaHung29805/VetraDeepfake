"""Pinned structured vocabulary shared by verification and scoped review projections."""

CODES = {
    "AUTH",
    "PAY",
    "PRESS",
    "MISMATCH",
    "APP",
    "FIRST",
    "RECOVER",
    "DUBBED",
    "REPOST",
    "UNVERIFIED_ORIGIN",
    "DISCLOSE",
}

VALUES = {"YES", "NO", "UNKNOWN"}

QUESTIONS = {
    "PRESS": "Người gửi có thúc giục bạn làm ngay không?",
    "MISMATCH": "Thông tin người nhận có khác với thông tin bạn biết không?",
    "FIRST": "Đây có phải lần đầu bạn giao dịch với người nhận này không?",
    "DUBBED": "Bạn có biết video này đã được lồng tiếng không?",
    "REPOST": "Bản lồng tiếng này có được đăng lại từ nơi khác không?",
    "DISCLOSE": "Bản đăng lại có ghi rõ nguồn và việc lồng tiếng không?",
    "APP": "Bạn có được yêu cầu cài ứng dụng hoặc mở liên kết không?",
    "PAY": "Bạn có được yêu cầu chuyển tiền hay đóng phí không?",
    "AUTH": "Bạn có được yêu cầu cung cấp mã xác thực không?",
    "UNVERIFIED_ORIGIN": "Bạn có nghi ngờ nguồn phát video không?",
}
