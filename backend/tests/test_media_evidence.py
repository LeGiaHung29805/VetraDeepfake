import json
from datetime import timedelta
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

import pytest

from backend.app.evidence.media import Asset, Heatmap, clip_segments
from backend.app.jobs.runner import run_once
from backend.app.storage.db import execute
from backend.app.storage.transactions import Problem, now

from .test_analysis_lifecycle import SAMPLES, W, upload
from .test_identity_consent import U, client, post, signup
from .test_verification_history import Case


def path(case):
    return W + "/assessments/" + case.r + "/evidence"


def read(case):
    res = case.web.get(path(case), headers=case.headers)
    assert res.status_code == 200, res.text
    assert "no-store" in res.headers["cache-control"]
    assert "object_ref" not in res.text and "gradcam_png" not in res.text
    return res.json()


@pytest.mark.parametrize(
    ("name", "source", "start"),
    [
        ("01-voice.mp4", "ASR", 6000),
        ("02-voice.mp4", "OCR", 0),
        ("03-voice.mp4", "ASR", 6000),
        ("08.mp4", None, None),
        ("10-voice.mp4", "ASR", 6000),
        ("14-voice.mp4", "OCR", 6000),
    ],
)
def test_sc05_a06(env, name, source, start):
    x = Case(env, name)
    data = read(x)
    assert data["assessment_id"] == x.r and data["duration_ms"] == 18000
    assert data["version"] == "fixture-content-v2" and data["synthetic"]
    assert data["source_sha256"] == sha256((SAMPLES / name).read_bytes()).hexdigest()
    assert data["channels"]["sync"] == "abstain"
    assert data["missing_reasons"]["visual"] == "NO_FACE"
    if start is None:
        assert data["channels"]["audio"] == "missing"
        assert data["missing_reasons"]["audio"] == "NO_TRACK"
        assert data["missing_reasons"]["content"] == "NO_SEGMENT" and not data["evidence"]
        return
    [item] = data["evidence"]
    assert item["source"] == source and item["illustrative"] and item["seekable"]
    assert (item["start_ms"], item["end_ms"]) == (start, start + 6000)
    events = x.web.get(x.job).json().get("events", [])
    if name.startswith("03"):
        assert x.preview["events"] == events and events
    for event in events:
        assert all(item[k] == event[k] for k in ("id", "source", "start_ms", "end_ms"))
    x.post(
        "/feedback",
        {
            "request_id": x.r,
            "revision": 1,
            "target": "SEGMENT",
            "reason": "WRONG",
            "evidence_id": item["id"],
        },
    )


def test_ev01_same_digest_revocation(env):
    a = Case(env)
    b = Case(env, handle="bobby")
    first, second = read(a), read(b)
    assert first["source_sha256"] == second["source_sha256"]
    assert b.web.get(path(a)).status_code == 404
    assert a.web.get(path(b)).status_code == 404
    assert a.web.get(path(a).removeprefix("/web")).status_code == 401
    b.post(
        "/feedback",
        {
            "request_id": b.r,
            "revision": 1,
            "target": "SEGMENT",
            "reason": "WRONG",
            "evidence_id": first["evidence"][0]["id"],
        },
        status=422,
    )
    cookies = dict(a.web.cookies)
    assert post(a.web, U + "/auth/logout", {}, a.user["csrf_token"]).status_code == 204
    a.web.cookies.update(cookies)
    assert a.web.get(path(a)).status_code == 401
    b.post(
        "/feedback",
        {
            "request_id": b.r,
            "revision": 1,
            "target": "SEGMENT",
            "reason": "WRONG",
            "evidence_id": second["evidence"][0]["id"],
        },
    )
    assert b.web.delete(b.job, headers=b.headers | {"Idempotency-Key": uuid4().hex}).is_success
    assert b.web.get(path(b)).status_code == 404


def test_ev03_no_fallback_or_stale_target(env):
    x = Case(env)
    old = read(x)["evidence"][0]["id"]
    for change in [
        "xai_meta=NULL",
        "extractor_version='fixture-content-v1',start_ms=0,end_ms=1000",
    ]:
        with env.migrate.begin() as c:
            execute(c, "UPDATE evidence_items SET " + change + " WHERE request_id=:r", r=x.r)
        assert read(x)["missing_reasons"]["content"] == "NO_SEGMENT"
        assert "NO_SEGMENT" in x.web.get(x.job).json()["events"][0]["quality"]
        x.post(
            "/feedback",
            {
                "request_id": x.r,
                "revision": 1,
                "target": "SEGMENT",
                "reason": "WRONG",
                "evidence_id": old,
            },
            status=422,
        )


def test_v1_otp_observation_without_seek(env):
    web = client(env)
    u = signup(web, "legacy")
    rid = upload(web, u, "03-voice.mp4").json()["request_id"]
    path = W + "/assessments/" + rid + "/evidence"
    assert web.get(path).status_code == 409
    assert run_once(env.worker)
    with env.migrate.begin() as c:
        execute(
            c,
            """UPDATE evidence_items SET xai_meta=NULL, extractor_version='fixture-content-v1',
        start_ms=0,end_ms=1000 WHERE request_id=:r""",
            r=rid,
        )
    assert not web.get(path).json()["evidence"]
    event = web.get(W + "/jobs/" + rid).json()["events"][0]
    assert event["label"] == "AUTH" and "NO_SEGMENT" in event["quality"]
    session = post(web, W + "/verify/start", {"request_id": rid}, u["csrf_token"]).json()
    assert session["action"] == "PAUSE" and session["asked_count"] == 0
    assert not web.get(path).json()["evidence"]


def test_probe_derived_ev03():
    p = Path(__file__).parents[2] / "tests/fixtures/example"
    clip = json.loads((p / "clip.json").read_bytes())
    digest = sha256((p / "probe.mp4").read_bytes()).hexdigest()
    png = (p / "gradcam.png").read_bytes()
    r = uuid4()
    # The legacy probe lacks source crop metadata. Supply a test-only descriptor.
    asset = Asset(
        assessment_id=r,
        asset_id=uuid4(),
        source_sha256=digest,
        sha256=sha256(png).hexdigest(),
        expires_at=now() + timedelta(minutes=1),
        content_type="image/png",
        byte_length=len(png),
    )
    heatmap = Heatmap(
        frame_ms=2000,
        crop=(0, 0, 256, 256),
        target_class="REAL",
        model_version=clip["pipeline_id"],
        limitation="Illustrative test only",
        asset=asset,
    )
    segments = clip_segments(clip, r, digest, 5000, heatmap=heatmap)
    visual = [s for s in segments if s.source == "VISUAL"]
    assert [(s.start_ms, s.end_ms) for s in visual] == [(2000, 2001)]
    assert visual[0].quality == clip["video"]["quality"]
    audio = [s for s in segments if s.source == "AUDIO"]
    assert len(audio) == len(clip["xai"]["occlusion"]) > 0
    assert all(s.end_ms - s.start_ms == 200 for s in audio)
    assert all(s.heatmap is None for s in clip_segments(clip, r, digest, 5000))
    with pytest.raises(Problem, match="CLIP_MISMATCH"):
        clip_segments(clip, r, "a" * 64, 5000, heatmap=heatmap)
    with pytest.raises(Problem, match="INVALID_FRAME"):
        clip_segments(clip, r, digest, 5000, heatmap=heatmap.model_copy(update={"frame_ms": 2500}))
    with pytest.raises(Problem, match="NOT_FOUND"):
        clip_segments(clip, uuid4(), digest, 5000, heatmap=heatmap)
