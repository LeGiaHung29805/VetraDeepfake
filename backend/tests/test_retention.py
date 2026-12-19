from uuid import uuid4

import pytest

from backend.app.analysis.store import accept
from backend.app.history.queries import history
from backend.app.history.replay import context
from backend.app.jobs.leases import claim, complete
from backend.app.storage.db import execute
from backend.app.storage.purge import purge, remove, sweep
from backend.app.storage.transactions import Problem
from backend.tests.fakes.inference import result

from .test_context_store import opened, turn


def asset(env, r, clock):
    ref = uuid4()
    with env.app.begin() as c:
        digest = execute(
            c, "SELECT source_sha256 FROM analysis_requests WHERE request_id=:r", r=r
        ).scalar_one()
        execute(
            c,
            """INSERT INTO media_assets(request_id,kind,object_ref,source_sha256,sha256,content_type,byte_length,expires_at)
            VALUES(:r,'original',:ref,:h,:h,'video/mp4',1,least(:at,(SELECT created_at FROM analysis_requests WHERE request_id=:r))+interval '1 hour')""",
            r=r,
            ref=ref,
            h=digest,
            at=clock.time,
        )
    return ref


def test_db08(env, clock):
    with env.app.begin() as c:
        r = accept(c, env.a, "k", bytes(32))
        accept(c, env.b, "k", bytes(32))
    ref = asset(env, r, clock)
    with env.worker.begin() as c:
        job = claim(c, "old")
    with env.app.begin() as c:
        receipt = remove(c, env.a, r, "delete")
        assert not history(c, env.a)["items"]
        assert len(history(c, env.b)["items"]) == 1
    with pytest.raises(Problem), env.worker.begin() as c:
        complete(c, job, result())

    def offline(obj):
        raise OSError("offline")

    assert not purge(env.purge, r, offline)
    deleted = []
    assert purge(env.purge, r, deleted.append, at=clock.tick(600))
    assert deleted == [ref]
    with env.app.begin() as c:
        assert receipt == remove(c, env.a, r, "delete")
    with pytest.raises(Problem), env.app.begin() as c:
        accept(c, env.a, "k", bytes(32))


def test_db09(env, clock):
    r = opened(env)
    turn(env, r, 0, "propose", answers={"PAY": "YES"})
    turn(env, r, 1, "confirm", proposal=read_id(env))
    turn(env, r, 2, "finalize")
    obj = asset(env, r, clock)
    removed = []
    sweep(env, removed.append, clock.tick(3600))
    assert removed == [obj]
    with env.app.begin() as c:
        assert context(c, env.a, r)["finalized"]
    sweep(env, removed.append, clock.tick(86400))
    with pytest.raises(Problem, match="SESSION_EXPIRED"), env.app.begin() as c:
        context(c, env.a, r, clock.time)
    sweep(env, removed.append, clock.tick(7 * 86400))
    with env.app.begin() as c:
        assert not execute(c, "SELECT count(*) FROM analysis_requests").scalar()


def read_id(env):
    with env.app.begin() as c:
        return execute(c, "select proposal_id from fact_proposals").scalar_one()
