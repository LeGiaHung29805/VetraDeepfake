"""python -m scripts.vee_rag [run|serve|score]. Only the synthetic edu-vi-v1 corpus."""

import argparse
import json
import math
import os
import re
import statistics
import threading
import time
from collections import Counter
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from backend.app.vee.gemini import DIM, EMBEDDING, Gemini, ProviderError
from backend.app.vee.rag_pilot import INSTRUCTION, SCHEMA, answer
from scripts.vee_rag_eval import corpus, evaluate
from scripts.vee_rag_index import (
    CACHE,
    VERSION,
    digest,
    index,
    inputs,
    query_text,
    save,
)

PAGE = Path(__file__).with_name("vee_rag_demo.html")
PIN = "f0141ee17aa1753485b153bf9c85f040c1e660fd0c1d6e9fb92a0e626d6b4f34"


def stats(samples):
    if not samples:
        return None
    ordered = sorted(samples)
    return {
        "n": len(samples),
        "p50_ms": statistics.median(ordered),
        "p95_ms": ordered[math.ceil(0.95 * len(samples)) - 1],
    }


def totals(rows):
    calls = [r for r in rows if r["called"]]
    grounded = [r for r in calls if r["status"] == "GROUNDED"]
    good = [r for r in grounded if r["relevant_citations"]]
    metered = [r["usage"] for r in calls if r["usage"].get("input_tokens") is not None]
    return {
        "cases": len(rows),
        "calls": len(calls),
        "statuses": dict(Counter(r["status"] for r in rows)),
        "reasons": dict(Counter(r["reason"] for r in rows)),
        "grounded": len(grounded),
        "relevant": len(good),
        "metered": len(metered),
        "generation_latency": stats(
            [r["usage"].get("generation_ms", r["usage"]["latency_ms"]) for r in calls]
        ),
        "query_embedding_latency": stats(
            [r["usage"]["embedding_ms"] for r in calls if "embedding_ms" in r["usage"]]
        ),
        "e2e_latency": stats(
            [
                r["usage"]["latency_ms"]
                for r in rows
                if r["action"] == "VERIFY" and "embedding_ms" in r["usage"]
            ]
        ),
        "input_tokens": sum(
            x.get("generation_input_tokens", x.get("input_tokens")) or 0
            for x in metered
        ),
        "live_embedding_tokens": sum(
            r["usage"].get("embedding_tokens") or 0 for r in rows
        ),
        "live_embedding_cost_usd": round(
            sum(r["usage"].get("embedding_cost_usd") or 0 for r in rows), 9
        ),
        "output_tokens": sum(x["output_tokens"] for x in metered),
        "thinking_tokens": sum(x["thinking_tokens"] for x in metered),
        "cost_usd": round(
            sum(x.get("generation_cost_usd", x["cost_usd"]) for x in metered), 9
        )
        if metered and all(x["cost_usd"] is not None for x in metered)
        else None,
    }


