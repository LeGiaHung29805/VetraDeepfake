"""Regression controls only. No private records, network, or engine-quality claims."""

from copy import deepcopy
from dataclasses import replace
from datetime import UTC, datetime

import pytest
from jsonschema import ValidationError

from . import corpus
from .grounding.audit import BASE, CANDIDATE, compare, decision
from .grounding.consensus import consensus, prove
from .grounding.scorecard import GROUP, RUN_ID, export, validate
from .lesson import cited_call
from .retrieve import make_query
from .score import rate


@pytest.fixture
def lookup(monkeypatch):
    class Fixed(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 28, tzinfo=UTC)

    monkeypatch.setattr(corpus, "datetime", Fixed)
    monkeypatch.setattr("backend.app.vee.retrieval.now", Fixed.now)
    signals = ["pay", "before"]
    pool = corpus.eligible(corpus.inventory(), signals)
    query = make_query(
        {"signals": signals, "probe": "Đối chiếu bên nhận và phiếu đặt chỗ ở đâu?"}
    )
    view = {"route": "lookup", "signals": signals, "legal": pool, "query": query}
    ranks = {
        k: {c.key: 0.5 if c.topic == "pay_log" else 0.8 for c in pool}
        for k in ("R2", "R3", "R4")
    }
    cuts = {k: {"score": 0.7, "margin": 0.2} for k in ranks}
    return view, ranks, cuts


def test_joint_requested_tie_keeps_exactly_two(lookup):
    view, ranks, cuts = lookup
    chosen = consensus(*lookup)
    assert {c.topic for c in chosen} == {"ticket", "recipient"}
    verified = prove(view, chosen, view["signals"])
    task = cited_call(view, chosen)
    ok = {"state": "SUCCEEDED", "data": {"value": verified, "validated_ms": 12}}
    local, live = decision(*lookup, {task.wire: ok}, ())
    assert set(local) == set(live["claims"]) and live["ms"] == 12
    for wrong in ({}, {"other": ok}, {task.wire: {"state": "UNKNOWN_SENT"}}):
        assert decision(view, ranks, cuts, wrong, ()) == (local, None)


@pytest.mark.parametrize("method", ["R2", "R3", "R4"])
@pytest.mark.parametrize(
    "fault", ["missing", "tie", "reversal", "nonfinite", "no_floor"]
)
def test_disagreeing_rankers(lookup, method, fault):
    view, ranks, cuts = lookup
    outsider = next(c.key for c in view["legal"] if c.topic == "pay_log")
    if fault == "missing":
        del ranks[method][outsider]
    elif fault == "no_floor":
        cuts[method] = None
    else:
        ranks[method][outsider] = {
            "tie": 0.8,
            "reversal": 0.91,
            "nonfinite": float("nan"),
        }[fault]
    assert not consensus(*lookup)


@pytest.mark.parametrize(
    "probe",
    [
        "Đừng tìm bên nhận, chỉ lấy phiếu.",
        "Tôi nhầm, bên nhận hay là phiếu đặt chỗ?",
        "Thay vì bên nhận, kiểm phiếu ở đâu?",
        "Lệ phí và thời tiết trên phiếu?",
        "Tôi muốn biết thời tiết.",
        "Chi phí in phiếu là bao nhiêu?",
    ],
)
def test_negative_or_out_of_scope(lookup, probe):
    view, _, _ = lookup
    view["query"] = make_query({"signals": view["signals"], "probe": probe})
    assert not consensus(*lookup)


@pytest.mark.parametrize(
    "kind",
    ["stale", "revoked", "missing", "extra", "moved", "changed", "fake", "empty"],
)
def test_no_partial_result_on_change(lookup, kind):
    view, _, _ = lookup
    chosen = consensus(*lookup)
    receipt = prove(view, chosen, view["signals"])
    current = view["signals"]
    denied = ()
    if kind == "stale":
        current = ["pay", "done"]
    elif kind == "revoked":
        denied = (chosen[0].family,)
    elif kind == "missing":
        chosen = chosen[:1]
    elif kind == "extra":
        chosen = view["legal"]
    elif kind == "moved":
        receipt["sources"].reverse()
    elif kind == "changed":
        receipt["variants"][0] = 1
    elif kind == "fake":
        receipt["claims"][0] = "other"
    else:
        receipt = {}
    with pytest.raises((ValueError, KeyError)):
        prove(view, chosen, current, denied, receipt)


def test_no_egress_or_partial_pack(lookup):
    view, _, _ = lookup
    assert not consensus(*lookup, limit=1)
    assert not consensus(*lookup, denied=("atelier-ticket",))
    pool = view["legal"]
    view["legal"] = (replace(pool[0], lines=("changed", "changed")), *pool[1:])
    assert not consensus(*lookup)
    view["legal"] = (replace(pool[0], grants=pool[0].grants - {"embed"}), *pool[1:])
    assert not consensus(*lookup)
    view["legal"] = pool + (replace(pool[0], topic="duplicate"),)
    assert not consensus(*lookup)


