"""C03 safety boundaries. Use the existing local simulation only for orchestration checks."""

from dataclasses import replace
from uuid import UUID

import pytest

from backend.app.jobs.runner import run_once
from backend.app.storage.db import one
from backend.app.vee import auto_miss, service
from backend.app.vee.bundle import load_bundle

from .fixtures.vee_context_cases import CASES
from .test_vee_context_preview import preview
from .test_vee_explain_acceptance import saved
from .test_vee_local_context import option, send
from .test_vee_memory import enable, write
from .test_vee_or24 import setup_auto
from .test_vee_revision import confirm, lifecycle, progress, text
from .test_vee_session_api import auth_headers, new_uploaded_case, open_session


@pytest.fixture
def deferred(monkeypatch):
    pending = []
    dispatch = service.dispatch_explain
    monkeypatch.setattr(service, "dispatch_explain", lambda *args: pending.append(args))
    return pending, dispatch


def no_lookup(*args, **kwargs):
    pytest.fail("must not wait on the KB during early PAUSE")


@pytest.mark.parametrize("arm", ["a", "b"])
def test_ct07_direct_auth_survives_progress_edit(env, monkeypatch, arm):
    enable(monkeypatch)
    web, user, rid, path, start = setup_auto(env, monkeypatch, "OTP")
    assert start["decision"]["rule"] == "R01"
    assert start["context"]["facts"][0]["source"] == "DIRECT"
    monkeypatch.setattr(service, "_sample_card_ids", no_lookup)
    monkeypatch.setattr(auto_miss.retrieval.Reader, "lookup", no_lookup)
    opened = progress(web, user, path, start)
    done = write(web, user, path, opened, "answer", 1, "DONE")
    draft = text(web, user, path, done, getattr(CASES["CT07"], arm)[0])
    assert draft["impact"]["remove"] == ["SECRET_SHARED"]
    assert draft["impact"]["keep"] == ["AUTH"]
    changed = confirm(web, user, path, done, draft)
    assert changed["technical"] == start["technical"]
    assert changed["decision"] == start["decision"]
    assert changed["knowledge"] is None and changed["knowledge_deferred"]
    assert [a["selections"] for a in changed["answers"]] == (
        [["NOT_STARTED"]] if arm == "a" else []
    )
    assert not saved(env, rid)
    lifecycle(web, user, path, changed)


def test_pending_p1_and_no_kb_before_pause(env, monkeypatch):
    enable(monkeypatch)
    monkeypatch.setenv("VETRA_VEE_EXPLAIN_SIMULATION", "1")
    monkeypatch.setenv("VETRA_VEE_AUTO_MISS", "1")
    monkeypatch.setenv("VETRA_VEE_AUTO_FIXTURE", "INSTALL_RUSH")
    web, user, rid, path = new_uploaded_case(env)
    start = open_session(web, user, path)
    assert start["technical"]["attachment"] == "PENDING"
    assert (
        write(web, user, path, start, "answer", 0, "YES", expected=409)["code"]
        == "VEE_TECHNICAL_PENDING"
    )
    assert run_once(env.worker)
    assert (
        write(web, user, path, start, "answer", 0, "YES", expected=409)["code"]
        == "VEE_CONTEXT_CHANGED"
    )
    ready = web.get(path).json()
    with monkeypatch.context() as flags:
        flags.setattr(auto_miss.retrieval.Reader, "lookup", no_lookup)
        urgent = write(web, user, path, ready, "answer", 0, "YES")
    assert urgent["decision"]["action"] == "PAUSE" and not urgent["knowledge"]
    assert urgent["technical"] == ready["technical"] and not saved(env, rid)
    assert urgent["asked_count"] == 1 and urgent["question"] is None


@pytest.mark.parametrize("stage", ["reserve", "claim", "finish", "read"])
def test_explain_cannot_outlive_support(env, monkeypatch, deferred, stage):
    enable(monkeypatch)
    pending, dispatch = deferred
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_GAP")
    draft = preview(web, user, path, start, text="Họ bảo chia sẻ màn hình")
    assert len(pending) == 0 and not saved(env, rid)
    if stage == "reserve":
        original = auto_miss.selection

        def pending_proof(state, bundle):
            hit, scope = original(state, bundle)
            return hit, replace(scope, flags=scope.flags | {"PENDING"})

        monkeypatch.setattr(auto_miss, "selection", pending_proof)
        write(web, user, path, start, "answer", 0, "YES")
        assert len(pending) == 0 and not saved(env, rid)
        return
    ready = confirm(web, user, path, start, draft)
    assert ready["explanation"] == {"status": "PENDING"} and len(pending) == 1

    def context(c):
        return service._dispatch_context(c, *pending[0][1:])

    if stage == "finish":
        with env.app.begin() as c:
            claim = auto_miss.claim(c, *context(c))
            assert claim
    if stage == "read":
        dispatch(*pending[0])
        assert web.get(path).json()["explanation"]["status"] == "READY"
    changed = write(web, user, path, ready, "replace", 0, "NO")
    assert changed["explanation"]["status"] == "FALLBACK"
    assert len(pending) == 1
    if stage == "finish":
        with env.app.begin() as c:
            auto_miss.finish(c, *context(c), claim[1], ["stale"], None)
    if stage == "claim":
        with env.app.begin() as c:
            assert not auto_miss.claim(c, *context(c))
    after = write(web, user, path, changed, "replace", 0, "YES")
    assert after["explanation"]["status"] == "FALLBACK"
    assert web.get(path).json()["explanation"]["status"] == "FALLBACK"
    assert len(pending) == 1 and saved(env, rid).status == "FALLBACK"


