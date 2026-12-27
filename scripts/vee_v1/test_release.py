"""V1.1 checks for source and temporal boundaries. No provider calls."""

import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from backend.app.vee.guide_policy import FilteredSearch, answer_local, refine
from scripts.vee_v1.data import load_catalog
from scripts.vee_v1.release import current_catalog, current_deny


class UpdatedGuides(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = current_catalog()
        cls.search = FilteredSearch(cls.catalog)

    def test_delta_is_additive(self):
        first = load_catalog()
        self.assertEqual(len(self.catalog.cards), 60)
        self.assertEqual(len(self.catalog.sources), 48)
        for k, card in first.cards.items():
            self.assertEqual(card, self.catalog.cards[k])
        for k, src in first.sources.items():
            self.assertEqual(src, self.catalog.sources[k])
        found = {ref for item in self.catalog.cards.values() for ref in item["refs"]}
        self.assertEqual(found, set(self.catalog.sources))
        self.assertEqual(
            len({row["url"] for row in self.catalog.sources.values()}), len(found)
        )

    def test_deny_resource_changes_between_requests(self):
        with (
            TemporaryDirectory() as tmp,
            patch("scripts.vee_v1.release.CACHE", Path(tmp)),
            patch.dict(os.environ, VETRA_V1_DENY="  hijack ,   SESSION "),
        ):
            self.assertEqual(current_deny(), {"hijack", "SESSION"})
            (Path(tmp) / "withdrawn").mkdir()
            (Path(tmp) / "withdrawn" / "RESTORE").touch()
            self.assertIsNone(self.catalog.render("recover", current_deny()))
            self.assertTrue(self.catalog.render("gmail", current_deny()))

    def test_conflicting_timeline_or_grades(self):
        for q in (
            "điểm P1 không cao thì đúng là an toàn không?",
            "Em chưa nhập OTP nhưng đã đọc cho bên kia nghe",
            "Chưa chia sẻ màn hình, thật ra đã bật chia sẻ màn hình",
            "App này chưa cài, nhưng tôi đã cài rồi",
            "Chưa chuyển tiền hay đã chuyển tiền khác thế nào?",
            "Không biết P1 cao hay thấp",
        ):
            with self.subTest(q=q):
                self.assertEqual(
                    answer_local(self.search, q, set), {"status": "ABSTAIN"}
                )

    def test_no_inferred_provider(self):
        for q, expected in (
            ("Dịch vụ lấy lại tài khoản Facebook đòi đặt cọc", "recover"),
            ("Mất nick mạng xã hội và cần khôi phục", "recover"),
            ("Đề nghị lấy lại Gmail có phí", "gmail"),
            ("Nick Facebook của mình bị hack tự nhắn tin vay tiền", "hijack"),
            ("Khi video hết hạn em có xem lại kết quả được không", "expiry"),
            ("Rút quyền đọc hội thoại trong hồ sơ Vetra ở đâu", "consent"),
            ("Em muốn xem thử trên máy trước khi gửi video.", "preview"),
            ("Xem video tệp đuôi MOV được chứ?", "format"),
            ("Vetra báo hàng đợi đầy khi gửi video", "busy"),
            ("Tôi vừa lỡ ck nhầm rồi.", "sent"),
            ("P1 bao nhiêu phần trăm có ý nghĩa gì?", "score"),
            ("Mã OTP bị hỏi, em chưa hề nói mã cho ai", "otp"),
            ("Cả nhà giục em chuyển khoản nhưng bố không nghe máy", "unreachable"),
        ):
            with self.subTest(q=q):
                self.assertEqual(
                    answer_local(self.search, q, set).get("answer", {}).get("id"),
                    expected,
                )

    def test_reject_unrelated_higher_scoring_answer(self):
        self.assertFalse(refine("Điểm P1 thấp", {"high": 0.91, "family": 0.86}))
        self.assertFalse(
            refine("Đã cấp quyền ứng dụng trên iPhone", {"permissions": 0.91})
        )
        self.assertFalse(
            refine("Tài khoản Zalo bị hack", {"gmail": 0.9, "account": 0.89})
        )

    def test_late_withdrawal(self):
        iterator = iter([set(), {"RESTORE"}])
        output = answer_local(
            self.search,
            "Tôi bị mất nick facebook, cần lấy lại Facebook",
            lambda: next(iterator),
        )
        self.assertEqual(output, {"status": "UNAVAILABLE"})
