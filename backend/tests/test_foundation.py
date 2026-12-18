from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy.exc import DBAPIError

from backend.app.analysis.store import accept
from backend.app.history.queries import history
from backend.app.jobs.leases import claim, complete, heartbeat
from backend.app.storage.db import execute
from backend.app.storage.transactions import Problem, consume
from backend.tests.fakes.inference import result


def test_db01(env):
    def submit(a=env.a, key="key", digest=bytes(32)):
        with env.app.begin() as c:
            return accept(c, a, key, digest)

    with ThreadPoolExecutor(2) as pool:
        x, y = pool.map(lambda _: submit(), range(2))
    assert x == y
    assert len({x, submit(key="new"), submit(env.b)}) == 3
    with pytest.raises(Problem, match="KEY_CONFLICT"):
        submit(digest=b"a" * 32)
    with env.app.begin() as c:
        assert len(history(c, env.a)["items"]) == 2
        assert len(history(c, env.b)["items"]) == 1
        assert execute(c, "select count(*) from ku_pins").scalar() == 3


def test_db02(env, clock):
    with env.app.begin() as c:
        r = accept(c, env.a, "k", bytes(32), at=clock.time)
    with env.worker.begin() as c:
        old = claim(c, "w1", at=clock.time)
    with env.worker.begin() as c:
        new = claim(c, "w2", at=clock.tick(35))
        heartbeat(c, new, at=clock.time)
        complete(c, new, result(), at=clock.time)
    with pytest.raises(Problem), env.worker.begin() as c:
        complete(c, old, result(), at=clock.time)
    for e in (env.app, env.worker):
        with pytest.raises(DBAPIError), e.begin() as c:
            execute(c, "UPDATE p1_assessments SET score=0 where request_id=:r", r=r)


def test_db11(env):
    with pytest.raises(RuntimeError), env.app.begin() as c:
        accept(c, env.a, "k", bytes(32))
        raise RuntimeError
    with env.app.begin() as c:
        assert not execute(c, "SELECT count(*) FROM analysis_requests").scalar()
        accept(c, env.a, "k", bytes(32))
        eid = execute(c, "select event_id from outbox_events").scalar_one()
    for expected in [True, False]:
        with env.worker.begin() as c:
            assert consume(c, "test", eid, lambda *_: None) == expected


def test_cursor_key_and_queue(env):
    with env.app.begin() as c:
        first = accept(c, env.a, "first", bytes(32), client_ref="not-public", capacity=1)
        assert accept(c, env.a, "first", bytes(32), client_ref="not-public", capacity=1) == first
    with pytest.raises(Problem, match="QUEUE_FULL"), env.app.begin() as c:
        accept(c, env.a, "second", bytes(32), capacity=1)
    with env.app.begin() as c:
        second = accept(c, env.a, "second", bytes(32))
        page = history(c, env.a, 1)
        assert "not-public" not in str(page)
    with env.app.begin() as c:
        accept(c, env.a, "later", bytes(32))
        rest = history(c, env.a, 1, page["next_cursor"])
        assert {i["request_id"] for i in page["items"] + rest["items"]} == {first, second}
    with pytest.raises(Problem), env.app.begin() as c:
        history(c, env.b, 1, page["next_cursor"])


def test_cross_case_asset_fk(env):
    with env.app.begin() as c:
        r = accept(c, env.a, "first", bytes(32))
        other = accept(c, env.b, "other", bytes(32))
        asset = execute(
            c,
            """INSERT INTO media_assets(request_id,kind,object_ref,source_sha256,sha256,content_type,byte_length,expires_at)
            VALUES(:r,'original',gen_random_uuid(),:h,:h,'video/mp4',42,now()+interval '5 minutes') RETURNING asset_id""",
            r=r,
            h=bytes(32),
        ).scalar_one()
    with pytest.raises(DBAPIError, match="foreign key"), env.worker.begin() as c:
        execute(
            c,
            """INSERT INTO evidence_items(request_id,source,start_ms,end_ms,duration_ms,label,asset_id,extractor_version,illustrative)
        VALUES(:r,'AUDIO',0,500,500,'clip',:asset,'t1',true)""",
            r=other,
            asset=asset,
        )
