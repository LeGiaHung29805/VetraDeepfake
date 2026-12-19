from pathlib import Path
from subprocess import CalledProcessError
from uuid import uuid4

import pytest

from backend.app.analysis.service import MAX_BYTES, validate_probe
from backend.app.jobs.leases import claim, complete
from backend.app.jobs.runner import run_once
from backend.app.storage.db import execute
from backend.app.storage.transactions import Problem

from .test_identity_consent import U, client, post, signup

SAMPLES = Path(__file__).parents[2] / "frontend/public/samples"
W = "/web" + U


def upload(web, user, name="01-voice.mp4", key="test", data=None, content=None):
    notice = web.get(W + "/retention").json()
    return web.post(
        W + "/analyze",
        files={
            "media": (
                "ignored.bin",
                (SAMPLES / name).read_bytes() if content is None else content,
                "application/octet-stream",
            )
        },
        data=data,
        headers={
            "Idempotency-Key": key,
            "X-CSRF-Token": user["csrf_token"],
            "Origin": "https://testserver",
            "Retention-Policy": notice["policy_version"],
            "Retention-Notice": notice["notice_version"],
        },
    )


def test_boundaries():
    meta = {
        "format": {"duration": "30", "format_name": "mov,mp4"},
        "streams": [{"codec_type": "video", "width": 4096, "height": 2304}],
    }
    validate_probe(MAX_BYTES, meta)
    with pytest.raises(Problem) as err:
        validate_probe(MAX_BYTES + 1, meta)
    assert err.value.status == 413
    for k, v in [("duration", "30.001"), ("height", 2305), ("width", 0)]:
        with pytest.raises(Problem) as err:
            validate_probe(1, {**meta, "streams": [meta["streams"][0] | {k: v}]})
        assert err.value.status == 422


def test_admission(env):
    web = client(env)
    user = signup(web, "Alice")
    assert web.get(U + "/health").status_code == 401
    assert web.get(W + "/health").status_code == 200
    assert web.get(W + "/ready").status_code == 200
    assert upload(web, user, content=b"not media").status_code == 415
    assert upload(web, user, content=b"0123ftypother").status_code == 403
    assert upload(web, user, content=bytes(MAX_BYTES + 1)).status_code == 413
    assert upload(web, user, data={"clip.json": "{}"}).status_code == 400
    with env.migrate.begin() as c:
        assert execute(c, "select count(*) from analysis_requests").scalar_one() == 0
        execute(c, "delete from model_pointers")
    assert web.get(W + "/ready").status_code == 503
    assert upload(web, user).status_code == 503


def test_two_owners_and_late_completion(env):
    a, b = client(env), client(env)
    ua, ub = signup(a, "alice"), signup(b, "bobby")
    res = upload(a, ua)
    assert res.status_code == 202, res.text
    url = "/web" + res.headers["location"]
    assert upload(a, ua).json() == res.json()
    assert upload(a, ua, data={"include_explanation": "true"}).status_code == 409
    assert b.get(url).status_code == 404 and b.get(W + "/assessments").json() == {"items": []}
    assert upload(b, ub).json()["request_id"] != res.json()["request_id"]

    def delete(w, u):
        return w.delete(
            url,
            headers={
                "Origin": "https://testserver",
                "Idempotency-Key": "d",
                "X-CSRF-Token": u["csrf_token"],
            },
        )

    assert delete(b, ub).status_code == 404
    with env.worker.begin() as c:
        job = claim(c, "late")
    assert a.get(url).json()["vee_state"] == "EXTRACTING"
    receipt = delete(a, ua)
    assert receipt.status_code == 202 and receipt.json() == delete(a, ua).json()
    assert a.get(url).status_code == 404 and upload(a, ua).status_code == 404
    with pytest.raises(Problem, match="LEASE_LOST"), env.worker.begin() as c:
        complete(c, job, None)
    assert run_once(env.worker)
    assert not run_once(env.worker)
    from backend.app.storage.purge import purge

    receipt_url = W + "/deletions/" + receipt.json()["event_id"]
    assert receipt.json()["vee_state"] == "DELETION_PENDING"
    assert a.get(receipt_url).json()["vee_state"] == "CANCELLED"
    assert b.get(receipt_url).status_code == 404
    assert purge(env.purge, job.request_id, lambda _: None)
    assert a.get(receipt_url).json()["vee_state"] == "DELETION_DONE"
    assert b.get(receipt_url).status_code == 404
    assert post(b, U + "/auth/logout", {}, ub["csrf_token"]).status_code == 204
    assert b.get(W + "/assessments").status_code == 401


