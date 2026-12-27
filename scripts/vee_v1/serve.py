"""Loopback-only guide. No personal data storage, model client or owner access."""

import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from backend.app.vee.guide_match import answer
from scripts.vee_rag_index import digest
from scripts.vee_v1.audit import AUDIT
from scripts.vee_v1.data import HERE, load_catalog, read_pinned, read_questions
from scripts.vee_v1.library import GuideScope, library
from scripts.vee_v1.references import Reading
from scripts.vee_v1.release import current_catalog, current_deny

SELECTION = "284db2214239850719402a07fe1d6419765c7bcf151b43a1262d2d733bba4c85"
PROBES = "516c4ba36f3b43d6698b0cca99eb4e55386a5f8dfb4bf53ec35441aae0ff0789"
STATIC = {
    "/": ("index.html", "text/html"),
    "/guide.css": ("guide.css", "text/css"),
    "/guide.js": ("guide.js", "text/javascript"),
}
POLICY = (
    "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
    "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)
GONE = {"status": "UNAVAILABLE"}


class Guides:
    def __init__(self, deny=current_deny):
        self.deny = deny
        self.catalog = library()
        self.probe_catalog = current_catalog()
        self.search = GuideScope(self.catalog)
        self.sample_catalog = load_catalog()
        report = json.loads(
            (HERE.parents[1] / "reports" / "vee-v1-selection.json").read_text(
                encoding="utf8"
            )
        )
        live = json.loads(
            (HERE.parents[1] / "reports" / "vee-v1-live.json").read_text(
                encoding="utf8"
            )
        )
        if digest(report) != SELECTION or digest(live) != PROBES:
            raise ValueError("UNVERIFIED_MEASUREMENTS")
        self.samples = {row["id"]: row for row in report["answers"] + live["probes"]}
        self.questions = {q["id"]: q["text"] for q in read_questions()}
        self.questions.update(
            {
                "q_" + digest(q["text"])[:12]: q["text"]
                for q in read_pinned("audit.json", AUDIT)
            }
        )

    def _release(self, row):
        return self.probe_catalog if "total_ms" in row else self.sample_catalog

    def _permitted(self, row, blocked):
        keys = set(row.get("candidates", []))
        if row.get("local"):
            keys.add(row["local"])
        return all(self._release(row).available(k, blocked) for k in keys)

    def listing(self):
        blocked = self.deny()
        cards = [
            {"id": k, "title": card["title"], "topic": card["topic"]}
            for k, card in self.catalog.cards.items()
            if self.catalog.available(k, blocked)
        ]
        if not cards:
            return GONE
        return {
            "status": "READY",
            "version": self.catalog.data["version"],
            "checked": self.catalog.data["checked_on"],
            "expires": self.catalog.data["expires_on"],
            "cards": cards,
            "samples": [
                {
                    "id": k,
                    "text": self.questions[k],
                    "reason": row["reason"],
                    "live": "total_ms" in row,
                }
                for k, row in self.samples.items()
                if self._permitted(row, blocked)
            ],
        }

    def request(self, route, body):
        if not isinstance(body, dict):
            raise TypeError
        if route == "/ask" and set(body) == {"text"}:
            return answer(self.search, body["text"], self.deny)
        if set(body) != {"id"} or type(body["id"]) is not str:
            raise ValueError
        key = body["id"]
        if route == "/guide":
            if not self.catalog.available(key, self.deny()):
                return GONE
            card = self.catalog.render(key, self.deny())
            return {"status": "BROWSE", "answer": card} if card else GONE
        if route != "/sample":
            raise ValueError
        row = self.samples.get(key)
        if not row or not self._permitted(row, self.deny()):
            return GONE
        trial = {
            k: row[k]
            for k in ("called", "reason", "elapsed_ms", "paid_input", "paid_output")
        }
        catalog = self._release(row)
        trial["passages"] = [
            catalog.cards[k]["title"] for k in row.get("candidates", [])
        ]
        if "total_ms" in row:
            trial.update(
                {k: row[k] for k in ("total_ms", "first_local_ms", "embedding_ms")}
            )
            trial["local_title"] = catalog.cards[row["local"]]["title"]
        out = {"status": "RECORDED", "trial": trial}
        # Never display a discarded or late generation, even if its ID was correct.
        if row["reason"] == "GROUNDED":
            card = catalog.render(row["selected"], self.deny())
            if not card:
                return GONE
            out["answer"] = card
        return out if self._permitted(row, self.deny()) else GONE


class Handler(BaseHTTPRequestHandler):
    server_version = "Vee"
    sys_version = ""
    timeout = 6

    def log_message(self, *args):
        # Even invalid paths and error bodies should not be logged.
        pass

    def send_error(self, code, message=None, explain=None):
        self.reply({"status": "INVALID_REQUEST"}, code)

    def reply(self, data, code=200, media="application/json"):
        if not isinstance(data, bytes):
            data = json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf8")
        self.send_response(code)
        self.send_header("Content-Type", media + "; charset=utf-8")
        self.send_header("Content-Security-Policy", POLICY)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def safe_host(self):
        target = f"127.0.0.1:{self.server.server_port}"
        return (
            self.headers.get_all("Host") == [target]
            and self.headers.get_all("Origin", []) in ([], ["http://" + target])
            and self.headers.get("Sec-Fetch-Site", "none") in {"same-origin", "none"}
        )

    def do_GET(self):
        if not self.safe_host():
            return self.send_error(403)
        if self.path in STATIC:
            name, media = STATIC[self.path]
            return self.reply((HERE / name).read_bytes(), media=media)
        if self.path != "/catalog":
            return self.send_error(404)
        try:
            data = self.server.guides.listing()
        except (OSError, ValueError):
            return self.reply(GONE, 503)
        self.reply(data)

    def do_POST(self):
        if not self.safe_host():
            return self.send_error(403)
        if self.path not in {"/ask", "/sample", "/guide"}:
            return self.send_error(404)
        if self.headers.get_content_type() != "application/json":
            return self.send_error(415)
        if (
            self.headers.get("Transfer-Encoding")
            or len(self.headers.get_all("Content-Length", [])) != 1
        ):
            return self.send_error(400)
        try:
            length = int(self.headers["Content-Length"])
            if not 0 < length <= 3072:
                return self.send_error(413)
            body = json.loads(self.rfile.read(length).decode("utf8"))
            data = self.server.guides.request(self.path, body)
            if data.get("answer"):
                data = self.server.reading.attach(data, self.server.guides.deny())
        except (ValueError, RecursionError, TypeError):
            return self.send_error(400)
        except OSError:
            return self.reply(GONE, 503)
        return self.reply(data)


class Server(ThreadingHTTPServer):
    def __init__(self, port, deny=current_deny):
        self.guides = Guides(deny)
        self.reading = Reading(self.guides.catalog)
        super().__init__(("127.0.0.1", port), Handler)

    def handle_error(self, request, client_address):
        # A disconnected or malformed request must not produce a body traceback.
        pass


if __name__ == "__main__":
    os.environ.pop("GEMINI_API_KEY", None)
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8791)
    with Server(parser.parse_args().port) as app:
        print(f"Vee V1 http://127.0.0.1:{app.server_port}/", flush=True)
        app.serve_forever()
