"""On localhost, only the owner thread may reserve and finalize a precommitted task."""

from concurrent.futures import Future
from dataclasses import replace
from secrets import token_urlsafe
from time import perf_counter

from backend.app.vee.gemini import ProviderError

from ..latency.runtime import LITE, LITE_VERSION, charge, ms, wire_key
from ..paired007.selection import local_patch
from ..pairs import digest, exclusive, require
from ..provider import (
    EMBED,
    candidate,
    decode,
    embedding,
    normalized,
    price,
    usage,
    wire_id,
)
from ..retrieve import cosine, reranked, search_text
from . import gate, screen_context
from .study import LIMIT, PREVIOUS_FILTER, message, passages, permit, refs, require_open
from .views import project


class Runner:
    selection_message = staticmethod(message)
    check_selection = staticmethod(screen_context.checked)
    comparison_key = PREVIOUS_FILTER

    def __init__(self, root, plan, book, embed, lite):
        self.root = root
        self.plan = plan
        self.book = book
        self.embed = embed
        self.lite = lite
        self.index = {}

    def _fetch(self, step, body, deadline):
        if step == "EMB":
            start = perf_counter()
            raw = self.embed.request(EMBED, body)
            return raw, {"network_ms": ms(perf_counter() - start)}
        return self.lite.generate(LITE, body, False, deadline)

    def request(self, ref, step, body, *, io, options=None, deadline=None, expire=None):
        is_vector = step == "EMB"
        purpose = "embed" if is_vector else "generate"
        model = EMBED if is_vector else LITE
        require_open(self.plan["run"].removeprefix("guard-"))
        permit(self.root, purpose)
        wire = wire_id(step, body) if is_vector else wire_key(LITE, body)
        task = digest([self.plan["run"], ref, step])
        hold = self.plan["allow"].get(ref + "/" + step, {}).get(wire)
        require(hold, "UNREGISTERED")
        self.book.begin(task, step, hold, wire)
        data = {"kind": "LIVE", "id": ref, "model": model, "wire": wire}
        state, value, paid = "REJECTED", None, None
        start = perf_counter()
        try:
            future = io.submit(self._fetch, step, body, deadline)
            try:
                raw, metrics = future.result(
                    timeout=max(0, deadline - perf_counter()) if deadline else None
                )
            except TimeoutError:
                expire()
                # Never submit again. Settle usage on the very same future.
                raw, metrics = future.result()
            data.update(metrics)
            reply = decode(raw, 65536)
            u = data["usage"] = usage(reply, model)
            paid = (
                price(EMBED, u["input"])
                if is_vector
                else charge(LITE, u["input"], u["output"])
            )
            version = "2" if is_vector else LITE_VERSION
            require(
                reply.get("modelVersion")
                in {None, model, version, "gemini-" + version},
                "MODEL_DRIFT",
            )
            data["response_digest"] = digest(reply)
            permit(self.root, purpose)
            if is_vector:
                value = normalized(reply["embedding"]["values"])
                exclusive(self.root / "vectors" / (wire + ".json"), value)
                data["vector"] = digest(value)
            else:
                keys = reranked(candidate(reply, "G3"), options)
                value = tuple(options[k] for k in keys)
                data["candidates"] = [c.topic for c in options.values()]
                data["proposal"] = [c.topic for c in value]
            state = "SUCCEEDED"
        except ProviderError as exc:
            data["error"] = str(exc)
            if data["error"] in {"TIMEOUT", "TRANSPORT_ERROR"}:
                state = "UNKNOWN_SENT"
        except (
            TypeError,
            ValueError,
            IndexError,
            KeyError,
            AttributeError,
            OverflowError,
            RecursionError,
        ) as exc:
            data["error"] = (
                str(exc)
                if str(exc)
                in {
                    "MODEL_DRIFT",
                    "DENIED",
                    "RIGHTS_DENIED",
                    "INCOMPLETE",
                    "INVALID_RANK",
                    "SCHEMA",
                    "INVALID_VECTOR",
                    "INVALID_USAGE",
                }
                else "INVALID_RESPONSE"
            )
        data["elapsed_ms"] = ms(perf_counter() - start)
        self.book.end(task, state, data, paid)
        return value if state == "SUCCEEDED" else None

    def build(self, kb, io):
        permit(self.root, "index")
        for card, text in zip(kb, passages(kb), strict=True):
            require(card.permit("embed") and card.permit("index"), "DENIED")
            v = self.request(card.key, "EMB", embedding(text), io=io)
            require(v is not None, "INDEX_FAILED")
            self.index[card.topic] = (digest(card.frozen()), v)

    def combine(self, io, item, record, deadline, emit, live, *, on_dense=None):
        def expired():
            if not record.get("display"):
                emit((), [], "TIMEOUT")

        def open_view():
            if perf_counter() >= deadline:
                expired()
                return False
            current, denied = live()
            if current != item.policy or any(c.family in denied for c in item.pool):
                emit((), [], "STALE")
                return False
            gate.authorized(item, denied)
            return True

        if not open_view():
            return
        ref = item.row.ref
        vector = self.request(
            ref,
            "EMB",
            embedding(search_text(item.query)),
            io=io,
            deadline=deadline,
            expire=expired,
        )
        if not open_view():
            return
        if vector is None:
            emit((), [], "EMBED_ERROR")
            return
        dense_start = perf_counter()
        similarity = {}
        for card in item.pool:
            pin, indexed = self.index[card.topic]
            require(pin == digest(card.frozen()), "INDEX_CHANGED")
            similarity[card.topic] = cosine(vector, indexed)
        ranked = gate.order(item, similarity)
        record["ranked"] = [c.topic for c in ranked]
        record["dense"] = similarity
        selected = gate.shortlist(item, ranked)
        record["shortlist"] = [c.topic for c in selected]
        if on_dense is not None:
            on_dense(dense_start, len(selected))
        options = refs(selected)
        body = self.selection_message(item, options)
        if not open_view():
            return
        proposed = self.request(
            ref, "G3", body, io=io, options=options, deadline=deadline, expire=expired
        )
        if not open_view():
            return
        if proposed is None:
            emit((), [], "MODEL_ERROR")
            return
        record["raw"] = [c.topic for c in proposed]
        # Both filters see the same live proposal. The previous version is
        # a counterfactual only. Never display it or send the request twice.
        previous, verdict = self.check_selection(item, similarity, proposed)
        record[self.comparison_key] = previous.reason
        if not open_view():
            return
        lines = gate.render(item, verdict, *live())
        by_topic = {c.topic: c for c in proposed}
        chosen = tuple(by_topic[t] for t in verdict.topics)
        if open_view():
            emit(chosen, lines, verdict.reason)


