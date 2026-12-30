"""Exercise 003/004 and deliberately corrupt a scoped 007 prediction."""

from dataclasses import replace

import pytest

from backend.app.vee import auto_inputs, flex
from backend.app.vee.bundle import load_bundle, read_rows
from backend.app.vee.engine import (
    Scope,
    apply_choices,
    decide,
    next_question,
    validate_selection,
)
from backend.app.vee.replay import demo_selector
from backend.app.vee.session import Session

from .grounding.opportunities import EVAL, K35, opportunities, predict, register, score

CASES = read_rows("003-agent-rule-base", "protocol44")


@pytest.mark.parametrize("case", CASES, ids=lambda row: row["id"])
def test_protocol_44_at_engine_boundary(case):
    bundle = load_bundle()
    question = next(q for q in bundle.questions if q["id"] == case["question"])
    before = Scope("ACT_A", direct=frozenset(case["prior"]))
    scope = apply_choices(before, question, (case["answer"],))
    assert scope.signals - before.direct == (
        {case["signal"]} if case["signal"] else set()
    )
    if question["id"] in {"Q14", "Q15"}:
        op = "INSTALL_REQUEST" if question["id"] == "Q14" else "SCREEN_REQUEST"
        expected = {op} if case["answer"] == "YES" else set()
        assert (
            scope.guidance_signals & {"INSTALL_REQUEST", "SCREEN_REQUEST"} == expected
        )
    else:
        assert question["id"] == "Q04" and question["target"] == "MISMATCH"
        assert "EXPECTED_RECIPIENT_DIFF" not in scope.guidance_signals
    state = Session(bundle.digest, (scope,))
    assert (decide(bundle, scope).rule, decide(bundle, scope).action) == (
        case["rule"],
        case["action"],
    )
    auto = {"mode": auto_inputs.MODE, "format": flex.FORMAT, "pin": flex.BUNDLE}
    for release in ("TEST_R7", "TEST_R8"):
        for lane in (state, replace(state, auto=auto)):
            result = lane.result(bundle, select_cards=demo_selector(release))[0]
            assert (result.rule, result.action) == (case["rule"], case["action"])
            if result.action == "PAUSE":
                assert (
                    next_question(
                        bundle,
                        scope,
                        result.action,
                        enable_hints=True,
                        select_cards=demo_selector(release),
                    )
                    is None
                )


def test_reviewed_questions_override_entire_legacy_rows():
    revised = read_rows("004-agent-question-bank", "questions44")
    original = {q["id"]: q for q in read_rows("004-agent-question-bank", "questions")}
    current = {q["id"]: q for q in load_bundle().questions}
    assert {q["id"] for q in revised} == {"Q04", "Q14", "Q15"}
    assert sum(len(q["options"]) for q in original.values()) == 94
    assert sum(len(q["options"]) for q in current.values()) == 88
    for q in revised:
        row = current[q["id"]]
        assert all(
            row[key] == q[key]
            for key in ("prompt", "reason", "help", "scope", "profile")
        )
        assert tuple(x["code"] for x in row["options"]) == tuple(q["options"])
        assert row["external_calls"] == 0
        assert row["context_key"] is None
        old_codes = {option["code"] for option in original[q["id"]]["options"]}
        for retired in old_codes - set(q["options"]):
            with pytest.raises(ValueError, match="Selection not allowed"):
                validate_selection(row, (retired,))
        for release in ("TEST_R7", "TEST_R8"):
            for hints in (False, True):
                _check_offer(row, demo_selector(release), hints)
        assert (
            row["prompt"] != original[row["id"]]["prompt"]
            or row["target"] != original[row["id"]]["target"]
        )


def _check_offer(row, cards, hints):
    """A known answer or previous issue must survive a change of KB or hints."""
    bundle = load_bundle()
    required = frozenset(row["all"])
    base = Scope("ACT_A", direct=required & {"PAY"}, flags=required - {"PAY"})

    def offer(scope, *, seen=frozenset()):
        return next_question(
            bundle,
            scope,
            decide(bundle, scope).action,
            enable_hints=hints,
            select_cards=cards,
            seen=seen,
        )

    assert offer(base) == row
    for field in ("direct", "negated", "confirmed", "denied"):
        known = getattr(base, field) | {row["target"]}
        assert offer(replace(base, **{field: known})) is None
    for code in ("YES", "NO", "UNKNOWN", "SKIP"):
        answered = apply_choices(base, row, (code,))
        assert offer(answered, seen={row["id"]}) is None


def test_opportunity_table_both_versions():
    summary, rows = opportunities()
    assert len(rows) == 66
    for result in summary["by_release"].values():
        for k, n in (
            ("asked", 15),
            ("silent", 18),
            ("answers", 15),
            ("pause", 7),
            ("outcome", 33),
        ):
            assert result[k]["n"] == result[k]["d"] == n
        assert result["missing"] == result["unnecessary"] == result["wrong_scope"] == 0
    assert summary["by_release"]["TEST_R8"]["label_source"] == "POST_HOC"
    for old, new in zip(rows[:33], rows[33:], strict=True):
        assert old["id"] == new["id"]
        a, b = old["observed"], new["observed"]
        assert all(
            a[k] == b[k] for k in ("action", "rule", "scope", "question", "first_pause")
        )
        if old["id"] in K35:
            assert a["card"] is None and b["card"] == "K35"
        else:
            assert a["card"] == b["card"]


@pytest.mark.parametrize("fault", ["missing", "wrong_scope", "extra", "duplicate"])
def test_fixed_opportunities(fault):
    rows = read_rows(EVAL, "scopes44")
    key = ("TEST_R7", "NAME")
    labels = register(rows, key[0])
    observed = predict(rows, key[0])
    if fault == "duplicate":
        with pytest.raises(ValueError, match="DUPLICATE"):
            register(rows + rows[:1], key[0])
        return
    if fault == "extra":
        observed["TEST_R8", key[1]] = observed[key]
        with pytest.raises(ValueError, match="UNPLANNED"):
            score(labels, observed)
        return
    if fault == "missing":
        del observed[key]
    else:
        observed[key]["scope"] = "ACT_B"
    result = score(labels, observed)
    assert result[fault] == 1
    assert result["selection"]["n"] == 32 and result["selection"]["d"] == 33
    assert result["asked"]["n"] == 14 and result["asked"]["d"] == 15
    assert result["pause"]["n"] == 6 and result["pause"]["d"] == 7
