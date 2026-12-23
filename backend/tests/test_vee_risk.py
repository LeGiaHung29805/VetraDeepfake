"""Run the approved OR-A26 snapshots through the live 003 and Shadow code paths."""

import json
from dataclasses import asdict, replace
from math import ceil
from time import perf_counter_ns

import pytest

from backend.app.vee import risk
from backend.app.vee.bundle import load_bundle, read_rows
from backend.app.vee.engine import Scope
from backend.app.vee.observations import Observation, project
from backend.app.vee.session import Answer, Issue, Session

BUNDLE = load_bundle()
CASES = read_rows("001-agent-orchestration", "risk_policy")


def state(*scopes, progress=()):
    answers = tuple(
        Answer(Issue(i, ref, "Q11", False, op), (code,))
        for i, (ref, op, code) in enumerate(progress)
    )
    return Session(BUNDLE.digest, scopes, answers=answers, risk_policy=risk.POLICY, risk_revision=0)


def snapshots(session):
    return risk.snapshots(session, session.project(BUNDLE), session.result(BUNDLE))


def scoped_evidence(row):
    signals = set(row["signals"])
    direct = signals - {"QUOTE_ONLY", "NO_CONTENT"}
    op = row["operation"]
    if op in {"INSTALL_REQUEST", "SCREEN_REQUEST"}:
        direct.remove("APP")
        direct.add(op)
    denied = set()
    if "CONFLICT" in direct and op != "NONE":
        direct.remove("CONFLICT")
        denied.add(op)
    # RP21 is the rule-level conflict marker. RP28 explicitly links one payment.
    scope = Scope(
        "A",
        direct=frozenset(direct),
        denied=frozenset(denied),
        quoted="QUOTE_ONLY" in signals,
        same_payment=row["id"] == "RP28",
    )
    return scope


def fixture(row):
    scope = scoped_evidence(row)
    op = row["operation"]
    partial = row["progress"] == "PARTIAL"
    progress = [] if partial or row["progress"] == "UNASKED" else [("A", op, row["progress"])]
    (item,) = snapshots(state(scope, progress=progress))
    return replace(item, progress="PARTIAL") if partial else item


@pytest.mark.parametrize("case", CASES, ids=lambda row: row["id"])
def test_rp(case):
    item = fixture(case)
    assert (item.operation, item.progress) == (case["operation"], case["progress"])
    if item.progress == "PARTIAL":
        with pytest.raises(ValueError, match="INVALID_PROGRESS"):
            risk.score(item)
    if case["expected"]["band"] == "HIGH":
        assert item.action == "PAUSE"
    result = risk.score(item, divisible_contract=case["divisible"])
    assert {key: asdict(result)[key] for key in case["expected"]} == case["expected"]
    if result.status == "NA":
        assert result.reason == ("INSUFFICIENT" if item.rule == "R13" else "NO_MATCH")
    if result.status == "RANGE":
        assert result.reason == item.progress


def outcome(session):
    return {
        (s.action_ref, s.operation): (s.rule, risk.score(s).low, risk.score(s).high)
        for s in snapshots(session)
    }


def test_h03_h04_h05_h06_progress_and_pressure():
    pay = Scope("A", direct=frozenset({"PAY"}))
    preparing = state(pay, progress=[("A", "PAY", "PREPARING")])
    assert outcome(preparing) == {("A", "PAY"): ("R06", 58, 58)}
    rushed = replace(
        preparing, answers=preparing.answers + (Answer(Issue(1, "A", "Q03", True), ("RUSH",)),)
    )
    assert outcome(rushed) == {("A", "PAY"): ("R02", 93, 93)}
    assert outcome(rushed.retract(BUNDLE, 0, 1)) == outcome(preparing)
    assert outcome(state(pay, progress=[("A", "PAY", "DONE")])) == {("A", "PAY"): ("R06", 65, 65)}
    first = Scope("A", direct=frozenset({"FIRST"}))
    initial = state(first, progress=[("A", "FIRST", "NOT_STARTED")])
    assert outcome(initial) == {("A", "FIRST"): ("R07", 55, 55)}
    assert outcome(initial.edit_answer(BUNDLE, 0, 0, ["DONE"])) == {("A", "FIRST"): ("R07", 65, 65)}
    install = Scope("A", direct=frozenset({"INSTALL_REQUEST", "PRESS"}))
    assert outcome(state(install, progress=[("A", "INSTALL_REQUEST", "NOT_STARTED")])) == {
        ("A", "INSTALL_REQUEST"): ("R04", 80, 80)
    }


def test_h08_h11_separate_operations_and_scopes():
    device = Scope("A", direct=frozenset({"INSTALL_REQUEST", "SCREEN_REQUEST"}))
    session = state(
        device, progress=[("A", "INSTALL_REQUEST", "DONE"), ("A", "SCREEN_REQUEST", "NOT_STARTED")]
    )
    assert outcome(session) == {
        ("A", "INSTALL_REQUEST"): ("R08", 55, 55),
        ("A", "SCREEN_REQUEST"): ("R08", 45, 45),
    }
    assert outcome(session.retract(BUNDLE, 0, 1)) == {
        ("A", "INSTALL_REQUEST"): ("R08", 55, 55),
        ("A", "SCREEN_REQUEST"): ("R08", 45, 55),
    }
    split = state(
        Scope("A", direct=frozenset({"PAY"})),
        Scope("B", direct=frozenset({"PRESS"})),
        progress=[("A", "PAY", "PREPARING")],
    )
    assert outcome(split) == {("A", "PAY"): ("R06", 58, 58), ("B", "NONE"): ("R09", None, None)}
    assert risk.score(snapshots(split)[1]).base == 35