def test_pinned_support_and_independent_q07_do_not_rearm(env, monkeypatch, deferred):
    enable(monkeypatch)
    pending, dispatch = deferred
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_GAP")
    first = write(web, user, path, start, "answer", 0, "YES")
    same = write(web, user, path, first, "replace", 0, "YES")
    q07 = send(web, user, path, same, "open_context", **option(same, "Q07"))
    source = write(web, user, path, q07, "answer", 3, "POST")
    assert source["context"]["revision"] == 4
    assert len(pending) == 1
    with env.app.begin() as c:
        row = service._latest(c, UUID(rid))
        assert row.state["auto"]["evidence_revision"] == 1
        assert row.state["risk_revision"] == 1
        n = one(
            c,
            "SELECT max(evidence_revision) AS rev FROM vee_risk_shadow WHERE request_id=:r",
            r=rid,
        )
        assert n.rev == 1
        case, active, bundle = service._dispatch_context(c, *pending[0][1:])
        evidence = active.memory.facts[0]
        assert evidence.question == "Q15"
        # Even identical resulting flags may have a different evidence occurrence.
        shifted = replace(
            active,
            memory=replace(active.memory, facts=(replace(evidence, id="4:0:YES", revision=4),)),
        )
        proof = auto_miss.lookup(
            active, *auto_miss.selection(active, bundle), auto_miss.reader(c, case, active, True)
        )
        assert (
            auto_miss.check(c, case, shifted, bundle, saved(env, rid), True, proof)[0]
            == "STALE_REVISION"
        )
        for flag in ("NO_RIGHTS", "CONFLICT", "PENDING", "REVIEW_SCOPE"):
            base = active.base[0]
            changed = replace(active, base=(replace(base, flags=base.flags | {flag}),))
            assert auto_miss.eligibility(c, case, changed, load_bundle(), proof, True)[1] is None
    final = send(web, user, path, source, "finalize")
    assert final["explanation"]["status"] == "PENDING"
    dispatch(*pending[0])
    assert web.get(path).json()["explanation"]["status"] == "READY"
    reopened = send(web, user, path, final, "reopen")
    assert reopened["state"] == "STOPPED" and reopened["explanation"]["status"] == "FALLBACK"
    assert len(pending) == 1


def test_closing_open_child_and_withdrawal_of_explanation(env, monkeypatch, deferred):
    enable(monkeypatch)
    pending, dispatch = deferred
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_GAP")
    first = write(web, user, path, start, "answer", 0, "YES")
    opened = progress(web, user, path, first)
    result = web.post(path + "/explanation/withdraw", headers=auth_headers(user), json={})
    assert result.status_code == 200
    assert result.json()["context"] == opened["context"]
    draft = preview(web, user, path, opened, op="retract", issue=0)
    assert draft["impact"]["closes_progress"] and draft["impact"]["removed_facts"]
    withdrawn = confirm(web, user, path, opened, draft)
    assert not withdrawn["question"] and withdrawn["asked_count"] == 1
    assert not withdrawn["context"]["facts"]
    write(web, user, path, withdrawn, "answer", 2, "DONE", expected=409)
    dispatch(*pending[0])
    assert not saved(env, rid).variants and len(pending) == 1


def test_server_origin_hint_valid_and_single_issuance(env, monkeypatch):
    enable(monkeypatch)
    web, user, _, path, session = setup_auto(env, monkeypatch, "ORIGIN")
    assert session["question"] and session["question"]["question_id"] == "Q05"
    latest = web.get(path).json()
    assert latest["question"] == session["question"]
    answer = write(web, user, path, latest, "answer", 0, "FORWARDED")
    assert answer["answers"][0]["issue"] == 0
    changed = write(web, user, path, answer, "retract", 0)
    assert not changed["answers"] and changed["asked_count"] == 1
    assert changed["question"] is None
