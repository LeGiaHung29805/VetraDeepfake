"""Frontend 007 rollout and mutually exclusive verification starts."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from .test_analysis_lifecycle import W, upload
from .test_identity_consent import client, signup
from .test_vee_session_api import API, auth_headers, open_session


def test_sample_rollout_and_rollback(env, monkeypatch):
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    web = client(env)
    user = signup(web, "protocol-owner")
    rid = upload(web, user).json()["request_id"]
    job = W + "/jobs/" + rid
    path = "/web" + API + rid
    assert web.get(job).json()["vee_protocol"] == "V2"
    open_session(web, user, path)
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "0")
    rolled_back = client(env)
    rolled_back.cookies.update(web.cookies)
    assert rolled_back.get(job).json()["vee_protocol"] == "V2_DISABLED"
    old = rolled_back.post(
        W + "/verify/start", json={"request_id": rid}, headers=auth_headers(user)
    )
    assert old.status_code == 409
    assert old.json()["code"] == "VERIFICATION_PROTOCOL_CONFLICT"
    assert rolled_back.get(path).json()["version"] == 0


def test_only_one_protocol_can_start_even_with_two_tabs(env):
    from backend.app.jobs.runner import run_once

    first = client(env)
    user = signup(first, "protocol-race")
    rid = upload(first, user).json()["request_id"]
    assert run_once(env.worker)
    second = client(env)
    second.cookies.update(first.cookies)
    barrier = Barrier(2)

    def send(web, path, body):
        barrier.wait(timeout=10)
        return web.post(path, json=body, headers=auth_headers(user))

    with ThreadPoolExecutor(max_workers=2) as pool:
        a = pool.submit(send, first, W + "/verify/start", {"request_id": rid})
        b = pool.submit(send, second, "/web" + API + rid, {})
        responses = [a.result(), b.result()]
    assert sorted(r.status_code for r in responses) == [200, 409]
    assert next(r for r in responses if r.status_code == 409).json()["code"] == (
        "VERIFICATION_PROTOCOL_CONFLICT"
    )


def test_existing_legacy_stays_legacy_when_sample_rollout_enabled(env, monkeypatch):
    from .test_verification_history import Case

    case = Case(env)
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    opted_in = client(env)
    opted_in.cookies.update(case.web.cookies)
    assert "vee_protocol" not in opted_in.get(W + "/jobs/" + case.r).json()
    response = opted_in.post("/web" + API + case.r, json={}, headers=auth_headers(case.user))
    assert response.status_code == 409
    assert response.json()["code"] == "VERIFICATION_PROTOCOL_CONFLICT"
