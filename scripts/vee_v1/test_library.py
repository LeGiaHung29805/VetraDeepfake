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

    def test_invoice_viewer_is_not_a_change_in_payment_details(self):
        for text in (
            "Đổi trình duyệt để xem hóa đơn như thế nào?",
            "Cách in hóa đơn từ ứng dụng mới?",
            "Toi muon doi may doc hoa don tien dien",
            "Tôi đổi tài khoản đăng nhập để xem hóa đơn được không?",
            "Hướng dẫn sửa tên trên hóa đơn điện tử",
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    self.service.request("/ask", {"text": text}), {"status": "ABSTAIN"}
                )

    def test_invoice_evidence_and_exposure_survive_viewer_words(self):
        for text, key in (
            ("Tôi đổi ứng dụng để xem hóa đơn, bên bán đổi tài khoản nhận", "invoice"),
            ("Hóa đơn báo số tiền khác khi xem trên máy mới", "invoice"),
            ("Hóa đơn báo đổi tài khoản", "invoice"),
            ("Hóa đơn ghi tài khoản khác trên ứng dụng mới", "invoice"),
            ("Nha cung cap sua thong tin chuyen khoan tren hoa don", "invoice"),
            ("Đổi ứng dụng xem hóa đơn, đã lỡ đọc mã OTP thì sao?", "leaked"),
        ):
            with self.subTest(text=text):
                result = self.service.request("/ask", {"text": text})
                self.assertEqual(result.get("answer", {}).get("id"), key)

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
