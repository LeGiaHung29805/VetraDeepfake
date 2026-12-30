"""The ephemeral context proposal cannot spend a turn or write a command."""

from uuid import uuid4

from backend.app.jobs.runner import run_once
from backend.app.storage.db import execute, one

from .test_identity_consent import client, signup
from .test_vee_local_context import option, send
from .test_vee_memory import enable, write
from .test_vee_session_api import auth_headers, new_uploaded_case, open_session


def payload(view, **fields):
    return dict(
        mode="TEXT" if "text" in fields else "CHOICE",
        expected_version=view["version"],
        bundle_digest=view["bundle_digest"],
        binding=view["context"]["binding"],
        **fields,
    )


def preview(web, user, path, view, *, status=200, key=None, **fields):
    result = web.post(
        path + "/context-preview", json=payload(view, **fields), headers=auth_headers(user, key)
    )
    assert result.status_code == status, result.text
    assert "no-store" in result.headers["cache-control"]
    if fields.get("text"):
        assert fields["text"] not in result.text
    return result.json()


def test_preview_owner_version_dedupe_no_mutation(env, monkeypatch, caplog):
    enable(monkeypatch)
    web, user, rid, path = new_uploaded_case(env)
    view = open_session(web, user, path, "SCREEN")
    assert run_once(env.worker)
    preview(web, user, path, view, status=409, text="Đã làm rồi")
    view = web.get(path).json()
    uri = path + "/context-preview"
    sentence = "Họ bảo em chia sẻ màn hình"
    key = uuid4().hex
    data = payload(view, text=sentence)
    denied = web.post(
        uri, json=data, headers={"Origin": "https://testserver", "Idempotency-Key": key}
    )
    assert denied.status_code == 403
    other = client(env)
    stranger = signup(other, "preview-other")
    assert other.post(uri, json=data, headers=auth_headers(stranger)).status_code == 404
    first = preview(web, user, path, view, key=key, text=sentence)
    assert (first["selections"], first["issue"], first["intent"]) == (["YES"], 0, "ANSWER")
    assert first["impact"]["before"] is None and first["impact"]["after"] == "Có"
    assert first == preview(web, user, path, view, key=key, text=sentence)
    preview(web, user, path, view, key=key, status=409, text="Họ không yêu cầu")
    preview(web, user, path, view, text=sentence, issue=22, status=409)
    for field in ("binding", "bundle_digest"):
        response = web.post(uri, json=data | {field: "0" * 64}, headers=auth_headers(user))
        assert response.status_code == 409
    assert web.get(path).json()["context"] == view["context"]
    with env.app.begin() as c:
        assert (
            one(c, "SELECT count(*) AS n FROM vee_session_versions WHERE request_id=:r", r=rid).n
            == 1
        )
        assert not one(c, "SELECT 1 FROM vee_explain_attempts WHERE request_id=:r", r=rid)
        assert sentence not in str(
            one(c, "SELECT state FROM vee_session_versions WHERE request_id=:r", r=rid)
        )
    assert sentence not in caplog.text
    new = write(web, user, path, view, "answer", 0, "YES")
    preview(web, user, path, view, key=key, status=409, text=sentence)
    preview(web, user, path, new, op="answer", issue=0, selections=["YES"], status=409)
    assert (
        preview(web, user, path, new, text="Tôi đã chia sẻ màn hình rồi")["reason"]
        == "NO_ELIGIBLE_TARGET"
    )
    assert preview(web, user, path, new, text="Giờ sao?")["intent"] == "FOLLOW_UP"
    progress = send(web, user, path, new, "open_context", **option(new, "Q11"))
    assert preview(web, user, path, progress, text="Đang chuẩn bị chia sẻ")["selections"] == [
        "PREPARING"
    ]
    preview(web, user, path, progress, op="answer", issue=2, selections=["PARTIAL"], status=422)
    done = write(web, user, path, progress, "answer", 2, "DONE")
    before = preview(web, user, path, done, op="retract", issue=2)["impact"]
    assert before["remove"] == ["SCREEN_SHARED"] and "SCREEN_REQUEST" in before["keep"]
    assert before["closes_progress"] and before["progress_after"] is None
    assert len(before["kept_facts"]) == 1 and before["removed_facts"] == []
    parent = preview(web, user, path, done, text="Rút lời họ yêu cầu chia sẻ")
    assert parent["issue"] == 0 and len(parent["impact"]["removed_facts"]) == 1
    assert web.get(path).json()["version"] == done["version"]
    closed = send(web, user, path, done, "finalize")
    preview(web, user, path, closed, text=sentence, status=409)
    with env.migrate.begin() as c:
        execute(c, "UPDATE analysis_requests SET deleted_at=now() WHERE request_id=:r", r=rid)
    preview(web, user, path, done, text=sentence, status=404)


def test_preview_validation_and_sensitive_refusal(env, monkeypatch, caplog):
    enable(monkeypatch)
    web, user, _, path = new_uploaded_case(env)
    view = open_session(web, user, path, "AUTH")
    data = payload(view, text="xin chào")
    secret = "OTP là 012345"
    for invalid in (
        {"text": " "},
        {"text": "á" * 513},
        {"text": "a\u0000b"},
        {"text": "a\u200bb"},
        {"text": secret, "rule": "TEST"},
        {"text": secret, "selections": ["YES"]},
        {"text": secret, "client_event_id": str(uuid4())},
        {"text": "a\u0301" * 512 + "\u0301"},
        {"issue": True},
        {"mode": "CHOICE", "op": "retract", "issue": 0},
    ):
        response = web.post(
            path + "/context-preview", json=data | invalid, headers=auth_headers(user)
        )
        assert response.status_code == 422 and secret not in response.text
    key = uuid4().hex
    result = preview(web, user, path, view, key=key, text=secret)
    assert result["decision"] == "BLOCK" and not result["spans"]
    assert result["impact"] is None and result["issue"] is None
    assert secret not in caplog.text
    assert preview(web, user, path, view, key=key, text="Họ bảo đọc mã")["selections"] == ["READ"]
    preview(web, user, path, view, text="a\u0301" * 512)
    preview(web, user, path, view, op="replace", issue=0, selections=["READ"], status=409)
    preview(web, user, path, view, op="retract", issue=0, selections=None, status=422)
    assert web.get(path).json()["version"] == 0
