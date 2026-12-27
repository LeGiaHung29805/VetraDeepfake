"""Local HTTP and revocation boundaries, separate from provider measurements."""

import http.client
import json
import threading
import unittest
from unittest.mock import patch

from scripts.vee_v1.serve import Guides, Server


class HttpChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = Server(0, deny=set)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def req(self, route, body=None, headers=None):
        conn = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_port, timeout=2
        )
        try:
            data = None if body is None else json.dumps(body).encode()
            conn.request(
                "GET" if data is None else "POST",
                route,
                data,
                headers={"Content-Type": "application/json", **(headers or {})},
            )
            response = conn.getresponse()
            self.assertEqual(response.getheader("Cache-Control"), "no-store")
            self.assertIn(
                "connect-src 'self'", response.getheader("Content-Security-Policy")
            )
            self.assertFalse(response.getheader("Access-Control-Allow-Origin"))
            return response.status, json.loads(response.read())
        finally:
            conn.close()

    def test_no_untrusted_host_or_origin(self):
        for headers in (
            {"Origin": "https://example.org"},
            {"Host": "example.org"},
            {"Sec-Fetch-Site": "cross-site"},
        ):
            self.assertEqual(
                self.req("/ask", {"text": "Bên gọi xin OTP"}, headers)[0], 403
            )

    def test_no_filename_or_query_routing(self):
        for path in ("/guide.json", "/ask?text=abc", "/../.env", "/artifacts/vee-v1"):
            self.assertEqual(self.req(path)[0], 404)

    def test_malformed(self):
        for body, code in [
            ([], 400),
            ({"message": "Hello"}, 400),
            ({"text": "a" * 3800}, 413),
            ({"text": "no", "admin": True}, 400),
        ]:
            self.assertEqual(self.req("/ask", body)[0], code)
        self.assertEqual(
            self.req("/ask", {"text": "a"}, {"Content-Type": "text/plain"})[0], 415
        )
        self.assertEqual(
            self.req("/ask", {"text": "<tag> 0888101"})[1],
            {"status": "PRIVATE_OR_LINK"},
        )

    def test_all_guides_and_saved_options(self):
        listing = self.req("/catalog")[1]
        self.assertEqual(len(listing["cards"]), 70)
        self.assertEqual(len(listing["samples"]), 29)
        for item in listing["cards"]:
            response = self.req("/guide", {"id": item["id"]})[1]
            self.assertEqual(response["answer"]["id"], item["id"])
            self.assertGreater(len(response["answer"]["sources"]), 0)
        for item in listing["samples"]:
            response = self.req("/sample", {"id": item["id"]})[1]
            self.assertEqual("answer" in response, item["reason"] == "GROUNDED")
            self.assertNotIn("gold", response["trial"])
            self.assertNotIn("selection", response["trial"])
        self.assertEqual(
            self.req("/sample", {"id": "missing"})[1], {"status": "UNAVAILABLE"}
        )

    def test_stale_permissions_during_read(self):
        blocked = set()
        guides = Guides(lambda: blocked)
        data = guides.listing()
        sample = next(x["id"] for x in data["samples"] if x["id"] == "q_867c786bb43e")
        blocked.add("STORE")
        self.assertNotIn("install", {x["id"] for x in guides.listing()["cards"]})
        self.assertNotIn(sample, {x["id"] for x in guides.listing()["samples"]})
        for route, key in (("/guide", "install"), ("/sample", sample)):
            self.assertEqual(
                guides.request(route, {"id": key}), {"status": "UNAVAILABLE"}
            )
        with patch.object(self.server.guides, "deny", side_effect=OSError):
            self.assertEqual(
                self.req("/guide", {"id": "install"}), (503, {"status": "UNAVAILABLE"})
            )

    def test_body_never_reflected(self):
        phrase = "tiếng ồn nhiều có đánh giá được giọng nói không zztest"
        data = self.req("/ask", {"text": phrase})[1]
        self.assertNotIn("zztest", repr(data))
