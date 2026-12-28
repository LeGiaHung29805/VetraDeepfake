"""Cross-layer D08/D09 controls on isolated local uploads. No network adapter."""

from uuid import UUID

import pytest

from backend.app.access.auth import bearer as authenticate
from backend.app.vee import auto_miss, explain, flex, retrieval, sample_knowledge, service

from .conftest import person
from .test_identity_consent import client
from .test_model_contract_gate import bearer
from .test_vee_explain_acceptance import saved
from .test_vee_local_context import option, send
from .test_vee_or24 import answer, setup_auto
from .test_vee_session_api import auth_headers, cmd_payload


@pytest.mark.parametrize("kind,target", [("CARD", "K39"), ("SOURCE", "D02")])
def test_old_tab_checks_current_proof_before_render(env, monkeypatch, kind, target):
    """Check cache reuse, a Q11 transition and rights on reads and old POST replay."""
    proofs = []
    original = retrieval.Reader.lookup

    def record(self, *args, **kwargs):
        proof = original(self, *args, **kwargs)
        proofs.append(proof)
        return proof

    monkeypatch.setattr(retrieval.Reader, "lookup", record)
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN")
    cmd = path + "/commands"
    body = cmd_payload(start, "answer", issue=start["question"]["issue"], selections=["YES"])
    headers = auth_headers(user)
    current = web.post(cmd, json=body, headers=headers).json()
    assert current["knowledge"]["cards"][0]["id"] == "K35"
    old = client(env)
    old.cookies.update(web.cookies)
    first = next(p for p in proofs if p.cards and p.cards[0]["id"] == "K35")
    assert not first.reused and first.checked_at
    proofs.clear()
    assert old.get(path).json()["knowledge"] == current["knowledge"]
    assert proofs[-1].reused and proofs[-1].checked_at > first.checked_at
    opened = send(web, user, path, current, "open_context", **option(current, "Q11"))
    proofs.clear()
    changed = answer(web, user, path, opened, "DONE")
    assert changed["knowledge"]["cards"][0]["id"] == "K39"
    second = next(p for p in proofs if p.cards and p.cards[0]["id"] == "K39")
    assert (
        not second.reused and second.scope != first.scope and second.checked_at > first.checked_at
    )
    assert old.post(cmd, json=body, headers=headers).json()["knowledge"] == changed["knowledge"]
    with env.migrate.begin() as c:
        publisher = person(c, "publisher")
    with env.app.begin() as c:
        sample_knowledge.revoke(c, publisher, kind, target, "SOURCE_WITHDRAWN")
    for request in (
        lambda: old.get(path),
        lambda: old.post(cmd, json=body, headers=headers),
        lambda: web.get(path),
    ):
        proofs.clear()
        result = request()
        assert result.status_code == 200
        view = result.json()
        assert view["knowledge"] is None and view["explanation"] is None
        assert view["technical"] == current["technical"] and view["decision"] == changed["decision"]
        assert proofs and all(
            not p.reused and p.status == "REVOKED" and p.checked_at > second.checked_at
            for p in proofs
        )
    assert saved(env, rid) is None


@pytest.mark.parametrize("change", ["pressure", "withdraw", "deadline"])
def test_receive_once_invalidation_before_commit(env, monkeypatch, change):
    pending = []
    dispatch = service.dispatch_explain
    monkeypatch.setattr(service, "dispatch_explain", lambda *args: pending.append(args))
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_GAP")
    state = answer(web, user, path, start, "YES")
    assert state["explanation"]["status"] == "PENDING" and len(pending) == 1
    token = bearer(env, web, realm="USER")
    validate = flex.validate
    supported = auto_miss._supported
    received = []

    def intervening(payload, raw):
        result = validate(payload, raw)
        attempt = saved(env, rid)
        assert attempt.received_at and attempt.status == "DISPATCHED"
        if change == "pressure":
            with env.app.begin() as c:
                changed = service.update_evidence(
                    c, authenticate(c, token, True), UUID(rid), 1, pressure=True
                )
                assert changed.decision.rule == "R04"
        if change == "withdraw":
            resp = web.post(path + "/explanation/withdraw", headers=auth_headers(user))
            assert resp.status_code == 200
        received.append(attempt.received_at)
        return result

    def boundary(*args):
        result = supported(*args)
        # Expire only at the final SQL write. All earlier gates saw a valid deadline.
        if change == "deadline":
            monkeypatch.setattr(explain, "_deadline", lambda row: received[0])
        return result

    monkeypatch.setattr(flex, "validate", intervening)
    monkeypatch.setattr(auto_miss, "_supported", boundary)
    dispatch(*pending[0])
    dispatch(*pending[0])
    row = saved(env, rid)
    assert received == [row.received_at] and row.dispatched_at <= row.received_at
    assert row.status == "FALLBACK" and row.variants is None and row.used_at is None
    if change == "deadline":
        assert row.reason == "TIMEOUT"
    else:
        assert row.reason in {"STALE_REVISION", "SOURCE_REVOKED"}
    view = web.get(path).json()
    assert view["decision"]["action"] == ("PAUSE" if change == "pressure" else "VERIFY")
    assert view["technical"] == start["technical"]
    assert view["explanation"]["status"] == "FALLBACK"
