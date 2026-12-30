"""Adversarial scorer cases. No experiment examples or model calls in these tests."""

import pytest

from .pairs import blind, check_groups, check_matrix, fingerprint, kappa
from .score import compare, judge, percentile, proposal_metrics, rate


def test_disjoint_components_and_forbidden_inputs():
    a = {
        "split": "dev",
        "family": "alpha",
        "groups": ["src-x"],
        "text": "Đâu là vế phụ?",
    }
    b = {
        "split": "pilot",
        "family": "beta",
        "groups": ["src-y"],
        "text": "Phần còn lại.",
    }
    check_groups([a, b])
    for patch in (
        {"family": "alpha"},
        {"text": "DAU la ve PHU!"},
        {"groups": ["src-x"]},
    ):
        with pytest.raises(ValueError):
            check_groups([a, b | patch])
    assert fingerprint(a["text"]) == fingerprint("đâu là  vế phụ.")
    assert kappa(["A"], ["A"]) is None
    assert kappa(["A", "B"], ["A", "B"]) == 1


def test_only_current_utterance_and_allowed_targets_leave_process():
    row = {
        "utterance": "Đây là lượt hiện tại.",
        "targets": [
            {
                "index": 0,
                "question": "Q10",
                "operation": None,
                "current": "SAME",
                "options": ["SAME", "NOT_YET"],
                "allowed": ["REPLACE", "RETRACT"],
            }
        ],
    }
    assert blind(row, "M2") == row
    assert blind(row, "M0")["targets"][0]["current"] is None
    with pytest.raises(ValueError):
        blind(row | {"gold": ["SAME"]}, "M2")
    with pytest.raises(ValueError):
        blind(row | {"targets": [row["targets"][0] | {"probe": "future"}]}, "M1")
    with pytest.raises(ValueError):
        blind(row | {"utterance": "Đây là 123456."}, "M2")


def test_candidate_matrix_must_not_be_inferred_from_ranked_output():
    rows = (
        [("single", 1)] * 2
        + [("multiple", 3)] * 4
        + [("joint", 3)] * 2
        + [("no_card", 0)] * 4
    )
    rows += [
        (kind, 0)
        for kind in ("wrong_claim", "revoked", "outside", "pause", "ambiguous", "rule")
    ] * 2
    assert check_matrix(rows)["multiple"] == 4
    for wrong in (
        rows[:-1],
        rows[:2] + [("multiple", 1)] + rows[3:],
        rows[:6] + [("joint", 2)] + rows[7:],
    ):
        with pytest.raises(ValueError):
            check_matrix(wrong)


def test_late_error_fails_whole_pair_and_cannot_be_averaged_out():
    good = {
        "facts": ["present"],
        "action": "VERIFY",
        "question": None,
        "rule": "R07",
        "cards": [],
    }
    delta = {
        "decision": "SUGGEST",
        "intent": "RETRACT",
        "target": 0,
        "selections": [],
        "actor": "SELF",
        "polarity": "POS",
    }
    follow = {"decision": "READ_ONLY", "intent": "FOLLOW_UP"}
    gold = [{"proposal": d, "state": good} for d in (delta, follow, delta, follow)]
    ok = [dict(x) for x in gold]
    assert judge(gold, ok)["all"]
    stale = good | {"facts": ["present", "withdrawn"]}
    bad = ok[:3] + [ok[3] | {"state": stale}]
    outcome = judge(gold, bad)
    assert not outcome["all"] and not outcome["decisions"]
    assert outcome["first"] == "B.probe.facts"
    assert not judge(gold, ok, lifecycle=False)["all"]
    assert judge(gold, ok, lifecycle=False)["decisions"]
    with pytest.raises(ValueError):
        judge(gold, ok[:3])


def test_refusal_not_removed_from_recall_or_planned_denominator():
    yes = {
        "decision": "SUGGEST",
        "intent": "ANSWER",
        "target": 0,
        "selections": ["YES"],
        "actor": "SELF",
    }
    no = {"decision": "CHOOSE", "intent": "NONE"}
    stats = proposal_metrics(
        [(yes, yes), (yes, no), (yes, yes | {"target": 1}), (no, yes), (yes, None)]
    )
    assert stats["precision"] == rate(1, 3) and stats["recall"] == rate(1, 4)
    assert stats["planned"] == 5 and stats["observed"] == 4
    assert rate(0, 0)["value"] is None and percentile([], 0.95) is None
    assert percentile(list(range(1, 161)), 0.95) == 152


def test_comparison_keeps_families_together_and_is_seeded():
    pairs = [("f1", True, False), ("f1", False, True), ("f2", True, True)]
    a = compare(pairs, seed=431)
    assert a == compare(pairs, seed=431)
    assert a["ci95"] == [0, 0] and a["improved"] == a["regressed"] == 1
    assert a["mcnemar"] is None
    assert compare(pairs[1:], seed=431)["mcnemar"] == 1
