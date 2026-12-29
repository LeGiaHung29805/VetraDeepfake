"""Offline test harness. The live release is closed. No prompts from the HTTP client."""

from concurrent.futures import Future
from dataclasses import replace
from secrets import token_urlsafe
from time import perf_counter

from backend.app.vee.gemini import ProviderError

from ..latency.runtime import LIMIT, LITE, LITE_VERSION, charge, ms, wire_key
from ..pairs import digest, require
from ..provider import candidate, decode, usage
from .experiment import project
from .focus import TRIAL, check_rights, request
from .selection import local_patch, proposal, shortlist


def trial(server, book, client, allow, kb, row, arm):
    server.once = token_urlsafe()
    server.result = Future()
    watcher = server.io.submit(server.handle_request)
    start = perf_counter()
    consumer = server.io.submit(server._receive, server.once)
    try:
        item = project(row, kb)
        local = item.answer()
        outcome = {
            "policy": item.policy,
            "action": item.action,
            "rule": item.rule,
            "lookup": bool(item.query),
            "outcome": "LOCAL" if item.cards else "ABSTAIN",
        }

        def deliver(view, lines):
            check_rights()
            require(all(c.permit("local") for c in view.cards), "DENIED")
            result = view.display(lines)
            outcome.update(display=digest(result["sentences"]), claims=result["claims"])
            server.result.set_result(result)

        if arm == "patch":
            view = replace(item, cards=local_patch(item))
            deliver(view, view.answer())
            outcome["outcome"] = "PATCH" if view.cards else "ABSTAIN"
        if arm == "lite":
            refs = shortlist(item)
            raw = request(item, refs)
            key = wire_key(LITE, raw)
            ref, step, expected, hold = allow
            require((row.ref, "G3", key) == (ref, step, expected), "DRIFT")
            task = digest([TRIAL, row.ref, "G3"])
            d = {
                "kind": "LIVE",
                "wire": key,
                "id": row.ref,
                "model": LITE,
                "pool": [c.topic for c in refs.values()],
            }
            book.begin(task, "G3", hold, key)
            state, paid = "REJECTED", None
            try:
                future = server.io.submit(
                    client.generate, LITE, raw, False, start + LIMIT
                )
                try:
                    response, metrics = future.result(
                        timeout=max(0, start + LIMIT - perf_counter())
                    )
                except TimeoutError:
                    deliver(item, local)
                    response, metrics = future.result()
                d.update(metrics)
                reply = decode(response, 65536)
                d["usage"] = u = usage(reply, LITE)
                paid = charge(LITE, u["input"], u["output"])
                require(
                    reply.get("modelVersion")
                    in {None, LITE, LITE_VERSION, "gemini-" + LITE_VERSION},
                    "MODEL_DRIFT",
                )
                d["response_digest"] = digest(reply)
                check_rights()
                chosen = proposal(item, refs, candidate(reply, "G3"))
                lines = chosen.answer()
                d["proposal"] = [c.topic for c in chosen.cards]
                if not server.result.done() and perf_counter() - start < LIMIT:
                    deliver(chosen, lines)
                    state = "SUCCEEDED"
                    outcome["outcome"] = "SELECT" if chosen.cards else "DECLINE"
                else:
                    d["error"] = "DEADLINE"
            except ProviderError as exc:
                d["error"] = str(exc)
                if d["error"] in {"TIMEOUT", "TRANSPORT_ERROR"}:
                    state = "UNKNOWN_SENT"
            except (
                ValueError,
                TypeError,
                KeyError,
                AttributeError,
                IndexError,
                OverflowError,
            ) as exc:
                d["error"] = (
                    "MODEL_DRIFT" if str(exc) == "MODEL_DRIFT" else "INVALID_RESPONSE"
                )
            if state != "SUCCEEDED":
                outcome["outcome"] = "FALLBACK"
            if not server.result.done():
                deliver(item, local)
            d["display"] = outcome["display"]
            d["ready_ms"] = ms(perf_counter() - start)
            book.end(task, state, d, paid)
        if not server.result.done():
            deliver(item, local)
    finally:
        if not server.result.done():
            server.result.set_result(None)
    arrived, proof = consumer.result(timeout=6)
    watcher.result(timeout=6)
    require(proof == outcome["display"], "DISPLAY_CHANGED")
    outcome["ms"] = ms(arrived - start)
    return outcome
