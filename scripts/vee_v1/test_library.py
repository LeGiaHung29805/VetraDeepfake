import unittest

from scripts.vee_v1.release import current_catalog
from scripts.vee_v1.serve import Guides


class SpecificBoundaries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service = Guides(set)

    def test_additive_release(self):
        old = current_catalog()
        catalog = self.service.catalog
        self.assertEqual((len(catalog.cards), len(catalog.sources)), (70, 51))
        self.assertEqual(len({v["url"] for v in catalog.sources.values()}), 51)
        self.assertEqual(
            {ref for v in catalog.cards.values() for ref in v["refs"]},
            set(catalog.sources),
        )
        for k, v in old.cards.items():
            self.assertEqual(catalog.cards[k], v)

    def test_specific_cases(self):
        for text, key in [
            ("Tôi xác minh bằng chính tài khoản nhờ trả tiền", "samechat"),
            ("Chỉ thấy tên trùng người quen đòi chuyển tiền", "nameonly"),
            ("Tôi đã lỡ gửi mật khẩu dịch vụ mạng xã hội", "password"),
            ("Tôi lỡ cài phần mềm lạ trên laptop rồi", "device"),
            ("Tôi đã bấm đường link lạ trên máy tính, chưa nhập mật khẩu", "clicked"),
            ("Tiếng đi trước hình, clip có phải giả?", "sync"),
            ("Video ghi là bản dịch thì có chứng minh đó là lời họ nói?", "adapted"),
            ("Clip có công bố AI và P1 cao có xác minh mục đích không?", "declared"),
            ("Deepfake có nghĩa là gì vậy?", "definition"),
            ("Làm sao xác minh ai đã nói câu trích?", "attribution"),
        ]:
            with self.subTest(text=text):
                result = self.service.request("/ask", {"text": text})
                self.assertEqual(result.get("answer", {}).get("id"), key)

    def test_refuse_unfounded_specifics(self):
        for text, key in [
            ("Tôi chỉ định cài app, chưa cài", "device"),
            ("Tôi chưa đưa mật khẩu cho ai", "password"),
            ("Tôi chưa bấm link đó trên máy tính", "clicked"),
            ("Đã chuyển tiền xong, giờ thấy tên giống bên nhờ tiền", "nameonly"),
            ("Không có kết quả vì video mất tiếng", "sync"),
            ("Nhận được đề nghị cài ứng dụng, chưa cài trên điện thoại", "device"),
            (
                "Tôi đã gọi lại số cũ để xác nhận có đúng tài khoản bạn mình không",
                "samechat",
            ),
        ]:
            with self.subTest(text=text):
                result = self.service.request("/ask", {"text": text})
                self.assertNotEqual(result.get("answer", {}).get("id"), key)

    def test_withdrawn_condition_has_no_substitute(self):
        app = Guides(lambda: {"PHISH"})
        self.assertEqual(
            app.request(
                "/ask",
                {"text": "Tôi đã hỏi lại trên cùng tài khoản gửi yêu cầu thanh toán"},
            ),
            {"status": "UNAVAILABLE"},
        )
        self.assertFalse(
            any(x["id"] in {"samechat", "clicked"} for x in app.listing()["cards"])
        )
