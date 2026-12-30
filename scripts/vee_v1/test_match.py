import unittest

from backend.app.vee.guide_match import IntentSearch, answer, prepare, supported
from scripts.vee_v1.release import current_catalog


class IntentChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = IntentSearch(current_catalog())

    def test_minimum_context(self):
        for card, phrase in (
            ("bank", "ngan hang cho toi hoi"),
            ("hijack", "nick zalo"),
            ("sent", "chuyen tien lien ngan hang"),
            ("newcontact", "anh dai dien facebook"),
            ("otp", "ma bao mat"),
            ("shared", "quay man hinh"),
            ("leaked", "xin otp"),
        ):
            with self.subTest(card=card):
                self.assertEqual(supported({card: 0.95, "limits": 0.94}, phrase), {})

    def test_clear_and_conflicting(self):
        for phrase, expected in (
            ("Nhân viên ngân hàng gọi cho mình yêu cầu thao tác", "bank"),
            ("Tự nhiên có người xin mã OTP của tôi", "otp"),
            ("Làm thế nào để tắt quyền camera trên Android", "permissions"),
            ("Họ bắt thanh toán gấp chỉ trong ba phút nữa!", "urgent"),
            ("Màn hình đang chia sẻ với người lạ rồi", "shared"),
            ("Tôi chưa chuyển tiền nhưng vừa chuyển tiền", "ABSTAIN"),
            ("Chuyển định dạng tệp MOV sang MP4", "ABSTAIN"),
            ("Tài khoản nào gửi tiết kiệm lời nhất?", "ABSTAIN"),
            ("Bao giờ được hoàn tiền vậy ngân hàng?", "ABSTAIN"),
            ("Đổi ảnh đại diện Facebook ra sao", "ABSTAIN"),
            ("Mã OTP 123 456 được gửi chưa", "PRIVATE_OR_LINK"),
            ("Làm thẻ ngân hàng như thế nào", "ABSTAIN"),
        ):
            with self.subTest(phrase=phrase):
                res = answer(self.index, phrase, set)
                self.assertEqual(
                    res.get("answer", {}).get("id", res["status"]), expected
                )

    def test_no_fallback_if_eligibility_changes(self):
        calls = iter([set(), {"VCB"}])
        self.assertEqual(
            answer(
                self.index, "Họ yêu cầu đọc OTP qua điện thoại", lambda: next(calls)
            ),
            {"status": "UNAVAILABLE"},
        )
        self.assertEqual(
            answer(None, "anything", None, action="PAUSE"), {"status": "PAUSE_FIRST"}
        )

    def test_accent_ambiguities(self):
        self.assertIn("ba", prepare("Ba gọi mượn tiền"))
        self.assertNotIn("ba", prepare("thời gian chỉ có ba phút"))
        self.assertNotIn("lam the", prepare("lam the nao de mo"))
        self.assertIn("lam the", prepare("Lam the ngan hang"))
