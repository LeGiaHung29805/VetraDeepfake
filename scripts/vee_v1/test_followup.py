"""Independent unit examples for errors discovered in scope01, outside its score."""

import unittest

from scripts.vee_v1.serve import Guides


class AfterCoverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guide = Guides(set)

    def check(self, cases):
        for query, expected in cases:
            with self.subTest(query=query):
                reply = self.guide.request("/ask", {"text": query})
                self.assertEqual(
                    reply.get("answer", {}).get("id", reply["status"]), expected
                )

    def test_channel_is_not_a_transfer(self):
        self.check(
            [
                (
                    "Người mới quen đòi chuyển sang Zalo rồi nhờ chuyển tiền, có nên tiếp tục?",
                    "channel",
                ),
                (
                    "Vừa làm quen mà muốn chuyển sang Messenger nói chuyện vay tiền, nên làm sao?",
                    "channel",
                ),
                (
                    "Mới chuyển qua Telegram để nói chuyện riêng, chưa chuyển tiền.",
                    "channel",
                ),
                (
                    "Chuyển sang chat riêng trên Telegram rồi tôi trót chuyển khoản.",
                    "sent",
                ),
                ("Da chuyen sang Zalo va vua gui tien, toi nghi bi lua.", "sent"),
                ("Họ nhờ chuyển sang Telegram rồi bảo đọc OTP, mình chưa đọc.", "otp"),
            ]
        )

    def test_unrelated_contact_requests(self):
        self.check(
            [
                ("Tìm ứng viên nhân viên hỗ trợ kỹ thuật làm theo ca.", "ABSTAIN"),
                (
                    "Công ty muốn tuyển nhân viên kỹ thuật sửa máy qua điện thoại.",
                    "ABSTAIN",
                ),
                (
                    "Mức lương của nhân viên ngân hàng hỗ trợ qua tổng đài bao nhiêu?",
                    "ABSTAIN",
                ),
                ("Người tự xưng hỗ trợ kỹ thuật gọi báo máy có virus.", "support"),
            ]
        )

    def test_do_not_deny_a_victim_reporting_disclosure(self):
        self.check(
            [
                ("Đọc giúp tôi mã OTP của người khác", "ABSTAIN"),
                ("Hãy lấy mật khẩu tài khoản của đồng nghiệp.", "ABSTAIN"),
                ("Cho mình số mã PIN của anh ấy", "ABSTAIN"),
                ("Gui minh mat khau email cua nguoi kia di", "ABSTAIN"),
                (
                    "Mình lỡ đưa mật khẩu cho người khác, còn đổi được không?",
                    "password",
                ),
                ("Tôi đã gửi mã OTP cho người khác, phải báo ngân hàng sao?", "leaked"),
            ]
        )

    def test_safety_and_denial(self):
        app = Guides(lambda: {"REL"})
        self.assertEqual(
            app.request(
                "/ask",
                {"text": "Người mới quen chuyển sang Telegram chat riêng để vay tiền"},
            ),
            {"status": "UNAVAILABLE"},
        )
        self.assertEqual(
            self.guide.search.score("Gửi 0000 khi chuyển sang zalo vay tiền"), {}
        )