class Experiment:
    def __init__(self, provider, refresh=False):
        self.docs, self.queries = corpus()
        if digest((self.docs, self.queries)) != PIN:
            raise ProviderError("UNAPPROVED_CORPUS")
        self.provider = provider
        self.cases = {
            q["id"]: {k: v for k, v in q.items() if k != "relevant"}
            for q in self.queries
        }
        self.embeddings = index(provider, refresh)
        self.vectors = self.embeddings["docs"]["vectors"]
        self.metrics, self.ranks = evaluate(
            self.docs, self.queries, self.vectors, self.embeddings["queries"]["vectors"]
        )

    def allowed(self, doc_id):
        return (
            doc_id in self.docs
            and doc_id not in os.getenv("VETRA_RAG_DENY", "").split(",")
            and not (CACHE / "withdrawn" / doc_id).exists()
        )

    def run_one(self, key, live=False):
        case = self.cases[key]
        # Offline benchmark ranks all examples independently. In the interactive
        # path PAUSE and insufficient evidence bypass even query embedding.
        rankings = self.ranks[key]
        embed = None
        start = time.perf_counter()
        if (
            live
            and case["action"] == "VERIFY"
            and not any(self.allowed(k) for k in case["eligible"])
        ):
            return answer(
                case, self.docs, {m: [] for m in rankings}, self.provider, self.allowed
            )
        if live and case["action"] == "VERIFY":
            try:
                vectors, embed = self.provider.embed([query_text(case)])
                _, fresh = evaluate(
                    self.docs,
                    [{**case, "relevant": []}],
                    self.vectors,
                    {key: vectors[0]},
                )
                rankings = fresh[key]
            except ProviderError as error:
                res = answer(
                    case,
                    self.docs,
                    {m: [] for m in rankings},
                    self.provider,
                    self.allowed,
                )
                res.update(status="FALLBACK", reason="EMBED_" + str(error))
                elapsed = round((time.perf_counter() - start) * 1000, 2)
                res["usage"] = {"embedding_ms": elapsed, "latency_ms": elapsed}
                return res
        if live and case["action"] != "VERIFY":
            rankings = {m: [] for m in rankings}
        res = answer(case, self.docs, rankings, self.provider, self.allowed)
        usage = res["usage"]
        if live:
            usage["embedding_ms"] = embed.latency_ms if embed else 0
            usage["generation_ms"] = usage.get("latency_ms")
            if embed:
                usage["embedding_tokens"] = embed.input_tokens
                usage["embedding_cost_usd"] = embed.cost_usd
                usage["generation_input_tokens"] = usage.get("input_tokens")
                usage["generation_cost_usd"] = usage.get("cost_usd")
            usage["latency_ms"] = round((time.perf_counter() - start) * 1000, 2)
            if embed:
                for field in ("input_tokens", "cost_usd"):
                    value = getattr(embed, field)
                    if (
                        value is None
                        or usage.get(field, 0) is None
                        or (res["called"] and field not in usage)
                    ):
                        usage[field] = None
                    else:
                        usage[field] = round(usage.get(field, 0) + value, 9)
            elif not res["called"]:
                usage.update(input_tokens=0, output_tokens=0, cost_usd=0)
        return res


def run(experiment, label, gap, live=False):
    if not re.fullmatch("[a-zA-Z0-9_-]{1,36}", label):
        raise ValueError("Use a unique run name")
    path = CACHE / "runs" / label / "summary.json"
    path.parent.mkdir(exist_ok=False, parents=True)
    rows = []
    report = {
        "version": VERSION,
        "query_mode": "live" if live else "batch",
        "started": datetime.now(UTC).isoformat(),
        "corpus": PIN,
        "input_digest": digest(inputs()),
        "generation": experiment.provider.generation,
        "prompt": digest([INSTRUCTION, SCHEMA]),
        "retrieval": experiment.metrics,
        "dim": DIM,
        "index": {
            k: {f: t for f, t in v.items() if f != "vectors"}
            for k, v in experiment.embeddings.items()
        },
        "rows": rows,
        "complete": False,
    }
    last = 0
    failures = 0
    for q in experiment.queries:
        if q["action"] == "VERIFY":
            time.sleep(max(0, gap - (time.monotonic() - last)))
            last = time.monotonic()
        result = experiment.run_one(q["id"], live=live)
        used = [s["id"] for s in result.pop("sources")]
        result.update(
            cited=used,
            relevant_citations=bool(used) and set(used) <= set(q["relevant"]),
            gold=q["relevant"],
        )
        rows.append(result)
        report["generation_metrics"] = totals(rows)
        save(path, report)
        if result["reason"] in {"EMBED_HTTP_429", "EMBED_HTTP_401", "EMBED_HTTP_403"}:
            break
        if result["called"]:
            reason = result["reason"]
            print(
                q["id"],
                result["status"],
                reason,
                result["usage"].get("latency_ms"),
                flush=True,
            )
            failures = failures + 1 if reason.startswith("HTTP_") else 0
            if (
                failures >= 2
                and reason not in ("HTTP_503",)
                or reason
                in (
                    "HTTP_400",
                    "HTTP_401",
                    "HTTP_403",
                    "HTTP_404",
                    "HTTP_429",
                )
            ):
                break
    report.update(
        complete=len(rows) == len(experiment.queries),
        ended=datetime.now(UTC).isoformat(),
    )
    save(path, report)
    print(label, report["complete"], report["generation_metrics"], flush=True)
    if not report["complete"] or not report["generation_metrics"]["metered"]:
        raise SystemExit(1)


