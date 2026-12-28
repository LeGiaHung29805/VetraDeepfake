"""C03 integration. A new synthetic case per branch, with no AI evaluation calls."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier
from uuid import uuid4

import pytest

from backend.app.jobs.runner import run_once
from backend.app.storage.db import one
from backend.app.storage.transactions import Problem
from backend.app.vee import context_memory, service
from backend.app.vee.bundle import load_bundle
from backend.app.vee.engine import Scope
from backend.app.vee.session import Issue, Session

from .fixtures.vee_context_cases import CASES, PROBE
from .test_identity_consent import client
from .test_vee_context_preview import preview
from .test_vee_local_context import option, send
from .test_vee_memory import enable, write
from .test_vee_or24 import setup_auto
from .test_vee_session_api import auth_headers, cmd_payload, new_uploaded_case, open_session


def confirm(web, user, path, view, proposal):
    assert proposal["decision"] == "SUGGEST"
    assert (proposal["version"], proposal["binding"]) == (
        view["version"],
        view["context"]["binding"],
    )
    assert web.get(path).json()["context"] == view["context"]
    return write(
        web,
        user,
        path,
        view,
        proposal["intent"].lower(),
        proposal["issue"],
        *proposal["selections"],
    )


def text(web, user, path, view, line):
    return preview(web, user, path, view, text=line)


def progress(web, user, path, view):
    return send(web, user, path, view, "open_context", **option(view, "Q11"))


def screen(env, monkeypatch):
    enable(monkeypatch)
    web, user, rid, path = new_uploaded_case(env)
    assert run_once(env.worker)
    start = open_session(web, user, path, "SCREEN")
    first = confirm(
        web, user, path, start, text(web, user, path, start, "Họ bảo mình chia sẻ màn hình.")
    )
    assert first["decision"]["rule"] == "R08" and first["asked_count"] == 1
    assert first["knowledge"]["cards"][0]["id"] == "K35"
    opened = progress(web, user, path, first)
    done = confirm(web, user, path, opened, text(web, user, path, opened, "Mình chia sẻ xong rồi."))
    assert done["version"] == 3 and done["technical"] == start["technical"]
    assert done["knowledge"]["cards"][0]["id"] == "K39"
    return web, user, rid, path, done


def lifecycle(web, user, path, view):
    assert text(web, user, path, view, PROBE)["intent"] == "FOLLOW_UP"
    latest = web.get(path).json()
    for key in ("context", "version", "answers", "technical", "decision", "asked_count"):
        assert latest[key] == view[key]
    rev = view["context"]["revision"]
    final = send(web, user, path, latest, "finalize")
    assert final["version"] == view["version"] + 1 and final["context"]["revision"] == rev
    assert all(not row["editable"] for row in final["context"]["facts"])
    assert write(web, user, path, final, "retract", 0, expected=409)["code"] == "VEE_FINALIZED"
    reopened = send(web, user, path, final, "reopen")
    assert reopened["state"] == "STOPPED" and reopened["version"] == view["version"] + 2
    assert reopened["asked_count"] == view["asked_count"] and not reopened["question"]
    assert reopened["context"]["revision"] == rev and reopened["technical"] == view["technical"]
    assert reopened["context"]["facts"] == view["context"]["facts"]
    assert all(
        o["question_id"] != "Q11"
        for o in reopened["context_options"]
        if o["operation"] in {"SCREEN_REQUEST", "AUTH"}
    )
    return reopened


@pytest.mark.parametrize("arm", ["a", "b"])
def test_ct01_screen_lifecycle(env, monkeypatch, arm):
    web, user, _, path, done = screen(env, monkeypatch)
    draft = text(web, user, path, done, getattr(CASES["CT01"], arm)[0])
    if arm == "a":
        assert draft["decision"] == "CHOOSE" and not draft["selections"]
        draft = preview(web, user, path, done, op="replace", issue=2, selections=["NOT_STARTED"])
    assert draft["impact"]["remove"] == ["SCREEN_SHARED"]
    assert draft["impact"]["closes_progress"] == (arm == "b")
    changed = confirm(web, user, path, done, draft)
    assert changed["version"] == 4 and changed["decision"]["rule"] == "R08"
    assert changed["knowledge"]["cards"][0]["id"] == "K35"
    assert [a["selections"] for a in changed["answers"]] == (
        [["YES"], ["NOT_STARTED"]] if arm == "a" else [["YES"]]
    )
    assert bool(changed["context"]["missing_progress"]) == (arm == "b")
    assert lifecycle(web, user, path, changed)["version"] == 6


@pytest.mark.parametrize("arm", ["a", "b"])
def test_ct11_removing_parent_vs_progress_keeps_q07(env, monkeypatch, arm):
    web, user, rid, path, done = screen(env, monkeypatch)
    opened = send(web, user, path, done, "open_context", **option(done, "Q07"))
    source = write(web, user, path, opened, "answer", 4, "CHAT")
    draft = text(web, user, path, source, getattr(CASES["CT11"], arm)[0])
    assert draft["issue"] == (0 if arm == "a" else 2)
    assert len(draft["impact"]["removed_facts"]) == (1 if arm == "a" else 0)
    result = confirm(web, user, path, source, draft)
    assert result["source_hint"] == source["source_hint"] and result["source_hint"]
    assert [a["issue"] for a in result["answers"]] == ([4] if arm == "a" else [0, 4])
    assert (
        write(web, user, path, result, "replace", 2, "DONE", expected=409)["code"]
        == "VEE_ANSWER_NOT_ACTIVE"
    )
    with env.app.begin() as c:
        row = service._latest(c, rid)
        closed = dict(row.state["memory"]["closed"])
        assert closed["3:2:DONE"] == ("INVALIDATED" if arm == "a" else "RETRACTED")
        assert row.state["memory"]["facts"][-1]["id"] == "5:4:CHAT"
    lifecycle(web, user, path, result)


@pytest.mark.parametrize("arm", ["a", "b"])
def test_ct05_correct_or_withdraw_check(env, monkeypatch, arm):
    enable(monkeypatch)
    web, user, _, path, start = setup_auto(env, monkeypatch, "CHECK")
    verified = write(web, user, path, start, "answer", 0, "CONFIRMED")
    draft = text(web, user, path, verified, getattr(CASES["CT05"], arm)[0])
    assert "CHECK_COMPLETE" in draft["impact"]["remove"]
    changed = confirm(web, user, path, verified, draft)
    assert [a["selections"] for a in changed["answers"]] == ([["SAME"]] if arm == "a" else [])
    assert changed["decision"]["rule"] == "R06"
    lifecycle(web, user, path, changed)


def test_rollback_race_and_replay_after_change(env, monkeypatch):
    web, user, rid, path, done = screen(env, monkeypatch)
    commands = [
        cmd_payload(done, "replace", issue=2, selections=[code], binding=done["context"]["binding"])
        for code in ("PREPARING", "NOT_STARTED")
    ]
    uri = path + "/commands"
    with monkeypatch.context() as fail:

        def broken(*args, **kwargs):
            raise Problem(503, "RESPONSE_UNAVAILABLE")

        fail.setattr(service, "_view", broken)
        assert (
            web.post(uri, headers=auth_headers(user, "rollback"), json=commands[0]).status_code
            == 503
        )
    assert web.get(path).json()["context"] == done["context"]
    # Initialize FastAPI routes serially. Only the two requests should race.
    tabs = (client(env), client(env))
    barrier = Barrier(2)

    def change(browser, data):
        browser.cookies.update(web.cookies)
        barrier.wait(timeout=10)
        return browser.post(uri, headers=auth_headers(user), json=data)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(change, tabs, commands))
    assert sorted(r.status_code for r in results) == [200, 409]
    winner = next(i for i, r in enumerate(results) if r.status_code == 200)
    first = results[winner].json()
    second = write(web, user, path, first, "retract", 2)
    replay = web.post(uri, headers=auth_headers(user), json=commands[winner]).json()
    assert replay["accepted_version"] == 4 and replay["version"] == 5
    assert replay["context"] == second["context"]
    different = commands[winner] | {"selections": ["DONE"]}
    assert web.post(uri, headers=auth_headers(user), json=different).status_code == 409
    with env.app.begin() as c:
        assert (
            one(c, "SELECT count(*) AS n FROM vee_session_versions WHERE request_id=:r", r=rid).n
            == 6
        )
        record = one(
            c, "SELECT state FROM vee_session_versions WHERE request_id=:r AND version=4", r=rid
        )
        assert record.state["memory"]["facts"][1]["predecessor"] == "3:2:DONE"


def test_no_resurrection_or_refund_after_replacement(env, monkeypatch):
    web, user, _, path, done = screen(env, monkeypatch)
    no = write(web, user, path, done, "replace", 0, "NO")
    again = write(web, user, path, no, "replace", 0, "YES")
    assert [a["selections"] for a in again["answers"]] == [["YES"]]
    assert again["context"]["missing_progress"]
    assert again["asked_count"] == 1
    send(
        web,
        user,
        path,
        again,
        "open_context",
        409,
        question_id="Q11",
        action_ref="ACT_CONTEXT",
        operation="SCREEN_REQUEST",
    )
    assert again["knowledge"]["cards"][0]["id"] == "K35"


def test_ct10_independent_work_and_captured_alternative():
    bundle = load_bundle()
    first = Scope("OLD", direct=frozenset({"PAY"}))
    second = Scope("NEW", direct=frozenset({"FIRST"}))
    s = Session(bundle.digest, (first, second), memory=context_memory.Memory())
    for ref, operation, answer in (("OLD", "PAY", "DONE"), ("NEW", "FIRST", "NOT_STARTED")):
        s = s.open_context(bundle, s.version, ("Q11", ref, operation))
        s = s.answer(bundle, s.version, s.version, [answer], event=uuid4())
    a, b = s.project(bundle)
    assert "MONEY_SENT" in a.flags and "MONEY_SENT" not in b.flags
    s = s.retract(bundle, s.version, 1, event=uuid4())
    assert len(s.answers) == 1 and s.answers[0].issue.action_ref == "NEW"
    assert not any("MONEY_SENT" in item.flags for item in s.project(bundle))

    # Same task, same action. A DIRECT witness already bound at confirmation survives.
    base = Scope(
        "X",
        direct=frozenset({"SCREEN_REQUEST"}),
        flags=frozenset({"PERSONAL", "SUPPORT_UNVERIFIED", "ACCESS_GAP"}),
    )
    s = Session(
        bundle.digest,
        (base,),
        open_issue=Issue(0, "X", "Q15", True),
        memory=context_memory.Memory(),
    )
    s = s.answer(bundle, 0, 0, ["YES"], event=uuid4(), offer=False)
    s = s.open_context(bundle, 1, ("Q11", "X", "SCREEN_REQUEST"))
    s = s.answer(bundle, 2, 2, ["DONE"], event=uuid4())
    assert len(s.memory.facts[1].parents[0]) == 2
    s = s.retract(bundle, 3, 0, event=uuid4())
    assert [a.issue.number for a in s.answers] == [2]
    assert "SCREEN_SHARED" in s.project(bundle)[0].flags
    assert len(s.memory.facts[0].parents[0]) == 1
    # Substituting a later occurrence must invalidate support.
    changed = replace(s, base=(replace(base, origin_ref="later"),))
    assert not context_memory.effective(changed, bundle).answers
    assert "SCREEN_SHARED" not in changed.project(bundle)[0].flags


@pytest.mark.parametrize("case_id", ["CT02", "CT03", "CT04", "CT06", "CT08", "CT09", "CT12"])
@pytest.mark.parametrize("arm", ["a", "b"])
def test_other_context_branches_http(env, monkeypatch, case_id, arm):
    """Exercise the actual server issue for the remaining development pairs."""
    enable(monkeypatch)
    fixtures = {"CT04": "RECIPIENT", "CT06": "CHECK", "CT09": "RUSH"}
    if case_id in fixtures:
        web, user, _, path, start = setup_auto(env, monkeypatch, fixtures[case_id])
    else:
        web, user, _, path = new_uploaded_case(env)
        assert run_once(env.worker)
        start = open_session(
            web, user, path, {"CT03": "PAYMENT", "CT08": "AUTH"}.get(case_id, "SCREEN")
        )
    if case_id == "CT02":
        start = write(web, user, path, start, "answer", 0, "YES")
    if case_id in {"CT02", "CT09"}:
        start = progress(web, user, path, start)
    question = start["question"]
    assert question["question_id"] == CASES[case_id].question
    line, expected = getattr(CASES[case_id], arm)
    proposal = text(web, user, path, start, line)
    if expected in {"READ_ONLY", "CHOOSE"}:
        assert proposal["decision"] == expected
        current = web.get(path).json()
        assert current["version"] == start["version"] and current["question"] == question
    else:
        assert proposal["intent"] == "ANSWER" and proposal["selections"] == [expected]
        assert proposal["issue"] == question["issue"]
        current = confirm(web, user, path, start, proposal)
        assert current["version"] == start["version"] + 1
        assert current["answers"][-1]["selections"] == [expected]
    assert current["technical"] == start["technical"]
    if case_id == "CT04":
        assert current["decision"]["rule"] == ("R03" if arm == "a" else "R06")
        if arm == "a":
            assert current["knowledge"] is None and current["knowledge_deferred"]
    if case_id == "CT08":
        assert (current["decision"]["rule"] == "R01") == (arm == "b")
    if case_id == "CT03":
        assert (current["decision"]["rule"] == "R06") == (arm == "b")
    if case_id == "CT02":
        assert current["knowledge"]["cards"][0]["id"] == "K35"
    assert text(web, user, path, current, PROBE)["intent"] == "FOLLOW_UP"
    assert web.get(path).json()["context"] == current["context"]


@pytest.mark.parametrize("arm", ["a", "b"])
def test_ct10_selected_new_fee_contract(arm):
    """CT10 has two different actions. No HTTP creator can assert this fixture."""
    from backend.app.vee import context_preview
    from backend.app.vee.api_models import VeeTextPreview

    bundle = load_bundle()
    scopes = (Scope("OLD", direct=frozenset({"PAY"})), Scope("NEW", direct=frozenset({"FIRST"})))
    state = Session(bundle.digest, scopes, memory=context_memory.Memory())
    state = state.open_context(bundle, 0, ("Q11", "OLD", "PAY"))
    state = state.answer(bundle, 1, 1, ["DONE"], event=uuid4())
    state = state.open_context(bundle, 2, ("Q11", "NEW", "FIRST"))
    line, expected = getattr(CASES["CT10"], arm)
    draft = VeeTextPreview(
        mode="TEXT",
        expected_version=3,
        binding="1" * 64,
        bundle_digest=bundle.digest,
        text=line,
        issue=3,
    )
    proposal = context_preview.propose(state, draft, True)
    old, new = state.project(bundle)
    assert "MONEY_SENT" in old.flags and "MONEY_SENT" not in new.flags
    if expected == "CHOOSE":
        assert proposal.decision == "CHOOSE" and not proposal.selections
    else:
        assert proposal.issue == 3 and proposal.selections == ("DONE",)
        state = state.answer(bundle, 3, 3, proposal.selections, event=uuid4())
        assert "MONEY_SENT" in state.project(bundle)[1].flags
        assert state.memory.facts[1].parents == (("base:NEW:pinned:FIRST",),)
    assert state.project(bundle)[0] == old
    probe = draft.model_copy(
        update={"text": PROBE, "issue": None, "expected_version": state.version}
    )
    assert context_preview.propose(state, probe, True).intent == "FOLLOW_UP"


def test_later_request_cannot_inherit_open_progress_or_old_validation():
    bundle = load_bundle()
    initial = Scope("A", direct=frozenset({"PAY"}), origin_ref="first-occurrence")
    s = Session(bundle.digest, (initial,), memory=context_memory.Memory())
    opened = s.open_context(bundle, 0, ("Q11", "A", "PAY"))
    recent = replace(opened, base=(replace(initial, origin_ref="second-occurrence"),))
    assert recent.recheck_issue(bundle).open_issue is None
    assert ("Q11", "A", "PAY") not in recent.recheck_issue(bundle).context_options(bundle)

    # Swapping which payment was requested must not transfer a later issued progress question.
    pay = Scope("A", flags=frozenset({"PERSONAL", "PAYMENT_GAP"}))
    s = Session(bundle.digest, (pay,), memory=context_memory.Memory())._offer(bundle, lambda *_: ())
    prior = s.answer(bundle, 0, 0, ["TRANSFER"], event=uuid4())
    opened = prior.open_context(bundle, 1, ("Q11", "A", "PAY"))
    changed = opened.edit_answer(bundle, 2, 0, ["OTHER_PAY"], event=uuid4())
    assert not changed.open_issue and changed.asked == prior.asked
    assert "PAY" in changed.project(bundle)[0].confirmed


def test_no_cross_action_contamination_or_invalidating_independent_later_answers():
    bundle = load_bundle()
    base = Scope(
        "A",
        flags=frozenset(
            {"PERSONAL", "PAYMENT_GAP", "RECIPIENT_PRESENT", "ACCESS_GAP", "SUPPORT_UNVERIFIED"}
        ),
    )
    s = Session(bundle.digest, (base,), memory=context_memory.Memory())
    for num, (qid, code) in enumerate((("Q13", "TRANSFER"), ("Q04", "NO"), ("Q15", "YES"))):
        s = replace(s, asked=num + 1, open_issue=Issue(num, "A", qid, True), seen=s.seen | {qid})
        s = s.answer(bundle, num, num, [code], offer=False, event=uuid4())
    s = s.retract(bundle, 3, 0, event=uuid4())
    assert s.asked == 3 and not s.open_issue and "Q04" in s.seen
    assert [a.issue.question_id for a in s.answers] == ["Q15"]
    assert s.memory.facts[0].id == "3:2:YES"
    assert s.project(bundle)[0].confirmed == {"SCREEN_REQUEST"}


def test_changed_live_evidence_is_durable_on_next_command(env, monkeypatch):
    from backend.app.content_events.fixtures import evidence

    enable(monkeypatch)
    web, user, rid, path = new_uploaded_case(env, name="03-voice.mp4")
    with env.worker.begin() as c:
        row = one(c, "SELECT source_sha256 FROM analysis_requests WHERE request_id=:r", r=rid)
        evidence(c, rid, row.source_sha256)
    first = open_session(web, user, path)
    opened = progress(web, user, path, first)
    done = write(web, user, path, opened, "answer", 1, "DONE")
    assert done["context"]["facts"][-1]["source"] == "SELF_REPORT"
    # Existing trusted evidence is projected on reads and must never be copied into base.
    with env.app.begin() as c:
        assert service._latest(c, rid).state["base"][0]["action_ref"] == "ACT_UNKNOWN"
    with monkeypatch.context() as flags:
        flags.setattr(service, "with_current_evidence", lambda c, case, s: s)
        now = web.get(path).json()
        assert not now["answers"] and now["context"]["binding"] != done["context"]["binding"]
        write(web, user, path, done, "replace", 1, "NOT_STARTED", expected=409)
        stopped = send(web, user, path, now, "stop")
        assert stopped["context"]["revision"] == stopped["version"]
    restored = web.get(path)
    assert restored.status_code == 200
    assert restored.json()["answers"] == []
    assert restored.json()["context"]["facts"][0]["source"] == "DIRECT"
