"""Failure injection in disposable stores. Never use an outbound client in CI."""

from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from .corpus import inventory
from .experiment import dev_cutoffs, feature_texts
from .ledger import Journal, Stop
from .lesson import MODES, project
from .measure import accounting, process_ranks, summarize_ranks
from .pairs import digest, dump
from .provider import TARIFF, Gate, ProviderError, embedding, wire_id


@pytest.fixture
def offline(monkeypatch, tmp_path):
    def deny(*args, **kwargs):
        raise AssertionError("PROVIDER_FORBIDDEN")

    monkeypatch.setattr("backend.app.vee.gemini.ContextGemini.request", deny)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.setenv("VETRA_CONTEXT_LAB", "1")
    monkeypatch.setenv("VETRA_CONTEXT_TIER", "FREE")
    monkeypatch.setenv("VETRA_CONTEXT_VERIFIED_UTC", datetime.now(UTC).isoformat())
    monkeypatch.setenv("VETRA_CONTEXT_VERIFIED_SUFFIX", "unit")
    monkeypatch.setitem(TARIFF, "through", "2099-12-31")
    policy = {
        "revision": "unit",
        "synthetic": True,
        "origin": "ORIGINAL_SYNTHETIC",
        "grants": ["embed", "local"],
        "provider": "gemini",
        "expires": "2099-12-31T00:00:00Z",
    }
    raw = embedding("task: search result | query: bài kiểm hợp đồng")
    other = embedding("task: search result | query: hợp đồng thứ hai")
    with Journal(
        tmp_path, run="contract", pin="a" * 64, budget=100000, generation=1, embedding=2
    ) as journal:
        gate = Gate(
            journal, policy, [wire_id("EMB", s) for s in (raw, other)], lambda: True
        )
        yield gate, raw, other


def test_wire_receipt_is_not_live_when_injected(offline):
    gate, raw, _ = offline
    numbers = [2] + [0] * 767
    gate.client = SimpleNamespace(
        request=lambda model, body: dump({"embedding": {"values": numbers}})
    )
    r = gate.send("EMB", raw, ["item"], lambda x: x)
    assert r["state"] == "SUCCEEDED" and r["data"]["kind"] == "MOCK"
    assert r["paid"] is None and gate.journal.status()["held"] > 0
    gate.client = None
    assert gate.send("EMB", raw, ["item"], lambda x: x) == r
    gate.check = lambda: False
    with pytest.raises(Stop, match="DENIED"):
        gate.send("EMB", raw, ["item"], lambda x: x)


def test_http_429_stops_future_work_and_does_not_retry(offline):
    gate, raw, other = offline
    dispatched = []

    def fail(model, body):
        dispatched.append(model)
        raise ProviderError("HTTP_429")

    gate.client = SimpleNamespace(request=fail)
    with pytest.raises(Stop, match="HTTP_429"):
        gate.send("EMB", raw, ["first"], lambda x: x)
    with pytest.raises(Stop, match="HTTP_429"):
        gate.send("EMB", other, ["second"], lambda x: x)
    assert gate.send("EMB", raw, ["first"], lambda x: x)["state"] == "FAILED"
    assert len(dispatched) == len(gate.journal.rows()) == 1


def test_inflight_denial_drops_all_previous_derivatives(offline):
    gate, raw, _ = offline

    def revoke(model, body):
        gate.check = lambda: False
        return b"{}"

    gate.client = SimpleNamespace(request=revoke)
    with pytest.raises(Stop, match="DENIED"):
        gate.send("EMB", raw, "item", lambda x: x)
    (row,) = gate.journal.rows()
    assert row["state"] == "REVOKED" and not row["data"]


def test_decisions_before_lookup_and_no_label_channel(monkeypatch):
    from . import corpus

    class Fixed(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 28, tzinfo=UTC)

    monkeypatch.setattr(corpus, "datetime", Fixed)
    target = {
        "index": 0,
        "current": "YES",
        "allowed": ["REPLACE", "RETRACT"],
        "question": "Q14",
        "options": ["YES", "NO", "UNKNOWN"],
        "operation": None,
    }
    front = {"targets": [target], "utterance": "Bài thực hành mới."}
    tail = front | {"utterance": "Tìm nhà phát hành ở đâu?"}
    item = {"ref": "arm", "turns": [front, tail], "withdrawn": []}
    case = {
        "frames": [front, tail],
        "after": {"action": "VERIFY"},
        "proof": {"lookup": "READ_FAILED"},
    }
    for action in ("PAUSE", "NO_MATCH", "INSUFFICIENT"):
        assert project(item, case | {"after": {"action": action}})["route"] != "lookup"
    assert (
        project(item | {"withdrawn": [inventory()[0].family]}, case)["route"]
        == "revoked"
    )
    with pytest.raises(ValueError):
        project(item | {"gold": "label"}, case)
    with pytest.raises(ValueError):
        project(item | {"turns": [front, tail | {"utterance": "Đã thay đổi."}]}, case)
    # Missing NO_CARD cannot arm G4b. Synthetic corpus is physically separate.
    assert project(item, case)["route"] == "error"
    view = project(item, case | {"proof": {}})
    assert view["route"] == "lookup"
    raw = {text: [1] + [0] * 767 for _, text in feature_texts([view])}
    cuts = {k: dev_cutoffs(k, raw) for k in MODES}
    ranks, _ = process_ranks([item], [view], {}, raw, cuts)
    summary = summarize_ranks(ranks, [item], [view], {"arm": {"needs": ["installer"]}})
    assert summary["filtered/K0/Q1/R4"]["positive"] == 1
    assert "packed" not in summary["pure/K0/Q1/R4"]
    with pytest.raises(ValueError):
        accounting([item], [view], [{"step": "EMB", "wire": digest("unknown")}])
