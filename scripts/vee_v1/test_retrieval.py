"""Policy and grouping invariants, independent of the real provider metrics."""

import unittest

from backend.app.vee.guide_search import (
    Search,
    check_input,
    decide,
    fuse,
    rank,
    roll_up,
)
from scripts.vee_v1.data import load_catalog


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog()
        cls.index = Search(cls.catalog)

    def test_roll_up(self):
        rows = {"a.0": 0.7, "a.1": 0.8, "b.0": 0.5}
        self.assertEqual(roll_up(rows), {"a": 0.8, "b": 0.5})
        self.assertEqual(rank({"b": 0.5, "a": 0.5}), ["a", "b"])
        self.assertAlmostEqual(fuse({"p": 1}, {"p": 2})["p"], 2 / 61)

    def test_input(self):
        self.assertEqual(check_input("Đang hỏi gì?", action="PAUSE"), "PAUSE_FIRST")
        for q in (
            "đã gửi mã 239812",
            "http://example.org",
            "a@b.net",
            "nhập 0123 456 789",
            "",
        ):
            self.assertNotEqual(check_input(q), "OK")

    def test_deny(self):
        index = Search(self.catalog, {"VCB"})
        self.assertNotIn("otp", index.local("Tại sao không đọc OTP?"))
        self.assertFalse(decide({}, 0, 0))

    def test_never_pick_second_after_revocation(self):
        self.assertIsNone(self.catalog.render("shopqr", {"SHOP"}))

    def test_polarity(self):
        for text, expected in [
            ("Tôi đang chia sẻ màn hình với người lạ", "shared"),
            ("Tôi chưa chia sẻ màn hình, họ yêu cầu mở", "screen"),
            ("trot doc ma otp ngan hang roi", "leaked"),
            ("Tôi chưa gửi mã OTP", "otp"),
            ("đã cài app lạ xong rồi", "installed"),
            ("Họ giục nhưng mình chưa cài app", "install"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(rank(self.index.local(text))[0], expected)

    def test_dont_guess(self):
        self.assertIsNone(decide({"a": 0.65, "b": 0.64}, 0.5, 0.03))
        self.assertIsNone(decide({"a": 0.2, "b": 0.1}, 0.5, 0.03))
        self.assertEqual(decide({"a": 0.9, "b": 0.3}, 0.5, 0.03), "a")
