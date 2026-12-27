"""C01: structured claims only, with scope, origin, revision and owner checks."""

from uuid import uuid4

import pytest

from backend.app.jobs.runner import run_once
from backend.app.storage.db import execute, one
from backend.app.vee import service
from backend.app.vee.bundle import load_bundle

from .test_identity_consent import client, signup
from .test_vee_local_context import option, send
from .test_vee_session_api import auth_headers, cmd_payload, new_uploaded_case, open_session


def enable(monkeypatch):
    for key in ("VETRA_VEE_CONTEXT_V2", "VETRA_VEE_V2_SAMPLES", "VETRA_VEE_V2_SAMPLE_KB"):
        monkeypatch.setenv(key, "1")


def write(web, user, path, view, op, issue, *codes, expected=200):
    return send(
        web,
        user,
        path,
        view,
        op,
        expected,
        issue=issue,
        binding=view["context"]["binding"],
        **({"selections": list(codes)} if codes else {}),
    )


def test_owner_memory_rebuild_and_forget(env, monkeypatch):
    enable(monkeypatch)
    web, user, rid, path = new_uploaded_case(env)
    assert run_once(env.worker)
    initial = open_session(web, user, path, "SCREEN")
    first = write(web, user, path, initial, "answer", 0, "YES")
    assert first["context"]["revision"] == 1
    assert first["context"]["facts"][0]["source"] == "SELF_REPORT"
    context = send(web, user, path, first, "open_context", **option(first, "Q11"))
    assert context["version"] == 2 and context["context"]["revision"] == 1
    body = cmd_payload(
        context, "answer", issue=2, selections=["DONE"], binding=context["context"]["binding"]
    )
    done = web.post(path + "/commands", json=body, headers=auth_headers(user)).json()
    assert done["context"]["revision"] == 3
    assert [f["issue"] for f in done["context"]["facts"]] == [0, 2]
    assert "đã" in done["context"]["facts"][1]["value"].lower()
    assert done["knowledge"]["cards"][0]["id"] == "K39"
    assert web.get(path).json()["context"] == done["context"]
    with env.app.begin() as c:
        row = one(c, "SELECT * FROM vee_session_versions WHERE request_id=:r AND version=3", r=rid)
        assert row.state["base"][0]["confirmed"] == []
        restored = service._decode(row, load_bundle())
        parent, child = restored.memory.facts
        assert child.parents == ((parent.id,),)
        assert child.event == body["client_event_id"]
        assert child.action_ref == parent.action_ref == "ACT_CONTEXT"
        assert child.issue == 2 and child.operation == "SCREEN_REQUEST"
        assert child.revision == 3 and parent.revision == 1
        assert child.event not in str(done["context"])
    same = write(web, user, path, done, "replace", 2, "DONE")
    assert same["version"] == 4 and same["context"]["revision"] == 3
    assert same["context"]["binding"] != done["context"]["binding"]
    assert same["technical"] == initial["technical"]
    other = client(env)
    signup(other, "memory-stranger")
    assert other.get(path).status_code == 404
    with env.migrate.begin() as c:
        execute(c, "UPDATE analysis_requests SET deleted_at=now() WHERE request_id=:r", r=rid)
    assert web.get(path).status_code == 404
    assert web.post(path + "/commands", json=body, headers=auth_headers(user)).status_code == 404


def test_late_technical_result_changes_binding_not_version(env, monkeypatch):
    enable(monkeypatch)
    web, user, _, path = new_uploaded_case(env)
    pending = open_session(web, user, path, "SCREEN")
    assert run_once(env.worker)
    view = web.get(path).json()
    assert pending["version"] == view["version"] == 0
    assert pending["context"]["binding"] != view["context"]["binding"]
    assert (
        write(web, user, path, pending, "answer", 0, "YES", expected=409)["code"]
        == "VEE_CONTEXT_CHANGED"
    )
    assert (
        send(web, user, path, view, "answer", 409, issue=0, selections=["YES"])["code"]
        == "VEE_CONTEXT_CHANGED"
    )
    assert web.get(path).json()["answers"] == []


