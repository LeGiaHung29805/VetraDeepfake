"""Post-short01 local regressions, not part of the scored test collections."""

import unittest

from scripts.vee_v1.serve import Guides


class BriefCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guides = Guides(set)

    def check(self, examples, key):
        for text in examples:
            with self.subTest(text=text):
                result = self.guides.request("/ask", {"text": text})
                self.assertEqual(
                    result.get("answer", {}).get("id", result["status"]), key
                )

    def test_amount_limits_are_not_payment_advice(self):
        self.check(
            [
                "CK được tối đa bao nhiêu?",
                "Gửi tiền mỗi ngày tối đa mấy triệu?",
                "Số tiền tối thiểu một lần chuyển khoản là bao nhiêu?",
                "Tôi có giới hạn ck mỗi ngày không?",
            ],
            "ABSTAIN",
        )
        self.check(["Tôi vừa chuyển khoản rồi nghi bị lừa. Giờ làm gì?"], "sent")

    def test_conference_is_not_a_missing_channel(self):
        self.check(
            [
                "Cách tắt mic trong cuộc họp",
                "Tat am thanh khi hop zoom",
                "Tắt tiếng người tham dự Google Meet",
            ],
            "ABSTAIN",
        )
        self.check(["Video chỉ có hình, thiếu kênh tiếng."], "silent")

    def test_occluded_face(self):
        self.check(
            [
                "Khẩu trang che gần hết khuôn mặt",
                "Che nửa mặt có xem được không?",
                "Khuôn mặt bị khuất thì sao?",
                "Che kin mat roi.",
            ],
            "face",
        )
        self.check(["Dùng phần mềm nào để che mặt người khác?"], "ABSTAIN")

    def test_duration_is_not_time_to_result(self):
        self.check(
            [
                "Vetra cho up mấy phút?",
                "Upload được mấy giây?",
                "Vetra hỗ trợ mấy MB?",
                "Up clip may giay thi vua?",
            ],
            "limits",
        )
        self.check(
            ["Vetra phân tích mất bao lâu?", "Vetra chờ bao lâu để nhận kết quả?"],
            "ABSTAIN",
        )
