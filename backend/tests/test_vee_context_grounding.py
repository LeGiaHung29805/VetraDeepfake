"""C05. Never enable draft sources to make an experimental comparison pass."""

from contextlib import nullcontext
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from backend.app.vee import flex, retrieval, sample_knowledge
from backend.app.vee.engine import Scope
from backend.app.vee.sample_catalog import condition


# Expected IDs are assertions, not inputs to the KB eligibility filter.
@pytest.mark.parametrize(
    "name,positive,negative,card,action",
    [
        ("KB1", "PAY REFUND_FEE", "PAY REFUND_FEE MONEY_SENT", "K21", "VERIFY"),
        ("KB2", "PAY AGREEMENT_CHANGED", "PAY CHANNEL_SWITCH_GAP", "K10", "VERIFY"),
        ("KB3", "PERSONAL CHECK_SAME", "PERSONAL CHECK_UNREACHABLE", "K11", "VERIFY"),
        ("KB4", "AUTH SECRET_SHARED", "AUTH", "K15", "PAUSE"),
        (
            "KB5",
            "APP SCREEN_REQUEST SCREEN_SHARED",
            "APP SCREEN_REQUEST APP_INSTALLED",
            "K39",
            "VERIFY",
        ),
        (
            "KB6",
            "APP INSTALL_REQUEST APP_INSTALLED",
            "APP INSTALL_REQUEST APP_INSTALLED INCIDENT_CLOSED",
            "K40",
            "VERIFY",
        ),
    ],
)
def test_six_knowledge_gaps(name, positive, negative, card, action):
    row = next(item for item in retrieval.manifest().entries if item["id"] == card)
    assert condition(row, set(positive.split()), action) is None
    assert condition(row, set(negative.split()), action) is not None
    assert not row["provider_allowed"]
    assert not {"K04", "K05"}.intersection(r["id"] for r in retrieval.manifest().entries)


def test_support_is_bound_per_claim_and_rechecked_at_use():
    from backend.app.vee.retrieval import Source, evaluate_support

    now = datetime.now(UTC)
    source = Source(
        "v1",
        "item",
        "c",
        "1",
        "p1",
        "a" * 64,
        "family",
        frozenset({"lab"}),
        now + timedelta(seconds=1),
    )
    args = {
        "kind": "KNOWLEDGE",
        "claim": "c",
        "facts": ("q:1",),
        "active": {"q:1"},
        "sources": (source,),
        "scope": "a",
        "current": "a",
        "purpose": "lab",
        "stamp": now,
    }

    def check(**kw):
        return evaluate_support(**(args | kw)).verdict

    assert check() == "SUPPORTED"
    assert check(scope="b") == "STALE"
    assert check(active={"q:2"}) == "STALE"
    assert check(purpose="provider") == "DENIED"
    assert check(stamp=source.until) == "DENIED"
    assert check(claim="other") == "UNVERIFIABLE"
    assert check(sources=()) == "MISSING"
    assert check(forbidden={"q:1"}) == "CONTRADICTED"
    assert check(required_families=2, sources=(source, replace(source, locator="p2"))) == "MISSING"
    assert (
        check(
            required_families=2, sources=(source, replace(source, family="second", digest="b" * 64))
        )
        == "SUPPORTED"
    )
    assert check(sources=(replace(source, digest=""),)) == "UNVERIFIABLE"
    assert check(required_families=2, sources=(source, replace(source, family="copy"))) == "MISSING"
    assert check(facts=("",), active={""}) == "MISSING"


@pytest.mark.parametrize(
    "reason", ["SOURCE_WITHDRAWN", "EXPIRED", "INCORRECT_CONTENT", "NO_OWNER", "READ_ERROR"]
)
def test_source_loss_between_selection_and_render(monkeypatch, reason):
    store = SimpleNamespace(begin_nested=nullcontext, denied={}, open=True)
    monkeypatch.setattr(sample_knowledge, "allowed", lambda c, case, enabled: c.open and enabled)
    monkeypatch.setattr(sample_knowledge, "restrictions", lambda c, org, kb: c.denied.copy())
    case = SimpleNamespace(org_id="a", request_id="b")
    reader = retrieval.Reader(store, case, True, retrieval.pin())
    scope = Scope("a", confirmed=frozenset({"SCREEN_REQUEST"}))
    proof = reader.lookup(scope, "VERIFY", "R08", revision=9)
    assert reader.render(proof) and proof.cards[0]["id"] == "K35"
    support = reader.support(proof)
    assert support and all(x.verdict == "SUPPORTED" and x.sources for x in support)
    assert reader.support(proof, purpose="provider")[0].verdict != "SUPPORTED"
    if reason == "NO_OWNER":
        store.open = False
    elif reason == "READ_ERROR":

        def fail(*args):
            raise OSError

        monkeypatch.setattr(sample_knowledge, "restrictions", fail)
    else:
        store.denied[("SOURCE", proof.cards[0]["sources"][0])] = reason
    assert reader.render(proof) is None
    assert not proof.no_card


def test_mixed_sentence_claims_remain_tied_to_distinct_occurrences():
    data = flex.build(
        [
            {"ref": "E1", "kind": "OBSERVED", "meaning": "PAY", "required": True},
            {"ref": "U1", "kind": "CONFIRMED", "meaning": "CHECK_SAME", "required": True},
        ]
    )
    result = flex.validate(data, flex.simulate(data))
    refs = {"E1": "signal-A", "U1": "issue-B"}
    checks = flex.supports(data, result, refs, "x", set(refs.values()), "x")
    assert [s.facts for s in checks] == [("signal-A",), ("issue-B",)]
    assert all(s.verdict == "SUPPORTED" for s in checks)
    stale = flex.supports(data, result, refs, "x", {"signal-A"}, "x")
    assert [s.verdict for s in stale] == ["SUPPORTED", "STALE"]
    with pytest.raises(ValueError):
        flex.supports(
            data, result + ["Việc đã được xử lý xong."], refs, "x", set(refs.values()), "x"
        )


def test_fact_order_after_correction_does_not_swap_utterances():
    from backend.app.vee.auto_miss import _references

    def answer(n, q, code):
        issue = SimpleNamespace(number=n, question_id=q, action_ref="task")
        return SimpleNamespace(issue=issue, codes=(code,))

    state = SimpleNamespace(
        answers=[answer(2, "Q14", "YES"), answer(3, "Q07", "CHAT"), answer(5, "Q15", "YES")],
        memory=SimpleNamespace(
            facts=[
                SimpleNamespace(
                    id="screen", action_ref="task", issue=5, question="Q15", code="YES"
                ),
                SimpleNamespace(id="setup", action_ref="task", issue=2, question="Q14", code="YES"),
            ]
        ),
    )
    assert _references(state, Scope("task"), "base") == {
        "E1": "base",
        "U1": "setup",
        "U2": "screen",
    }
    state.memory.facts[0].code = "NO"
    with pytest.raises(ValueError):
        _references(state, Scope("task"), "base")
