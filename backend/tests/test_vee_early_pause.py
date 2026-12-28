"""OR-A01: no card lookup on the path to the first PAUSE response."""

from concurrent.futures import ThreadPoolExecutor
from threading import Event

import pytest

from backend.app.content_events.fixtures import evidence
from backend.app.jobs.runner import run_once
from backend.app.storage.db import one
from backend.app.vee import sample_knowledge, service
from backend.app.vee.engine import Scope

from .conftest import person
from .test_vee_local_context import send
from .test_vee_session_api import new_uploaded_case, open_session

EXTRA = "?include_pause_knowledge=true"


@pytest.fixture(autouse=True)
def enabled(monkeypatch):
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLE_KB", "1")


@pytest.mark.parametrize("attached", [False, True])
def test_pause_does_not_wait_for_cards(env, monkeypatch, attached):
    web, user, rid, path = new_uploaded_case(env, name="03-voice.mp4")
    if attached:
        assert run_once(env.worker)
    else:
        with env.worker.begin() as c:
            row = one(c, "SELECT source_sha256 FROM analysis_requests WHERE request_id=:r", r=rid)
            evidence(c, rid, row.source_sha256)

    # One immutable observation per start. A subsequent owner read must reload it.
    from backend.app.vee import api_inputs

    reads = []
    segments = api_inputs.segments_for

    def observed(c, request_id):
        reads.append(request_id)
        return segments(c, request_id)

    monkeypatch.setattr(api_inputs, "segments_for", observed)
    entered, release = Event(), Event()
    original = sample_knowledge.projection

    def delayed(*args):
        entered.set()
        assert release.wait(10)
        return original(*args)

    monkeypatch.setattr(sample_knowledge, "projection", delayed)
    with ThreadPoolExecutor(1) as pool:
        try:
            first = pool.submit(open_session, web, user, path)
            # Fail on the dependency itself, independently of machine speed.
            first.add_done_callback(lambda _: entered.set())
            assert entered.wait(10)
            assert first.done(), "PAUSE waited for the card reader"
            initial = first.result()
            assert len(reads) == 1
            assert initial["decision"]["action"] == "PAUSE"
            assert initial["technical"]["attachment"] == ("ATTACHED" if attached else "PENDING")
            assert initial["question"] is None and initial["asked_count"] == 0
            assert initial["knowledge"] is None and initial["explanation"] is None
            assert initial["knowledge_deferred"]
            entered.clear()
            extra = pool.submit(web.get, path + EXTRA)
            assert entered.wait(10) and not extra.done()
        finally:
            release.set()
        response = extra.result()
    assert len(reads) == 2
    assert response.status_code == 200
    later = response.json()
    assert not later["knowledge_deferred"]
    for field in ("version", "technical", "decision", "asked_count", "answers", "explanation"):
        assert initial[field] == later[field]


def test_pause_cards_recheck_revocation_and_failure(env, monkeypatch):
    scope = Scope("ACT_A", direct=frozenset({"SCREEN_REQUEST", "PRESS"}))
    monkeypatch.setattr(service, "initial_scopes", lambda _: (scope,))
    web, user, _, path = new_uploaded_case(env)
    first = open_session(web, user, path)
    assert first["decision"]["action"] == "PAUSE"
    assert first["knowledge"] is None and first["knowledge_deferred"]
    assert web.get(path + EXTRA).json()["knowledge"]["cards"][0]["id"] == "K35"
    with monkeypatch.context() as patch:
        def unavailable(_):
            raise OSError("unavailable")

        patch.setattr(sample_knowledge, "load_sample_kb", unavailable)
        fallback = web.get(path + EXTRA).json()
        assert fallback["knowledge"] is None and fallback["decision"] == first["decision"]

    final = send(web, user, path, first, "finalize")
    assert final["knowledge_deferred"] and final["knowledge"] is None
    with env.migrate.begin() as c:
        publisher = person(c, "publisher")
    with env.app.begin() as c:
        sample_knowledge.revoke(c, publisher, "CARD", "K35", "SOURCE_WITHDRAWN")
    after = web.get(path + EXTRA).json()
    assert after["knowledge"] is None and after["decision"] == first["decision"]
    assert after["version"] == final["version"]
    assert after["asked_count"] == 0 and after["explanation"] is None


def test_answer_triggers_pause_without_another_lookup(env, monkeypatch):
    web, user, _, path = new_uploaded_case(env)
    before = open_session(web, user, path, "AUTH")
    assert before["question"]["question_id"] == "Q01"
    assert not before["knowledge_deferred"]

    def unexpected(*args):
        pytest.fail("card lookup before warning")

    monkeypatch.setattr(sample_knowledge, "projection", unexpected)
    after = send(web, user, path, before, "answer", issue=0, selections=["READ"])
    assert after["decision"]["action"] == "PAUSE" and after["knowledge_deferred"]
    assert after["knowledge"] is None and after["explanation"] is None
    assert after["question"] is None and after["asked_count"] == before["asked_count"]
    assert after["technical"] == before["technical"]
    assert web.get(path).json()["decision"] == after["decision"]


def test_pinned_sample_metadata_matches_catalog():
    assert sample_knowledge.SAMPLE_DIGEST == sample_knowledge.load_sample_kb(
        sample_knowledge.CURRENT
    ).digest
