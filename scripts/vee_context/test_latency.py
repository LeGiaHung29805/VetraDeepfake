"""LT2. Local fault injection, never evidence of model quality."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from backend.app.vee import retrieval
from backend.app.vee.gemini import ProviderError

from . import corpus
from .generation import aliases
from .latency import plan, runtime
from .latency.cases import exercises
from .latency.loopback import Local
from .latency.report import results, stats
from .pairs import digest, dump
from .provider import decode


@pytest.fixture(autouse=True)
def frozen_fixture_time(monkeypatch):
    instant = datetime(2026, 12, 29, tzinfo=UTC)
    monkeypatch.setattr(corpus, "datetime", SimpleNamespace(now=lambda _: instant))
    monkeypatch.setattr(retrieval, "now", lambda: instant)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


@pytest.fixture
def call():
    return runtime.Call.prepare(exercises()[3], "lite")


def fake(case, alter=None):
    items = [{"refs": [k], "text": v.lines[0]} for k, v in aliases(case.cards).items()]
    if alter:
        alter(items)
    reply = {"sentences": items}
    raw = {
        "candidates": [
            {
                "finishReason": "STOP",
                "content": {"parts": [{"text": dump(reply).decode()}]},
            }
        ]
    }
    return SimpleNamespace(generate=lambda *_: (dump(raw), {"network_ms": 1}))


def run(call, client, live=None, **kw):
    output = []
    with ThreadPoolExecutor(1) as pool:
        state, record, paid = runtime.measure(
            call,
            client,
            pool,
            live or (lambda: (call.case.signals, ())),
            output.append,
            **kw,
        )
    assert paid is None and len(output) == 1
    return state, record, output[0]


@pytest.mark.parametrize("arm", runtime.ARMS)
def test_full_answers_and_hold(arm):
    pilot, arms = plan.registry()
    assert len(pilot) == 24 and len(arms[arm]) == 60
    assert sum(c.hold for c in pilot + arms[arm]) < plan.BUDGET
    call = next(c for c in arms[arm] if len(c.case.cards) == 2)
    body = runtime.payload(call.case, arm, call.case.signals)
    assert all(s.encode() in body for c in call.case.cards for s in c.lines)
    state, d, answer = run(call, fake(call.case))
    assert state == "SUCCEEDED" and d["valid"] and not d["deadline_hit"]
    assert digest(answer["sentences"]) == d["proof"]
    assert call.case.query not in str(d) and call.case.cards[0].lines[0] not in str(d)


@pytest.mark.parametrize(
    "alter",
    [
        lambda a: a.pop(),
        lambda a: a[1].update(refs=["a0"]),
        lambda a: a[0].update(text="Câu này chưa được duyệt."),
        lambda a: a[0].update(refs=["a0", "a1"]),
        lambda a: a[0].update(extra=1),
        lambda a: a.append(a[0]),
    ],
)
def test_no_partial_or_unlicensed_answer(call, alter):
    state, d, out = run(call, fake(call.case, alter))
    assert state == "REJECTED" and out is None and not d["valid"]


@pytest.mark.parametrize("stage", [0, 1, 2])
@pytest.mark.parametrize("fault", ["revoked", "stale"])
def test_recheck_before_send_and_commit(call, stage, fault):
    ok = (call.case.signals, ())
    invalid = (
        (ok[0], (call.case.cards[0].family,)) if fault == "revoked" else ({"pay"}, ())
    )
    seq = iter([ok] * stage + [invalid])
    state, d, out = run(call, fake(call.case), lambda: next(seq))
    assert state == "REJECTED" and d["eligible"] == (stage > 0) and out is None
    assert d["error"] == ("DENIED" if fault == "revoked" else "STALE")


@pytest.mark.parametrize("elapsed,ok", [(2.999, True), (3, False), (3.001, False)])
def test_deadline_is_exclusive(call, elapsed, ok):
    ticks = iter([0, 0, 0, elapsed, elapsed, elapsed, elapsed])
    state, d, out = run(call, fake(call.case), clock=lambda: next(ticks))
    assert d["valid"] and d["deadline_hit"] != ok
    assert (out is not None) == ok == (state == "SUCCEEDED")


def test_late_packet_never_replaces_fallback(call, monkeypatch):
    from threading import Event

    fallback = Event()
    output = []

    def generate(*args):
        assert fallback.wait(2)
        return fake(call.case).generate(*args)

    monkeypatch.setattr(runtime, "LIMIT", 0.05)
    with ThreadPoolExecutor(1) as pool:
        state, record, _ = runtime.measure(
            call,
            SimpleNamespace(generate=generate),
            pool,
            lambda: (call.case.signals, ()),
            lambda value: (output.append(value), fallback.set()),
        )
    assert output == [None] and record["valid"] and state == "REJECTED"


def test_not_sent_twice_even_after_error(call, tmp_path, monkeypatch):
    monkeypatch.setattr(plan, "HOME", tmp_path)
    attempts = []

    def fail(*_):
        attempts.append(1)
        raise ProviderError("TIMEOUT")

    client = SimpleNamespace(generate=fail)

    def live():
        return call.case.signals, ()

    with plan.journal(digest("fixed")) as book, Local() as local:
        state, d, paid = local.trial(call, client, book, live)
        book.end(call.key, state, d, paid)
        assert state == "UNKNOWN_SENT" and not d["on_time"]
        assert book.status()["held"] == call.hold
        from .ledger import Stop

        with pytest.raises(Stop, match="ALREADY_SENT"):
            book.begin(call.key, "G4a", call.hold, call.wire)
    assert attempts == [1]


def test_changed_payload_and_ci_block(call, monkeypatch):
    monkeypatch.setenv("CI", "true")
    with pytest.raises(ValueError, match="NO_ACCESS"):
        runtime.Transport("dummy")
    _, d, out = run(replace(call, wire="0" * 64), fake(call.case))
    assert not d["eligible"] and d["error"] == "WIRE_CHANGED" and out is None


def test_fake_material_cannot_be_accepted_as_receipts(call):
    with pytest.raises(ValueError, match="BAD_RECEIPT"):
        results([{"run": "FAKE", "data": {}}])
    with pytest.raises(ValueError, match="BAD_RECEIPT"):
        results([{"run": plan.RUN, "data": {"kind": "LIVE"}}])
    with pytest.raises(ValueError, match="PILOT_INCOMPLETE"):
        plan.choose([])


def test_reject_model_drift_and_unavailable_usage(call):
    raw, _ = fake(call.case).generate()
    data = decode(raw) | {"modelVersion": "other"}
    state, d, out = run(call, SimpleNamespace(generate=lambda *_: (dump(data), {})))
    assert state == "REJECTED" and d["error"] == "MODEL_DRIFT" and out is None
    result = stats([{"paid": None, "data": dict(d, on_time=False, loopback_ms=4)}])
    assert result["usage_unknown"] == 1 and result["on_time"] == 0
    assert result["pass"] is None


def test_exact_boundary_and_failed_attempts_are_counted():
    seq = [
        {
            "paid": None,
            "data": {
                "turn": 1,
                "on_time": i < 19,
                "valid": True,
                "required": 2,
                "ready_ms": 900 if i < 19 else 4400,
                "loopback_ms": 901 if i < 19 else 3001,
            },
        }
        for i in range(20)
    ]
    assert stats(seq)["pass"] and stats(seq)["n"] == 20
    seq[0]["data"].update(ready_ms=3000, on_time=False)
    assert not stats(seq)["pass"]
    assert stats(seq)["timing"]["ready_ms"]["p95"] == 3000


def flex_provider(case, alter=None):
    from .latency.miss import FORMS

    items = [
        {"refs": [f"U{i}" if i else "E1"], "text": FORMS[m][0]}
        for i, m in enumerate(case.facts)
    ]
    if alter:
        alter(items)
    value = {"format": "FLEX_V1", "sentences": items}
    raw = {
        "candidates": [
            {
                "finishReason": "STOP",
                "content": {"parts": [{"text": dump(value).decode()}]},
            }
        ]
    }
    return SimpleNamespace(generate=lambda *_: (dump(raw), {"network_ms": 1}))


def test_disjoint_miss_cases_no_transcripts_or_cards():
    from .generation import REASONS
    from .latency import extension

    calls = extension.calls()
    assert len({c.wire for c in calls}) == len({c.key for c in calls}) == extension.CAP
    assert sum(c.hold for c in calls) <= extension.BUDGET
    for c in calls:
        assert c.case.facts not in REASONS.values()
        body = runtime.payload(c.case, c.arm, c.case.signals)
        assert all(
            v not in body
            for v in (
                b"sources",
                b"query",
                b"meaning",
                b"signals",
                b"MISS",
                c.case.group.encode(),
            )
        )
        state, data, out = run(c, flex_provider(c.case))
        assert state == "SUCCEEDED" and out["format"] == "FLEX_V1"
        assert data["proof"] == digest(out["sentences"])
        assert len(out["sentences"]) == c.case.required


@pytest.mark.parametrize(
    "alter",
    [
        lambda x: x.pop(),
        lambda x: x[0].update(refs=["U1"]),
        lambda x: x[0].update(text=x[1]["text"]),
        lambda x: x[0].update(text=x[0]["text"] + " Hãy làm ngay."),
        lambda x: x[1].update(text="Bạn cho biết mình chưa liên hệ được."),
        lambda x: x[1].update(refs=["U1", "E1"]),
        lambda x: x.append(x[0]),
        lambda x: x[0].update(text=("a" * 8193)),
    ],
)
def test_flex_single_safe_fallback(alter):
    from .latency.extension import calls

    c = calls()[0]
    state, d, out = run(c, flex_provider(c.case, alter))
    assert state == "REJECTED" and not d["valid"] and out is None
    assert "proof" not in d


@pytest.mark.parametrize("change", ["PAUSE", "MATCH", "REVOKED", "EMPTY"])
@pytest.mark.parametrize("stage", [0, 1, 2])
def test_flex_preflight_and_revalidation(change, stage):
    from .latency.extension import calls

    c = calls()[6]
    initial = c.case.signals
    different = {
        "PAUSE": (initial - {"VERIFY"} | {"PAUSE"}, ()),
        "MATCH": (initial - {"MISS"} | {"MATCH"}, ()),
        "REVOKED": (initial, ("U1",)),
        "EMPTY": (frozenset(), ()),
    }
    frames = iter([(initial, ())] * stage + [different[change]])
    state, d, out = run(c, flex_provider(c.case), lambda: next(frames))
    assert state == "REJECTED" and d["eligible"] == (stage > 0)
    assert out is None and d["error"] in ("STALE", "DENIED")


def test_only_reserved_g4b_is_emitted(tmp_path, monkeypatch):
    from .latency import extension

    c = extension.calls()[0]
    monkeypatch.setattr(extension, "HOME", tmp_path)
    with extension.journal(digest("test")) as book, Local() as local:
        state, data, paid = local.trial(
            c, flex_provider(c.case), book, lambda: (c.case.signals, ())
        )
        book.end(c.key, state, data, paid)
        (row,) = book.rows()
        assert row["step"] == "G4b" and row["state"] == "SUCCEEDED"
        assert row["wire"] == c.wire and row["data"]["on_time"]
        with pytest.raises(ValueError, match="BAD_ARM"):
            runtime.Call.prepare(c.case, "compact")