def test_results(env, monkeypatch):
    web = client(env)
    user = signup(web, "Alice")
    for name, status in [("01-voice.mp4", "OK"), ("08.mp4", "ABSTAIN")]:
        res = upload(web, user, name, uuid4().hex)
        assert res.status_code == 202, res.text
        assert run_once(env.worker)
        item = web.get("/web" + res.headers["location"]).json()
        assert item["state"] == "COMPLETED" and item["technical"]["status"] == status
        assert item["vee_state"] == ("RESULT_AVAILABLE" if status == "OK" else "ABSTAIN")
        assert item["reason_code"] == "MEDIA_EXPIRED" and item["simulated"]
    page = web.get(W + "/assessments?limit=1").json()
    other = web.get(W + "/assessments", params={"limit": 1, "cursor": page["next_cursor"]}).json()
    assert len(other["items"]) == 1 and other["items"] != page["items"]
    monkeypatch.setattr(
        "backend.app.jobs.runner.measure", lambda *a: (_ for _ in ()).throw(OSError())
    )
    res = upload(web, user, key="fail")
    assert run_once(env.worker)
    item = web.get("/web" + res.headers["location"]).json()
    assert item["state"] == "FAILED" and item["reason_code"] == "INFERENCE_FAILED"
    assert item["vee_state"] == "INCONCLUSIVE"

    def decode_failure(_):
        raise CalledProcessError(1, "ffmpeg")

    monkeypatch.setattr("backend.app.jobs.runner.measure", decode_failure)
    bad = upload(web, user, key="decode")
    assert bad.status_code == 202
    assert run_once(env.worker)
    item = web.get("/web" + bad.headers["location"]).json()
    assert item["reason_code"] == "DECODE_FAILED" and item["vee_state"] == "DECODE_ERROR"


def test_exact_upload_limit_and_queue(env, tmp_path, monkeypatch):
    import hashlib
    import subprocess

    from backend.app.analysis import service
    from backend.app.analysis.store import accept

    web = client(env)
    user = signup(web, "alice")
    path = tmp_path / "boundary.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=black:s=16x16:r=1:d=30",
            "-c:v",
            "mpeg4",
            str(path),
        ],
        check=True,
    )
    pad = MAX_BYTES - path.stat().st_size
    with path.open("ab") as f:
        f.write(pad.to_bytes(4, "big") + b"free")
        f.truncate(MAX_BYTES)
    content = path.read_bytes()
    # Extend only the isolated test fixture lookup. No private media reaches FFprobe.
    monkeypatch.setattr(service, "SAMPLES", tmp_path)
    monkeypatch.setitem(service.FIXTURES, hashlib.sha256(content).hexdigest(), path.name)
    res = upload(web, user, content=content)
    assert res.status_code == 202, res.text
    with env.app.begin() as c:
        for i in range(15):
            accept(c, env.b, str(i), bytes(32))
    blocked = upload(web, user, content=content, key="another")
    assert blocked.status_code == 429 and blocked.headers["retry-after"] == "60"
    assert upload(web, user, content=content).json() == res.json()


def test_web_identity_and_missing_dependencies(env, monkeypatch):
    from backend.app.analysis import service

    web = client(env)
    first = signup(web, "alice")
    user = signup(web, "bobby")
    assert (
        web.get(W + "/assessments", headers={"X-CSRF-Token": first["csrf_token"]}).status_code
        == 403
    )
    assert (
        web.get(W + "/health", headers={"Authorization": "Bearer from-browser"}).status_code == 403
    )
    assert upload(web, first).status_code == 403
    monkeypatch.setattr(service.shutil, "which", lambda _: None)
    assert web.get(W + "/ready").status_code == 503
    assert upload(web, user).status_code == 503
    assert web.get(W + "/health").status_code == 200
