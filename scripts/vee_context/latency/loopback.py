"""Local readout for one already scheduled lab result. No endpoint can spend credits."""

import http.client
from concurrent.futures import Future, ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, HTTPServer
from secrets import token_urlsafe
from time import perf_counter

from ..pairs import digest, dump, require
from ..provider import decode
from .runtime import LIMIT, measure, ms


class Readout(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        srv = self.server
        if (
            self.path != "/answer"
            or not srv.once
            or self.headers.get("X-Once") != srv.once
            or self.headers.get("Host") != f"127.0.0.1:{srv.server_port}"
        ):
            self.send_error(404)
            return
        srv.once = None
        output = srv.result.result(timeout=20)
        raw = dump({"answer": output})
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


class Local(HTTPServer):
    allow_reuse_address = False

    def __init__(self):
        super().__init__(("127.0.0.1", 0), Readout)
        self.timeout = 5
        self.io = ThreadPoolExecutor(max_workers=3)

    def __exit__(self, *args):
        self.io.shutdown()
        super().__exit__(*args)

    def _receive(self, once):
        conn = http.client.HTTPConnection("127.0.0.1", self.server_port, timeout=20)
        try:
            conn.request("GET", "/answer", headers={"X-Once": once})
            reply = conn.getresponse()
            body = decode(reply.read())["answer"]
            arrived = perf_counter()
            require(reply.status == 200, "LOOPBACK_FAILED")
            return arrived, digest(body["sentences"]) if body else None
        finally:
            conn.close()

    def trial(self, call, client, book, live):
        self.once = token_urlsafe()
        self.result = Future()
        watcher = self.io.submit(self.handle_request)
        start = perf_counter()
        consumer = self.io.submit(self._receive, self.once)
        try:
            book.begin(call.key, call.case.step, call.hold, call.wire)
            state, record, paid = measure(
                call, client, self.io, live, self.result.set_result, started=start
            )
        finally:
            if not self.result.done():
                self.result.set_result(None)
        arrived, proof = consumer.result(timeout=6)
        watcher.result(timeout=6)
        require(
            proof == (record.get("proof") if state == "SUCCEEDED" else None),
            "WRONG_DISPLAY",
        )
        record["loopback_ms"] = ms(arrived - start)
        record["on_time"] = state == "SUCCEEDED" and arrived - start < LIMIT
        return state, record, paid