@pytest.mark.parametrize(
    "route",
    ["pause", "ambiguous", "revoked", "miss", "outside", "rule", "scope", "error"],
)
def test_do_not_infer_no_card_from_absence(route):
    assert not consensus({"route": route}, {}, {})


def test_missing_positive_is_a_miss_and_spurious_returns_count():
    labels = {"a": {"needs": ["A", "B"]}, "b": {"needs": []}, "c": {"needs": ["C"]}}
    result = compare({"a": ["A"], "b": ["C"]}, labels)
    assert result == {
        "all_required": rate(0, 2),
        "source_precision": rate(1, 2),
        "controls": rate(0, 1),
    }
    with pytest.raises(ValueError, match="FOREIGN_ID"):
        compare({"x": []}, labels)


@pytest.fixture
def sheet():
    data = {"source_precision": rate(2, 2), "all_required": rate(2, 5)}
    result = {
        "manifest": "a" * 64,
        "rank": {k: data for k in (CANDIDATE, BASE + "/R4")},
        "cohort": "DEV_ONLY",
    }
    return export(result), {("DEV_ONLY", GROUP, RUN_ID): result["manifest"]}


def test_grouped_scorecard(sheet):
    card, pins = sheet
    assert len({r["metric"] for r in card["items"]}) == 73
    assert validate([(GROUP, card)], pins) == 76
    other = deepcopy(card)
    for row in other["items"]:
        row["cohort"] = "PILOT"
    assert (
        validate(
            [(GROUP, card), (GROUP, other)], pins | {("PILOT", GROUP, RUN_ID): "a" * 64}
        )
        == 152
    )


@pytest.mark.parametrize(
    "bad",
    [
        {"denominator": 0},
        {"numerator": None},
        {"value": 0.1},
        {"ci95": [1.0, 0.2]},
        {"cohort": "HOLDOUT"},
        {"manifest_sha256": "b" * 64},
        {"run_id": "different"},
        {"metric": "M008-01"},
        {"value": float("inf")},
        {"unit": ""},
    ],
)
def test_reject_invalid_measurement(sheet, bad):
    card, pins = sheet
    row = next(r for r in card["items"] if r["status"] == "MEASURED")
    row.update(bad)
    with pytest.raises((ValueError, ValidationError)):
        validate([(GROUP, card)], pins)


def test_keep_all_codes_no_double_count_or_hidden_block(sheet):
    card, pins = sheet
    rows = card["items"]
    extra = rows[0] | {"id": "NEW"}
    rows.append(extra)
    with pytest.raises(ValueError, match="DUPLICATE_METRIC"):
        validate([(GROUP, card)], pins)
    rows.pop()
    old = rows.pop()
    with pytest.raises(ValueError, match="MISSING_METRIC"):
        validate([(GROUP, card)], pins)
    rows.append(old)
    next(r for r in rows if r["status"] == "BLOCKED")["missing_reason"] = " "
    with pytest.raises(ValueError, match="MISSING_REASON"):
        validate([(GROUP, card)], pins)


@pytest.mark.parametrize(
    "scope,reason",
    [
        ("HYPOTHETICAL", "HYPOTHETICAL"),
        ("QUOTED", "QUOTED_ONLY"),
        ("ASSERTED", "OTHER_ACTOR"),
    ],
)
def test_mismatched_read_only_scope_is_not_evidence(scope, reason):
    from .followup.methods import choose, revised

    question = revised(
        {"targets": [], "utterance": "Tại sao cây bàng đổi màu lá vào mùa này?"}
    )
    assert question["decision"] == "READ_ONLY" and question["reason"] == "UNSUPPORTED"

    def proposed(value):
        return {"state": "SUCCEEDED", "data": {"value": value}}

    alternative = question | {"scope": scope, "reason": reason}
    assert choose(question, proposed(alternative)) == (question, "M2_SCOPE")
    assert choose(question, proposed(question)) == (question, "LITE")
    assert (
        choose(question, proposed(alternative | {"reason": "SENSITIVE"}))[1]
        == "PRIVACY_BLOCK"
    )


def test_disagreement_over_quoted_request_keeps_read_only():
    from .followup.methods import choose, revised

    draft = revised(
        {
            "targets": [
                {
                    "index": 0,
                    "operation": None,
                    "question": "Q01",
                    "allowed": ["ANSWER"],
                    "current": None,
                }
            ],
            "utterance": "Người gọi yêu cầu em đọc mã OTP để kiểm tra đơn hàng.",
        }
    )
    assert draft["decision"] == "SUGGEST"
    veto = draft | {
        "target": -1,
        "intent": "NONE",
        "decision": "READ_ONLY",
        "reason": "QUOTED_ONLY",
        "selections": [],
        "scope": "QUOTED",
        "actor": "OTHER",
    }
    assert choose(draft, {"state": "SUCCEEDED", "data": {"value": veto}}) == (
        veto,
        "LITE",
    )
