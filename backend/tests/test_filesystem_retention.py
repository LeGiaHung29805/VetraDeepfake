from datetime import timedelta
from types import SimpleNamespace
from uuid import uuid4

import pytest

from backend.app.analysis.store import accept
from backend.app.history.replay import context
from backend.app.storage.db import execute
from backend.app.storage.objects import PrivateObjects
from backend.app.storage.purge import purge, receipt, remove, sweep
from backend.app.storage.transactions import Problem, now

from .test_context_store import opened
from .test_retention import asset


def test_db09_real_files_expire_before_session_and_case(env, tmp_path):
    r = opened(env)
    current = now()
    ref = asset(env, r, SimpleNamespace(time=current))
    objects = PrivateObjects(tmp_path / "objects")
    objects.put(r, ref, b"PRIVATE_TEMP")
    sweep(env, objects, at=current + timedelta(hours=1, seconds=1))
    assert objects.remaining(r) == 0
    with env.app.begin() as c:
        assert context(c, env.a, r)["state"] == "ACTIVE"
        assert (
            execute(c, "SELECT score FROM p1_assessments WHERE request_id=:r", r=r).scalar_one()
            == 0.79
        )
    sweep(env, objects, at=current + timedelta(days=1, seconds=1))
    with pytest.raises(Problem, match="SESSION_EXPIRED"), env.app.begin() as c:
        context(c, env.a, r)
    sweep(env, objects, at=current + timedelta(days=7, seconds=1))
    with env.app.begin() as c:
        assert execute(c, "SELECT count(*) FROM analysis_requests").scalar_one() == 0
    assert objects.remaining(r) == 0


def test_late_orphan_after_verification_is_rechecked_and_reported(env, tmp_path):
    current = now()
    with env.app.begin() as c:
        r = accept(c, env.a, "orphan", bytes(32))
    ref = asset(env, r, SimpleNamespace(time=current))
    objects = PrivateObjects(tmp_path / "objects")
    objects.put(r, ref, b"PRIVATE_TEMP")
    with env.app.begin() as c:
        event = remove(c, env.a, r, "delete")
    assert purge(env.purge, r, objects)
    # Reproduce an old worker bypassing the adapter; normal put is fenced.
    path = objects.case_path(r)
    path.mkdir()
    (path / str(uuid4())).write_bytes(b"LATE_TEMP")

    class Offline(PrivateObjects):
        def purge_request(self, *args):
            raise OSError("unavailable")

    sweep(env, Offline(objects.root))
    with env.app.begin() as c:
        state = receipt(c, env.a, event)
        assert state["status"] == "BLOCKED" and state["error_code"] == "OBJECTS_REMAIN"
    sweep(env, objects)
    assert objects.remaining(r) == 0
    with env.app.begin() as c:
        assert receipt(c, env.a, event)["status"] == "VERIFIED"
