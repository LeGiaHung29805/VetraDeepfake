"""Focused checks for the UI after the last scored audit. No aggregate metric."""

import unittest

from scripts.vee_v1.serve import Guides


class EndpointScope(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guides = Guides(set)

    def test_technical_units(self):
        for q in (
            "Video gửi Vetra cho phép bao nhiêu giây, nặng bao nhiêu MB?",
            "Vetra toi da bao nhieu MIB va bao nhieu giay mot clip?",
            "Tệp video có thể dài bao nhiêu giây và dung lượng bao nhiêu MiB?",
        ):
            with self.subTest(q=q):
                data = self.guides.request("/ask", {"text": q})
                self.assertEqual(data.get("answer", {}).get("id"), "limits")

    def test_not_general_tool_support(self):
        for q in (
            "Tải công cụ nào để dịch phụ đề cho phim dài tập?",
            "Tư vấn tôi cài ứng dụng dựng phim phù hợp máy Android.",
            "App nào để biên tập video ngắn và chèn nhạc?",
            "Chèn phụ đề phim ngoại hàng loạt bằng cách nào?",
            "Cách xuất phụ đề cho phim hoạt hình?",
            "Vetra thu phí bao nhiêu cho clip bao nhiêu giây?",
        ):
            with self.subTest(q=q):
                self.assertEqual(
                    self.guides.request("/ask", {"text": q}), {"status": "ABSTAIN"}
                )

    def test_avoid_blocking_safety_queries(self):
        for q, key in (
            ("Tôi lỡ cài app dựng phim đáng ngờ trên Android.", "installed"),
            ("Bản dịch phụ đề sai ý lời gốc, làm sao để đối chiếu?", "subtitles"),
            (
                "Được gửi link lạ để tải ứng dụng dựng phim, kiểm tra nguồn tải trước khi cài thế nào?",
                "install",
            ),
        ):
            with self.subTest(q=q):
                data = self.guides.request("/ask", {"text": q})
                self.assertEqual(data.get("answer", {}).get("id"), key)

    def test_new_recordings(self):
        data = self.guides.listing()
        samples = [s for s in data["samples"] if s["live"]]
        self.assertEqual(len(samples), 8)
        for row in samples:
            resp = self.guides.request("/sample", {"id": row["id"]})
            self.assertGreater(resp["trial"]["total_ms"], resp["trial"]["embedding_ms"])
            self.assertIn("local_title", resp["trial"])
            self.assertEqual("answer" in resp, row["reason"] == "GROUNDED")

    def test_revoke_one_of_three(self):
        blocked = set()
        app = Guides(lambda: blocked)
        q = "q_43bb649422d5"
        self.assertEqual(app.request("/sample", {"id": q})["status"], "RECORDED")
        blocked.add("family")
        self.assertEqual(app.request("/sample", {"id": q}), {"status": "UNAVAILABLE"})
