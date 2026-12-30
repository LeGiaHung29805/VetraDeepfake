"""The 007 provider contract on a made-up, isolated in-memory card set.

These tests never acquire credentials or read the live catalog, labels or outbox.
"""

from dataclasses import replace
from time import perf_counter
from types import SimpleNamespace

import pytest

from backend.app.vee.gemini import ProviderError

from . import owner_provider as adapter
from .evidence007 import engine, gate, study
from .latency.runtime import LITE, wire_key
from .owner_plan import RUN
from .pairs import digest, dump
from .provider import embedding, wire_id
from .retrieve import search_text
from .test_screen_evidence import case


class Log:
    def __init__(self):
        self.rows = []

    def record(self, phase, reason, status="OK", **details):
        self.rows.append((phase, reason, status, details))


@pytest.mark.parametrize(
    "outcome",
    ["proof", "empty", "invalid", "rate", "changed", "revoked", "stale", "late"],
)
def test_observed_protocol(tmp_path, monkeypatch, outcome):
    monkeypatch.setattr(adapter, "HOME", tmp_path)
    monkeypatch.setitem(study.POLICY, "expires", "2099-01-01T00:00:00+00:00")
    item = case("Người gửi lời mời chiếu tháp chuông là ai, tra ở mục nào?")
    item = replace(
        item, pool=tuple(replace(c, grants=c.grants | {"display"}) for c in item.pool)
    )
    code = item.row.ref
    # The fake embedding puts origin first. The model can only send an opaque alias.
    vector = [1.0] + [0.0] * 767
    other = [0.0, 1.0] + [0.0] * 766
    similarity = {c.topic: float(c.aspect == "origin") for c in item.pool}
    options = study.refs(gate.shortlist(item, gate.order(item, similarity)))
    indices = [k for k, v in options.items() if v.aspect == "origin"]
    expected = options[indices[0]]
    eb = embedding(search_text(item.query))
    gen = adapter.Observed.selection_message(item, options)
    plan = {
        "run": RUN,
        "allow": {
            code + "/EMB": {wire_id("EMB", eb): 120},
            code + "/G3": {wire_key(LITE, gen): 150},
        },
    }
    trace = Log()
    current = [True]
    sent_steps = []

    def embed(body, *, deadline, before_send, sent):
        assert body == eb
        if outcome == "changed":
            current[0] = False
        before_send()
        sent()
        sent_steps.append("EMB")
        if outcome == "rate":
            raise ProviderError("HTTP_429")
        return dump(
            {"embedding": {"values": vector}, "usageMetadata": {"totalTokenCount": 7}}
        ), {}

    def complete(model, body, fresh, deadline, *, before_send, sent):
        assert body == gen and not fresh
        before_send()
        sent()
        sent_steps.append("G3")
        ids = {"invalid": ["s9"], "empty": []}.get(outcome, indices)
        if outcome == "stale":
            current[0] = False
        if outcome == "revoked":
            (tmp_path / "revoked").touch()
        if outcome == "late":
            monkeypatch.setattr(adapter, "perf_counter", lambda: deadline + 1)
            monkeypatch.setattr(
                engine,
                "perf_counter",
                lambda: deadline + 1,
            )
        part = {"text": dump({"ids": ids}).decode()}
        return dump(
            {
                "candidates": [{"finishReason": "STOP", "content": {"parts": [part]}}],
                "usageMetadata": {"promptTokenCount": 31, "totalTokenCount": 36},
            }
        ), {}

    obj = SimpleNamespace(
        plan=plan,
        root=tmp_path,
        pin=digest(plan),
        catalog=SimpleNamespace(item=lambda stage, ref: item),
        index={
            c.topic: (digest(c.frozen()), vector if c.aspect == "origin" else other)
            for c in item.pool
        },
        embed=None,
        lite=SimpleNamespace(generate=complete, embed=embed),
        available=lambda: True,
        stopped=False,
    )
    obj.journal = lambda: adapter.GeminiOwner.journal(obj)
    result = adapter.GeminiOwner.lookup(
        obj, "NOT_STARTED", code, lambda: current[0], trace, perf_counter() + 10
    )
    with obj.journal() as book:
        rows = book.rows()
        halt = book.settings()["halt"]
    reasons = [r[1] for r in trace.rows]
    assert len(sent_steps) == reasons.count("DISPATCHED")
    assert len(rows) == reasons.count("RESERVED")
    if outcome == "proof":
        assert (
            result.reason == "SUPPORTED"
            and result.sources[0].excerpt == expected.lines[0]
        )
        assert result.sources[0].reference == expected.key
        assert reasons[-1] == "RAG_GROUNDED"
        assert [r[3]["tenths_micro_usd"] for r in trace.rows if r[1] == "RECORDED"] == [
            14,
            218,
        ]
        assert [r[3]["candidates"] for r in trace.rows if r[0] == "DENSE"] == [5]
        # The durable uniqueness check still holds after all in-process locks vanish.
        second = adapter.GeminiOwner.lookup(
            obj, "NOT_STARTED", code, lambda: True, trace, perf_counter() + 10
        )
        assert not second.sources and sent_steps == ["EMB", "G3"]
    else:
        assert not result.sources
        if outcome == "changed":
            assert not sent_steps and result.reason == "STALE"
        if outcome == "rate":
            assert (
                sent_steps == ["EMB"]
                and obj.stopped
                and halt == "HTTP_429"
                and "RAG_RATE_LIMIT" in reasons
            )
        if outcome == "stale":
            assert result.reason == "STALE"
        if outcome == "revoked":
            assert result.reason == "UNAVAILABLE"
        if outcome == "empty":
            assert result.reason == "NO_SUPPORT" and "RAG_MODEL_ABSTAIN" in reasons
        if outcome == "invalid":
            assert result.reason == "UNAVAILABLE" and "RAG_MALFORMED" in reasons
        if outcome == "late":
            assert result.reason == "TIMEOUT" and "RAG_LATE" in reasons


def test_reverse_pair_uses_alias_not_model_order():
    item = case("Tên người mời và người sẽ xem ở đâu?")
    pair = tuple(
        sorted(
            (
                replace(c, grants=c.grants | {"display"})
                for c in item.pool
                if c.aspect in {"origin", "recipient"}
            ),
            key=lambda c: c.key,
            reverse=True,
        )
    )
    a, b = pair
    lines = replace(item, cards=pair).answer()
    proof = adapter.checked_sources(pair, lines)
    assert [(s.reference, s.excerpt) for s in proof] == [
        (b.key, b.lines[0]),
        (a.key, a.lines[0]),
    ]
    for forged in (
        [lines[1]] * 2,
        [lines[0] | {"text": a.lines[0]}, lines[1]],
        [lines[0] | {"refs": ["a7"]}, lines[1]],
        lines[:1],
    ):
        with pytest.raises(ValueError, match="UNSUPPORTED_SOURCE"):
            adapter.checked_sources(pair, forged)
    with pytest.raises(ValueError, match="UNSUPPORTED_SOURCE"):
        adapter.checked_sources((replace(a, grants=a.grants - {"display"}), b), lines)
