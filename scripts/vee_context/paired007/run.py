"""Single-use localhost trial. The server cannot accept prompts or spend credits."""

import os
from concurrent.futures import Future
from getpass import getpass
from secrets import token_urlsafe
from time import perf_counter, sleep

from backend.app.vee.gemini import ContextGemini, ProviderError

from ..latency.loopback import Local
from ..latency.runtime import LIMIT, LITE, Call, Transport, measure, ms
from ..ledger import Journal
from ..pairs import digest, exclusive, read, require
from ..provider import (
    EMBED,
    check_model,
    decode,
    embedding,
    normalized,
    price,
    usage,
    wire_id,
)
from ..retrieve import search_text
from .experiment import RUN, project, rankings, retrieved
from .plan import BUDGET, HOME, data, documents, manifest, permitted


class Batch:
    def __init__(self, book, plan, embed, lite):
        self.book = book
        self.embed = embed
        self.lite = lite
        self.calls = {
            (ref, op): (key, amount) for ref, op, key, amount in plan["allow"]
        }
        self.vectors = {}

    def begin(self, ref, op, key):
        permitted("embed" if op == "EMB" else "generate")
        wire, amount = self.calls[ref, op]
        require(wire == key, "WIRE_CHANGED")
        task = digest([RUN, ref, op])
        self.book.begin(task, op, amount, key)
        return task

    def vector(self, ref, text, kind, *, io=None, deadline=None, timeout=None):
        body = embedding(text)
        wire = wire_id("EMB", body)
        task = self.begin(ref, "EMB", wire)
        d = {
            "id": ref,
            "kind": "LIVE",
            "input_kind": kind,
            "wire": wire,
            "model": EMBED,
        }
        state, paid, value = "REJECTED", None, None
        t0 = perf_counter()
        try:
            # Only network I/O can cross the SQLite owner's thread boundary.
            if io is None:
                raw = self.embed.request(EMBED, body)
            else:
                future = io.submit(self.embed.request, EMBED, body)
                try:
                    raw = future.result(timeout=max(0, deadline - perf_counter()))
                except TimeoutError:
                    timeout()
                    raw = future.result()
            d["network_ms"] = ms(perf_counter() - t0)
            response = decode(raw, 65536)
            d["usage"] = u = usage(response, EMBED)
            paid = price(EMBED, u["input"])
            require(
                response.get("modelVersion") in {None, EMBED, "2", "gemini-2"},
                "MODEL_DRIFT",
            )
            permitted("embed")
            value = normalized(response["embedding"]["values"])
            d["response_digest"] = digest(response)
            d["vector_digest"] = digest(value)
            exclusive(HOME / "private" / (wire + ".json"), value)
            state = "SUCCEEDED"
        except ProviderError as exc:
            d["error"] = str(exc)
            if d["error"] in {"TIMEOUT", "TRANSPORT_ERROR"}:
                state = "UNKNOWN_SENT"
        except (
            ValueError,
            TypeError,
            IndexError,
            KeyError,
            AttributeError,
            OverflowError,
        ) as exc:
            d["error"] = (
                "MODEL_DRIFT" if str(exc) == "MODEL_DRIFT" else "INVALID_VECTOR"
            )
        d["ready_ms"] = ms(perf_counter() - t0)
        self.book.end(task, state, d, paid)
        return value, d["ready_ms"]

    def index(self, kb):
        for card, text in zip(kb, documents(kb), strict=True):
            value, _ = self.vector(card.key, text, "document")
            require(value and card.permit("index"), "INDEX_FAILURE")
            self.vectors[text] = value

    def lookup(self, local, item, start, wave, record, deliver):
        text = search_text(item.query)

        def expire():
            record["outcome"] = "LATE_EMBEDDING"
            deliver(None)

        value, record["embed_ms"] = self.vector(
            item.row.ref,
            text,
            "query",
            io=local.io,
            deadline=start + LIMIT,
            timeout=expire,
        )
        if record["outcome"] == "LATE_EMBEDDING":
            return
        if not value:
            record["outcome"] = "EMBED_ERROR"
            return
        permitted("local")
        ordered, raw = rankings(item, self.vectors | {text: value})
        record["ranks"] = ordered
        record["scores"] = raw
        if not item.cards:
            record["outcome"] = "LOCAL_ABSTAIN"
            return
        if not retrieved(item, ordered["R4"]):
            record["outcome"] = "INCOMPLETE_TOP3"
            return
        if perf_counter() >= start + LIMIT:
            record["outcome"] = "LATE_RETRIEVAL"
            return
        call = Call.prepare(item.case(wave), "lite")
        task = self.begin(item.row.ref, "G4a", call.wire)

        def live():
            permitted("generate")
            return item.row.signals, ()

        state, d, paid = measure(
            call, self.lite, local.io, live, deliver, started=start
        )
        d.update(kind="LIVE", id=item.row.ref)
        self.book.end(task, state, d, paid)
        record["outcome"] = (
            "LITE" if state == "SUCCEEDED" else d.get("error", "REJECTED")
        )
        record["generation_ms"] = d.get("network_ms")
        record["generation"] = task
        if state == "SUCCEEDED":
            require(d["proof"] == record["received"], "WRONG_RESPONSE")


