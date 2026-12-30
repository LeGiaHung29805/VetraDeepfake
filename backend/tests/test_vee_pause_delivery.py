"""The final response is the commit point for a PAUSE observation."""

import asyncio
from time import perf_counter_ns
from types import SimpleNamespace

import pytest
from starlette.background import BackgroundTasks
from starlette.responses import Response

from backend.app.monitoring import vee_steps as steps


@pytest.mark.parametrize("outcome", ["ok", "no_shadow", "failed", "cancel", "id_error"])
def test_pause_registration_follows_delivery(monkeypatch, outcome):
    monkeypatch.setenv("VETRA_VEE_MONITORING", "1")
    events = []
    batches = []
    background = BackgroundTasks()

    def dispatch():
        events.append("shadow")
        steps.record_background("SHADOW", "SHADOW", 1)

    if outcome != "no_shadow":
        background.add_task(dispatch)
    initial_jobs = len(background.tasks)

    def operation():
        batch = steps.current.get()
        batch.transition = batch.pause_winner = True
        batch.revision = 8
        steps.note("RULE", "RECORDED", winner=True, action="PAUSE")
        return SimpleNamespace(version=9)

    def identifier():
        events.append("uuid")
        if outcome == "id_error":
            raise OSError("uuid unavailable")
        return "unique"

    class Db:
        def begin(self):
            from contextlib import nullcontext

            return nullcontext(None)

    def insert(c, rid, version, rev, bid, rows):
        batches.append((rid, version, rev, bid, rows))

    monkeypatch.setattr(steps, "uuid4", identifier)
    monkeypatch.setattr(steps, "execute", lambda *_: None)
    monkeypatch.setattr(steps, "insert", insert)

    async def send(message):
        if message["type"] == "http.response.body" and not message.get("more_body"):
            assert len(background.tasks) == initial_jobs
            if outcome == "cancel":
                raise ConnectionError("disconnected")
            events.append("sent")

    async def app(scope, receive, wrapped):
        response = steps.observe(Db(), background, "r", operation)
        assert response.version == 9 and steps.current.get() is None
        assert events == [] and len(background.tasks) == initial_jobs
        if outcome == "no_shadow":
            return await Response(b"ok", background=background)(scope, receive, wrapped)
        await wrapped(
            {"type": "http.response.start", "status": 503 if outcome == "failed" else 200}
        )
        await wrapped({"type": "http.response.body", "more_body": True, "body": b"a"})
        await wrapped({"type": "http.response.body", "body": b"b"})
        if outcome != "failed":
            await background()
        else:
            assert len(background.tasks) == initial_jobs

    scope = {"type": "http", "state": {"vee_start_ns": perf_counter_ns()}}
    request = steps.PauseTiming(app)(scope, None, send)
    if outcome == "cancel":
        with pytest.raises(ConnectionError):
            asyncio.run(request)
        assert not events
    else:
        asyncio.run(request)
        expected = {"failed": ["sent"], "no_shadow": ["sent", "uuid"]}
        assert events == expected.get(outcome, ["sent", "shadow", "uuid"])
    if outcome in {"ok", "no_shadow"}:
        [(rid, version, rev, bid, rows)] = batches
        assert (rid, version, rev, bid) == ("r", 9, 8, "unique")
        expected_kinds = ["RULE", "SESSION"] + (["SHADOW"] if outcome == "ok" else [])
        assert [r["kind"] for r in rows] == expected_kinds
        assert rows[1]["reason"] == "PAUSE_SENT" and rows[1]["duration_ms"] >= 0
    else:
        assert not batches
    assert steps._response.get() is None