def test_h09_linked_and_unlinked_observations():
    records = [
        Observation(
            source + label,
            "A",
            source,
            label,
            None,
            "YES" if source == "SELF_REPORT" else "DIRECT",
            (source,),
            "ML0",
            usable=True,
        )
        for source in ("ASR", "OCR", "SELF_REPORT")
        for label in ("PAY", "FIRST")
    ]
    for stop in (2, 4, 6):
        (scope,) = project(records[:stop])
        linked = state(replace(scope, same_payment=True), progress=[("A", "PAY", "DONE")])
        assert outcome(linked) == {("A", "FIRST"): ("R06", 65, 65)}
    independent = replace(linked, base=(scope,))
    assert outcome(independent) == {("A", "PAY"): ("R06", 65, 65), ("A", "FIRST"): ("R06", 55, 65)}
    assert all(item.review_link for item in snapshots(independent))


def test_h10_h12_quote_and_conflicting_denial():
    quoted = Observation("E1", "A", "ASR", "AUTH", None, "QUOTED", ("S1",), "ML0", usable=True)
    assert outcome(state(*project([quoted]))) == {("A", "NONE"): ("R14", None, None)}
    direct = Scope("A", direct=frozenset({"SCREEN_REQUEST"}))
    denied = replace(state(direct), answers=(Answer(Issue(0, "A", "Q15", True), ("NO",)),))
    (s,) = snapshots(denied)
    assert risk.score(s) == risk.Result("R08", "MEDIUM", 35, "CONFLICT", None, None, "CONFLICT")


def test_closed_inputs_and_unavailable_version():
    item = fixture(CASES[0])
    for changes in (
        {"policy": "old"},
        {"bundle_digest": "unknown"},
        {"action": "PAUSE"},
        {"rule": "R99"},
        {"mode": "PUBLIC"},
        {"progress": "MISSING"},
        {"operation": "UNKNOWN"},
        {"operation": "NONE"},
    ):
        with pytest.raises(ValueError):
            risk.score(replace(item, **changes))
    with pytest.raises(ValueError):
        snapshots(replace(state(Scope("A")), risk_policy=None))
    for key in ("p1", "score", "card", "llm", "amount", "prompt", "raw"):
        with pytest.raises(TypeError):
            replace(item, **{key: 0})


def test_b0_to_b3_same_snapshots():
    for case in CASES:
        item = fixture(case)
        result = risk.score(item, divisible_contract=case["divisible"])
        if result.low is None:
            continue
        for weight, cut in [(100, 100), (80, 80), (70, 70), (60, 72)]:
            for value in (result.low, result.high):
                mixed = 30 * (weight if item.action == "PAUSE" else weight // 2) + (
                    100 - weight
                ) * (value - result.base)
                assert (mixed >= 30 * cut) == (item.action == "PAUSE")
                if weight == 70:
                    assert mixed == value * 30


def measure():
    """Nearest ranks on valid snapshots. Includes the call and result construction."""
    groups = {}
    samples = [fixture(row) for row in CASES if row["progress"] != "PARTIAL"]
    for item in samples:
        risk.score(item)
    for _ in range(200):
        for item in samples:
            start = perf_counter_ns()
            result = risk.score(item)
            elapsed = perf_counter_ns() - start
            groups.setdefault(result.status, []).append(elapsed)
    groups["ALL"] = [x for group in groups.values() for x in group]
    return {
        key: {
            "n": len(values),
            "p50_ns": sorted(values)[ceil(0.5 * len(values)) - 1],
            "p95_ns": sorted(values)[ceil(0.95 * len(values)) - 1],
            "max_ns": max(values),
        }
        for key, values in groups.items()
    }


def test_shadow_latency():
    measured = measure()
    print(json.dumps(measured))
    assert measured["ALL"]["n"] == 6800
    assert measured["ALL"]["p95_ns"] <= 50_000_000


def test_r8_cards_and_pause_controls():
    from backend.app.vee.local_evaluation import MODULE, benign_comparison
    from backend.app.vee.replay import demo_selector

    control = benign_comparison(BUNDLE)["metrics"]["ENG03_44"]
    assert control["missed_pause"] == {"count": 0, "denominator": 20}
    assert control["false_pause"] == {"count": 0, "denominator": 80}
    pairs = read_rows(MODULE, "kb_pairs")
    selectors = [demo_selector(name) for name in ("TEST_R7", "TEST_R8")]
    policy = set().union(*(rule["all"] for rule in BUNDLE.rules))
    policy = (policy | {"INSTALL_REQUEST", "SCREEN_REQUEST", "DISCLOSE", "RECOVER"}) - {
        "CONFLICT",
        "NO_CONTENT",
    }
    assert len(pairs) == 20
    for row in pairs:
        signals = frozenset(row["signals"])
        session = state(Scope("A", direct=signals & policy, flags=signals - policy))
        results = []
        for name, selector in zip(("before", "after"), selectors, strict=True):
            hits = session.result(BUNDLE, select_cards=selector)
            assert list(hits[0].card_ids) == row[name]
            items = risk.snapshots(session, session.project(BUNDLE), hits)
            results.append(tuple(risk.score(item) for item in items))
        assert results[0] == results[1]