def serve(exp, port):
    """Restricted local demo. No user text, URLs, arbitrary file access or external clients."""
    host = f"127.0.0.1:{port}"
    origin = f"http://{host}"
    gate = threading.BoundedSemaphore(1)
    remaining = 20
    expires = time.monotonic() + 4 * 3600

    def preferred(q):
        return (q["action"] != "VERIFY", q["rule"], q["id"])

    catalog = {
        "models": {"generation": exp.provider.generation, "embedding": EMBEDDING},
        "metrics": exp.metrics,
        "cases": [
            {k: q[k] for k in ("id", "text", "action", "rule")}
            for q in sorted(exp.cases.values(), key=preferred)
        ],
    }

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(8)

        def log_message(self, *args):
            return

        def send_body(self, value, code=200):
            html = isinstance(value, bytes)
            body = (
                value
                if html
                else json.dumps(value, ensure_ascii=False, allow_nan=False).encode()
            )
            self.send_response(code)
            self.send_header(
                "Content-Type",
                ("text/html" if html else "application/json") + "; charset=UTF-8",
            )
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
            )
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.headers.get("Host") != host:
                return self.send_body({}, 403)
            if self.path == "/":
                return self.send_body(PAGE.read_bytes())
            if self.path == "/api/cases":
                return self.send_body(catalog)
            self.send_body({}, 404)

        def do_POST(self):
            nonlocal remaining
            if (
                self.path != "/api/ask"
                or self.headers.get("Host") != host
                or self.headers.get("Origin") != origin
            ):
                return self.send_body({}, 403)
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if (
                    not 1 <= size <= 100
                    or self.headers.get_content_type() != "application/json"
                    or self.headers.get("Transfer-Encoding")
                ):
                    raise ValueError
                data = json.loads(self.rfile.read(size))
                if (
                    type(data) is not dict
                    or set(data) != {"id"}
                    or data["id"] not in exp.cases
                ):
                    raise ValueError
            except (TypeError, ValueError):
                return self.send_body({}, 400)
            key = data["id"]
            if exp.cases[key]["action"] != "VERIFY":
                return self.send_body(exp.run_one(key, live=True))
            if not gate.acquire(False):
                return self.send_body({}, 429)
            try:
                if time.monotonic() >= expires or remaining <= 0:
                    return self.send_body({}, 429)
                remaining -= 1
                self.send_body(exp.run_one(key, live=True))
            finally:
                gate.release()

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as http:
        print(origin, flush=True)
        http.timeout = 2
        while time.monotonic() < expires:
            http.handle_request()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["run", "score", "serve"])
    parser.add_argument("--label", default=datetime.now(UTC).strftime("%Y%m%d-%H%M%S"))
    parser.add_argument("--gap", type=float, default=6.2)
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument(
        "--live",
        action="store_true",
        help="Embed each VERIFY question again and measure the whole interactive path",
    )
    args = parser.parse_args()
    provider = Gemini() if args.mode != "score" else None
    # The credential is never inherited by other tools from a long-running demo.
    os.environ.pop("GEMINI_API_KEY", None)
    exp = Experiment(provider, args.refresh)
    if args.mode == "run":
        run(exp, args.label, max(1.0, args.gap), args.live)
    elif args.mode == "score":
        print(json.dumps(exp.metrics, indent=2))
    else:
        serve(exp, args.port)


if __name__ == "__main__":
    try:
        main()
    except ProviderError as exc:
        raise SystemExit(str(exc)) from None