def trial(local, batch, row, kb, wave, arm):
    """Start the timer before projection. Include local HTTP consumption, not UI paint."""
    local.once = token_urlsafe()
    local.result = Future()
    watcher = local.io.submit(local.handle_request)
    start = perf_counter()
    consumer = local.io.submit(local._receive, local.once)
    try:
        item = project(row, kb)
        fallback = item.answer()
        d = {
            "policy": item.policy,
            "action": item.action,
            "rule": item.rule,
            "lookup": bool(item.query),
            "ranks": {},
            "outcome": "LOCAL"
            if item.cards
            else "ABSTAIN"
            if item.query
            else row.state.upper(),
        }

        def deliver(reply):
            permitted("display")
            require(all(c.permit("local") for c in item.cards), "REVOKED")
            sentences = reply["sentences"] if reply else fallback
            message = item.display(sentences)
            d["received"] = digest(sentences)
            d["display"] = digest(message["sentences"])
            d["claims"] = message["claims"]
            d["variants"] = [
                next(c.lines.index(s["text"]) for c in item.cards if c.topic == t)
                for t, s in zip(message["claims"], sentences, strict=True)
            ]
            local.result.set_result(message)

        if arm == "lite" and item.query:
            batch.lookup(local, item, start, wave, d, deliver)
        if not local.result.done():
            deliver(None)
    finally:
        if not local.result.done():
            local.result.set_result(None)
    arrived, proof = consumer.result(timeout=6)
    watcher.result(timeout=6)
    require(proof == d["display"], "WRONG_DISPLAY")
    d["ms"] = ms(arrived - start)
    return d


def rows_all(waves):
    return (r for wave in waves for r in wave)


def execute(pin):
    require(
        not os.getenv("CI")
        and os.getenv("VETRA_CONTEXT_LAB") == "1"
        and os.getenv("VETRA_007_CREDIT") == "1",
        "DISABLED",
    )
    plan = read(HOME / "plan.json")
    require(digest(plan) == pin == digest(manifest()), "PLAN_CHANGED")
    kb, waves = data()
    counts = [sum(c[1] == step for c in plan["allow"]) for step in ("G4a", "EMB")]
    require(
        not (HOME / "started.json").exists() and not (HOME / "outbox.sqlite3").exists(),
        "SEALED",
    )
    key = getpass("Credential (hidden) ").strip()
    os.environ["GEMINI_API_KEY"] = key
    embed = ContextGemini()
    lite = Transport(key)
    del key
    try:
        meta = decode(embed.request(EMBED), 65536)
        check_model(EMBED, meta)
        versions = {EMBED: digest(meta), LITE: lite.metadata(LITE)}
        exclusive(HOME / "started.json", {"pin": pin, "versions": versions})
        with (
            Journal(
                HOME,
                run=RUN,
                pin=pin,
                budget=BUDGET,
                generation=counts[0],
                embedding=counts[1],
            ) as book,
            Local() as local,
        ):
            batch = Batch(book, plan, embed, lite)
            batch.index(kb)
            print("index", book.status(), flush=True)
            for wave, rows in enumerate(waves, 1):
                if wave > 1:
                    lite.close()
                    sleep(12)
                for i, row in enumerate(rows):
                    arms = ["v2", "lite"] if i % 2 == 0 else ["lite", "v2"]
                    out = {"id": row.ref, "wave": wave, "first": arms[0]}
                    for arm in arms:
                        out[arm] = trial(local, batch, row, kb, wave, arm)
                    require(
                        out["v2"]["policy"] == out["lite"]["policy"], "DECISION_DRIFT"
                    )
                    exclusive(HOME / "pairs" / (row.ref + ".json"), out)
                    if i % 6 == 5:
                        print(wave, i + 1, book.status(), flush=True)
                    require(not book.status()["halt"], "HALTED")
            exclusive(
                HOME / "closed.json",
                {
                    "pin": pin,
                    "receipt": digest(book.rows()),
                    "pairs": digest(
                        [
                            read(HOME / "pairs" / (r.ref + ".json"))
                            for r in rows_all(waves)
                        ]
                    ),
                },
            )
    finally:
        lite.close()
