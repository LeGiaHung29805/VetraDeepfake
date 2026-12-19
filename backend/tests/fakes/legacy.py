"""Build a real m06 case without calling application writers that require m11."""

from uuid import uuid4

from backend.app.storage.db import execute
from backend.app.storage.transactions import mac
from backend.app.verification.store import start


def opened_m06(env):
    request_id = uuid4()
    with env.app.begin() as c:
        execute(
            c,
            """INSERT INTO analysis_requests(request_id,org_id,owner_id,idempotency_key,digest,
            source_sha256,deadline,expires_at,synthetic,retention_policy_id)
            VALUES(:r,:o,:u,:h,:h,:source,now()+interval '10 minutes',now()+interval '7 days',true,'fixture-v1')""",
            r=request_id,
            o=env.a.org,
            u=env.a.id,
            h=mac(request_id, True),
            source=bytes(32),
        )
        execute(
            c,
            """INSERT INTO ku_pins VALUES(:r,:bundle,'policy-4.4',NULL,'default-v1',NULL,'vi','fixture','fallback-1')""",
            r=request_id,
            bundle=env.bundle,
        )
        execute(c, "INSERT INTO job_leases(request_id) VALUES(:r)", r=request_id)
    with env.worker.begin() as c:
        execute(c, "UPDATE analysis_requests SET state='RUNNING' WHERE request_id=:r", r=request_id)
        execute(
            c,
            """INSERT INTO p1_assessments(request_id,mode,status,strategy,score,target,calibration_version)
            VALUES(:r,'B3','OK','M3',0.79,'OR','c1')""",
            r=request_id,
        )
        execute(
            c, "UPDATE analysis_requests SET state='COMPLETED' WHERE request_id=:r", r=request_id
        )
    with env.app.begin() as c:
        start(c, env.a, request_id)
    return request_id
