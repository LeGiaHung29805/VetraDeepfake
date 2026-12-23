"""Check question and primary-card expectations on the same structured inputs."""

from dataclasses import replace

import pytest

from backend.app.vee import sample_knowledge, service
from backend.app.vee.bundle import load_bundle
from backend.app.vee.engine import Scope, evaluate
from backend.app.vee.replay import demo_selector
from backend.app.vee.session import Session

from .conftest import person
from .test_vee_local_context import option, send
from .test_vee_session_api import new_uploaded_case, open_session


CONTEXTS = (
    ("Q16", {"FAMILY_GAP", "CHECK_UNREACHABLE"}, "FAMILY", "K17"),
    ("Q17", {"FEE_REASON_GAP"}, "CLAIM_BACK", "K21"),
    ("Q19", {"QR_PAYMENT_GAP"}, "STORE", "K18"),
)


def payment(*flags):
    return Scope("ACT_CONTEXT", direct=frozenset({"PAY"}), flags=frozenset({"PERSONAL", *flags}))


@pytest.mark.parametrize("release", ("TEST_R7", "TEST_R8"))
@pytest.mark.parametrize("qid,flags,positive,card", CONTEXTS, ids=[row[0] for row in CONTEXTS])
def test_question_changes_the_primary_card_on_the_same_context(release, qid, flags, positive, card):
    bundle = load_bundle()
    selector = demo_selector(release)
    scope = payment(*flags)
    baseline = evaluate(bundle, (scope,), selector)[0]
    assert baseline.action == "VERIFY" and not baseline.card_ids
    start = Session.start(bundle, (scope,), select_cards=selector)
    assert start.open_issue.question_id == qid
    assert start.asked == 1
    question = next(row for row in bundle.questions if row["id"] == qid)
    for code in (*[option["code"] for option in question["options"]], "SKIP"):
        after = start.answer(bundle, 0, start.open_issue.number, (code,), select_cards=selector)
        hit = after.result(bundle, select_cards=selector)[0]
        assert (hit.action, hit.rule) == (baseline.action, baseline.rule)
        assert hit.card_ids == ((card,) if code == positive else ())
        assert after.asked == 1 and after.open_issue is None

    # The approved lookup is required at issue time, and a losing scope
    # cannot justify a question by projecting a card the user would not see.
    assert Session.start(bundle, (scope,)).open_issue is None
    assert Session.start(
        bundle, (replace(scope, flags=scope.flags | {"GENERAL"}),), select_cards=selector
    ).open_issue is None
    assert Session.start(
        bundle, (Scope("ACT_A", direct=frozenset({"AUTH"})), scope), select_cards=selector
    ).open_issue is None
    assert Session.start(
        bundle, (Scope("ACT_A", direct=frozenset({"PAY"})), scope), select_cards=selector
    ).open_issue is None


def test_http_uses_pinned_kb_at_open_and_after_answer_and_respects_revocation(env, monkeypatch):
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLE_KB", "1")
    # Supply scoped labels at the evidence boundary of the API fixture.
    # Normal uploads still use the existing canonical evidence adapter.
    monkeypatch.setattr(
        service, "with_current_evidence",
        lambda c, case, session: replace(
            session, base=(payment("FEE_REASON_GAP", "QR_PAYMENT_GAP"),)
        ),
    )
    web, user, _, path = new_uploaded_case(env)
    start = open_session(web, user, path, "PAYMENT")
    assert start["question"]["question_id"] == "Q17"
    assert start["knowledge"] is None and start["asked_count"] == 1

    # The answer carries no fee-purpose evidence. The next beneficial
    # question must use the same pinned catalog as the initial decision.
    pending = send(web, user, path, start, "answer", issue=0, selections=["UNKNOWN"])
    question = pending["question"]
    assert question["question_id"] == "Q19" and pending["asked_count"] == 2
    assert pending["knowledge"] is None and pending["decision"] == start["decision"]
    assert pending["technical"] == start["technical"]
    assert web.get(path).json()["question"] == question

    with env.migrate.begin() as c:
        publisher = person(c, "publisher")
    with env.app.begin() as c:
        sample_knowledge.revoke(c, publisher, "CARD", "K18", "SOURCE_WITHDRAWN")
    current = web.get(path).json()
    assert current["question"] is None and current["asked_count"] == 2
    error = send(
        web, user, path, current, "answer", expected=409,
        issue=question["issue"], selections=["STORE"],
    )
    assert error["code"] == "VEE_ISSUE_CLOSED"
    opened = send(web, user, path, current, "open_context", **option(current, "Q07"))
    assert opened["question"]["question_id"] == "Q07" and opened["asked_count"] == 2