def trial(server, batch, kb, row, arm, authority=None):
    """End-to-end timer includes V2, query embedding, ranking, Lite, checks, local HTTP read."""
    require(arm in {"v2", "accents", "guarded"}, "INVALID_ARM")
    server.once = token_urlsafe()
    server.result = Future()
    watcher = server.io.submit(server.handle_request)
    start = perf_counter()
    client = server.io.submit(server._receive, server.once)
    try:
        item = project(row, kb)
        live = authority or (lambda: (item.policy, ()))
        d = {
            "policy": item.policy,
            "action": item.action,
            "rule": item.rule,
            "lookup": gate.ready(item),
        }

        def emit(cards, lines, reason):
            require(not server.result.done(), "MULTIPLE_RESPONSES")
            current, denied = live()
            if cards and (
                current != item.policy
                or any(not c.permit("local", denied) for c in cards)
            ):
                cards, lines, reason = (), [], "STALE"
            if cards and arm == "guarded" and perf_counter() >= start + LIMIT:
                cards, lines, reason = (), [], "TIMEOUT"
            if cards:
                permit(batch.root, "display")
            result = replace(item, cards=cards).display(lines)
            if not cards and arm == "guarded" and item.action == "VERIFY":
                result["sentences"].append(
                    "Mình chưa đủ căn cứ để chỉ đúng mục cho toàn bộ yêu cầu này."
                )
            d.update(
                reason=reason,
                claims=result["claims"],
                display=digest(result["sentences"]),
            )
            server.result.set_result(result)

        if not gate.ready(item):
            emit((), [], row.state.upper() if row.state != "ok" else "BLOCK")
        elif arm != "guarded":
            cards = item.cards if arm == "v2" else local_patch(item)
            emit(
                cards,
                replace(item, cards=cards).answer(),
                "LOCAL" if cards else "ABSTAIN",
            )
        else:
            batch.combine(server.io, item, d, start + LIMIT, emit, live)
    finally:
        if not server.result.done():
            server.result.set_result(None)
    arrived, proof = client.result(timeout=6)
    watcher.result(timeout=6)
    require(proof == d["display"], "WRONG_DISPLAY")
    d["ms"] = ms(arrived - start)
    return d
