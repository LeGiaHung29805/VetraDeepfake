"""Exercise Vee's actual local engine, separately from the document assertions."""

from collections import Counter
from dataclasses import replace
from itertools import combinations

import pytest

from backend.app.decision_policy.rules import decide as legacy_decide
from backend.app.vee.bundle import load_bundle, read_rows
from backend.app.vee.engine import Scope, evaluate, validate_selection
from backend.app.vee.observations import Observation, project
from backend.app.vee.replay import demo_selector, replay, scope_from_fixture
from backend.app.vee.session import Session, StaleVersion

EVAL = "007-agent-evaluation"


@pytest.mark.parametrize("case", read_rows(EVAL, "scopes44"), ids=lambda row: row["id"])
def test_scoped_decisions(case):
    outcome = replay(case)
    result = outcome["result"]
    assert outcome["question"] == case["question"]
    assert (result["rule"], result["action"]) == (case["rule"], case["action"])
    assert next(iter(result["card_ids"]), None) == case["card"]
    # The document checker covers only a subset of leads. Production ordering
    # specifies SOURCE_CHECK on VERIFY with conflicting evidence.
    expected_lead = (
        "SOURCE_CHECK" if case["id"] in {"CONFLICT", "INSTALL_SAME_NO"} else case["lead"]
    )
    assert result["template"] == expected_lead


def test_eng03_answer_subsets():
    bundle = load_bundle()
    counts = Counter()
    for question in bundle.questions:
        codes = [option["code"] for option in question["options"]]
        for size in range(len(codes) + 1):
            for selection in combinations(codes, size):
                try:
                    validate_selection(question, selection)
                except ValueError:
                    counts["rejected"] += 1
                else:
                    counts["accepted"] += 1
        assert validate_selection(question, ("SKIP",)) == ()
        with pytest.raises(ValueError):
            validate_selection(question, [codes[0], codes[0]])
    assert counts == {"accepted": 114, "rejected": 550}


def test_actions_agree_with_legacy_on_one_unambiguous_scope():
    bundle = load_bundle()
    codes = ("AUTH", "PAY", "APP", "PRESS", "FIRST", "MISMATCH", "UNVERIFIED_ORIGIN")
    for count in range(len(codes) + 1):
        for values in combinations(codes, count):
            legacy, _ = legacy_decide([(value, "DIRECT") for value in values], {})
            (decision,) = evaluate(bundle, (Scope("ACT_A", direct=frozenset(values)),))
            assert decision.action == legacy, values


def test_pinned_bundle_is_read_only():
    bundle = load_bundle()
    with pytest.raises(TypeError):
        bundle.questions[0]["rank"] = 100
    with pytest.raises(ValueError, match="Wrong session bundle"):
        Session.start(bundle, ()).result(replace(bundle, digest="other"))


def test_benign_and_risk_control():
    bundle = load_bundle()
    for row in read_rows(EVAL, "benign"):
        scopes = [
            Scope(
                group["ref"],
                direct=frozenset(group["direct"]),
                negated=frozenset(group["negated"]),
                quoted=bool(group["quoted"]),
            )
            for group in row["groups"]
        ]
        hit = evaluate(bundle, scopes)[0]
        assert (hit.rule, hit.action) == (row["rule"], row["action"]), row["id"]


def test_paired_cards():
    bundle = load_bundle()
    before, after = (demo_selector(release) for release in ("TEST_R7", "TEST_R8"))
    for row in read_rows(EVAL, "kb_pairs"):
        signals = set(row["signals"])
        # This table is pre-projected fixture input. The real adapter accepts only scoped events.
        codes = {
            "AUTH",
            "APP",
            "DISCLOSE",
            "FIRST",
            "MISMATCH",
            "PAY",
            "PRESS",
            "RECOVER",
            "UNVERIFIED_ORIGIN",
            "INSTALL_REQUEST",
            "SCREEN_REQUEST",
        }
        scope = Scope("ACT_A", direct=frozenset(signals & codes), flags=frozenset(signals - codes))
        for select, key in ((before, "before"), (after, "after")):
            hit = evaluate(bundle, (scope,), select)[0]
            assert hit.action == row["action"], row["id"]
            assert list(hit.card_ids) == row[key], row["id"]
        assert evaluate(bundle, (scope,))[0].card_ids == ()


def test_project_annotated_evidence():
    for case in read_rows(EVAL, "scopes44"):
        source = [
            Observation(
                item["event_id"],
                item["action_ref"],
                item["source"],
                item["label"],
                item["aspect"],
                item["polarity"],
                tuple(item["evidence_ids"]),
                item["extractor_version"],
                item["status"],
                usable=True,
            )
            for item in read_rows("002-agent-data-foundation", "evidence44")
            if item["case_id"] == case["id"]
        ]
        if not source:
            continue
        expected = [scope_from_fixture(item) for item in case["groups"]]
        for actual, target in zip(
            project(source, refs=[item.action_ref for item in expected]), expected, strict=True
        ):
            assert actual == replace(target, flags=frozenset()), case["id"]


def test_unsupported_evidence_cannot_reach_policy():
    evidence = Observation(
        "E1", "ACT_A", "ASR", "AUTH", None, "DIRECT", ("SEGMENT",), "approved-adapter"
    )
    assert project([evidence]) == ()
    assert project([replace(evidence, usable=True, source="SELF_REPORT")]) == ()
    assert project([replace(evidence, usable=True, label="APP")]) == ()
    assert project([replace(evidence, usable=True, status="RETRACTED")]) == ()


def test_issue_retraction_and_close():
    bundle = load_bundle()
    scope = Scope(
        "ACT_A", direct=frozenset({"PAY"}), flags=frozenset({"PERSONAL", "RECIPIENT_PRESENT"})
    )
    session = Session.start(bundle, (scope,))
    assert session.open_issue.question_id == "Q04"
    assert session.asked == 1
    assert session.result(bundle)[0].action == "VERIFY"
    with pytest.raises(ValueError, match="Selection"):
        session.answer(bundle, 0, 0, ("UNEXPECTED",))  # retired QB-C.2 answer
    updated = session.answer(bundle, 0, 0, ("YES",))
    assert updated.open_issue is None
    assert updated.result(bundle)[0].action == "PAUSE"
    with pytest.raises(StaleVersion):
        updated.answer(bundle, 0, 0, ("NO",))
    retracted = updated.retract(bundle, 1, 0)
    assert retracted.asked == 1 and retracted.open_issue is None
    assert retracted.result(bundle)[0].action == "VERIFY"
    assert scope.direct == frozenset({"PAY"})
    done = retracted.finalize(bundle, 2)
    with pytest.raises(ValueError, match="Finalized"):
        done.stop(bundle, 3)


def test_question_budget_and_pause_across_scopes():
    bundle = load_bundle()
    scope = Scope(
        "ACT_A",
        flags=frozenset({"PERSONAL", "AUTH_UNCLEAR", "PAYMENT_GAP", "DEVICE_GAP", "ORIGIN_GAP"}),
    )
    session = Session.start(bundle, (scope,))
    for i, question in enumerate(("Q01", "Q13", "Q14")):
        assert session.open_issue.question_id == question
        session = session.answer(bundle, i, i, ("SKIP",))
    assert session.asked == 3 and session.open_issue is None
    urgent = Scope("ACT_B", confirmed=frozenset({"AUTH"}))
    assert Session.start(bundle, (scope, urgent)).open_issue is None