def test_corrupt_memory_fails_closed_and_legacy_has_no_memory():
    import json
    from types import SimpleNamespace

    from backend.app.storage.transactions import Problem
    from backend.app.vee.session import Session

    bundle = load_bundle()
    state = Session(bundle.digest, ())
    raw = json.loads(service._encode(state))
    row = SimpleNamespace(state=raw, version=0, bundle_digest=bundle.digest)
    assert service._decode(row, bundle).memory is None
    for invalid in (
        {"profile": "UNREVIEWED"},
        {"profile": "CONTEXT_V2", "revision": 5},
        {"facts": [{"event": str(uuid4()), "id": "x", "parents": [["x"]]}]},
    ):
        raw["memory"] = invalid
        with pytest.raises(Problem):
            service._decode(row, bundle)


def test_cross_org_expiration_and_physical_purge(env, monkeypatch):
    from datetime import timedelta
    from uuid import UUID

    from backend.app.access import scope
    from backend.app.storage.purge import purge

    from .test_analysis_lifecycle import W
    from .test_vee_context_preview import preview

    enable(monkeypatch)
    web, user, rid, path = new_uploaded_case(env)
    initial = open_session(web, user, path, "SCREEN")
    answer = write(web, user, path, initial, "answer", 0, "YES")
    other = client(env)
    stranger = signup(other, "other-org")
    with env.migrate.begin() as c:
        org = execute(
            c, "INSERT INTO organizations(code) VALUES('other-memory') RETURNING org_id"
        ).scalar_one()
        execute(c, "UPDATE principals SET org_id=:o WHERE principal_id=:u", o=org, u=stranger["id"])
        expires = one(
            c, "SELECT expires_at FROM analysis_requests WHERE request_id=:r", r=rid
        ).expires_at
    assert other.get(path).status_code == 404
    preview(other, stranger, path, answer, op="retract", issue=0, status=404)
    with monkeypatch.context() as clock:
        clock.setattr(scope, "now", lambda: expires + timedelta(seconds=1))
        assert web.get(path).status_code == 404
        preview(web, user, path, answer, text="Rút lời họ yêu cầu chia sẻ", status=404)
    assert web.delete(W + "/jobs/" + rid, headers=auth_headers(user)).status_code == 202
    assert web.get(path).status_code == 404
    assert purge(env.purge, UUID(rid), lambda _: None)
    with env.migrate.begin() as c:
        assert not one(c, "SELECT 1 FROM vee_session_versions WHERE request_id=:r", r=rid)
        assert not one(c, "SELECT 1 FROM analysis_requests WHERE request_id=:r", r=rid)


def test_forbid_cross_target_parent_and_unknown_predecessor(env, monkeypatch):
    from copy import deepcopy
    from types import SimpleNamespace

    from backend.app.storage.transactions import Problem

    enable(monkeypatch)
    web, user, rid, path = new_uploaded_case(env)
    view = open_session(web, user, path, "SCREEN")
    answered = write(web, user, path, view, "answer", 0, "YES")
    opened = send(web, user, path, answered, "open_context", **option(answered, "Q11"))
    write(web, user, path, opened, "answer", 2, "DONE")
    with env.app.begin() as c:
        row = service._latest(c, rid)
        for change in (
            {"parents": [["base:ACT_OTHER:pinned:SCREEN_REQUEST"]]},
            {"parents": [["base:ACT_CONTEXT:pinned:AUTH"]]},
            {"predecessor": "3:2:DONE"},
            {"predecessor": "1:0:YES"},
            {"predecessor": "bogus"},
            {"event": "bad"},
        ):
            raw = deepcopy(row.state)
            raw["memory"]["facts"][1].update(change)
            with pytest.raises(Problem):
                service._decode(SimpleNamespace(**(dict(row) | {"state": raw})), load_bundle())
