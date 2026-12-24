from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError

from backend.app.monitoring import vee_steps
from backend.app.storage.db import execute, one

from .test_vee_monitoring import m01_case  # noqa: F401


def test_storage(env, sample):
    rid = sample[2]
    batch = uuid4()
    step = [{"kind": "SESSION", "status": "OK", "reason": "REOPENED", "context": {}}]
    with env.app.begin() as c:
        for _ in range(2):
            vee_steps.insert(c, rid, 2, 1, batch, step)
        assert one(c, "SELECT count(*) n FROM vee_monitoring_steps WHERE batch=:b", b=batch).n == 1
        assert not one(
            c, "SELECT has_table_privilege(current_user,'vee_monitoring_steps','UPDATE') ok"
        ).ok
        assert not one(
            c, "SELECT has_table_privilege(current_user,'vee_monitoring_steps','DELETE') ok"
        ).ok
        with pytest.raises(ValueError):
            vee_steps.insert(c, rid, 2, 1, uuid4(), [step[0] | {"context": {"prompt": "secret"}}])
        for bad in ({"reason": "NOT_A_CODE"}, {"context": {"cards": ["K06"]}}):
            with pytest.raises(ValueError):
                vee_steps.insert(c, rid, 2, 1, uuid4(), [step[0] | bad])
    with pytest.raises(IntegrityError, match="VEE_OBSERVATION_CONFLICT"), env.app.begin() as c:
        vee_steps.insert(c, rid, 2, 1, batch, [step[0] | {"reason": "FINALIZED"}])
    with env.purge.begin() as c:
        execute(
            c,
            "UPDATE analysis_requests SET deleted_at=clock_timestamp() WHERE request_id=:r",
            r=rid,
        )
    with pytest.raises(IntegrityError), env.app.begin() as c:
        vee_steps.insert(c, rid, 2, 1, uuid4(), step)
    with env.purge.begin() as c:
        execute(c, "DELETE FROM analysis_requests WHERE request_id=:r", r=rid)
    with env.app.begin() as c:
        assert not one(c, "SELECT 1 FROM vee_monitoring_steps WHERE request_id=:r", r=rid)
