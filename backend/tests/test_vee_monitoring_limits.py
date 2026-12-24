"""M09. Exercise the real PostgreSQL limits in the disposable test schema."""

from backend.app.storage.db import execute, one

from .test_system_monitoring import staff
from .test_vee_monitoring import m01_case, ops  # noqa: F401


def test_m09_postgres_boundaries(env, sample):
    web, _ = staff(env)
    rid = sample[2]
    tid = ops(web)["case_traces"][0]["trace_id"]
    baseline = ops(web, tid)["vee"]

    def add_steps(target):
        with env.migrate.begin() as c:
            n = one(c, "SELECT count(*) n FROM vee_monitoring_steps").n
            execute(
                c,
                """
                INSERT INTO vee_monitoring_steps(request_id,version,revision,batch,ordinal,
                    observed_at,kind,status,reason,context)
                SELECT :r,0,0,gen_random_uuid(),0,now()-interval '1 hour',
                    'TECHNICAL','OK','PENDING','{"attachment":"PENDING"}'
                FROM generate_series(1,:size)
            """,
                r=rid,
                size=target - n,
            )

    def add_cases(size):
        with env.migrate.begin() as c:
            execute(
                c,
                """
                WITH added AS (
                  INSERT INTO analysis_requests(org_id,owner_id,idempotency_key,digest,
                    source_sha256,deadline,expires_at,synthetic,retention_policy_id)
                  SELECT org_id,owner_id,sha256(uuid_send(gen_random_uuid())),digest,
                    source_sha256,now()+interval '10 minutes',expires_at,true,retention_policy_id
                  FROM analysis_requests CROSS JOIN generate_series(1,:size) WHERE request_id=:r
                  RETURNING request_id
                )
                INSERT INTO ku_pins(request_id,bundle_id,policy_version,release_id,
                   question_bank_version,index_version,locale,environment,fallback_version)
                SELECT a.request_id,p.bundle_id,p.policy_version,p.release_id,
                    p.question_bank_version,p.index_version,p.locale,p.environment,p.fallback_version
                FROM added a CROSS JOIN ku_pins p WHERE p.request_id=:r
            """,
                r=rid,
                size=size,
            )

    add_steps(50000)
    assert ops(web)["vee"]["questions"]["answered"] == 1
    add_steps(50001)
    over = ops(web)
    assert over["truncated"] and over["vee"]["questions"] is None
    assert over["vee"]["missing_fields"]["questions"] == "SOURCE_LIMIT"
    assert over["vee"]["finalizations"] == 1
    with env.migrate.begin() as c:
        execute(c, "DELETE FROM vee_monitoring_steps WHERE observed_at<now()-interval '30 minutes'")
        execute(
            c,
            """
            INSERT INTO vee_monitoring_steps(request_id,version,revision,batch,ordinal,
              observed_at,kind,status,reason,context)
            SELECT :r,0,0,gen_random_uuid(),0,now()-interval '5 minutes',
              'SESSION','OK','RECORDED','{}' FROM generate_series(1,201)
        """,
            r=rid,
        )
    shortened = ops(web, tid)
    assert shortened["truncated"] and len(shortened["events"]) == 200
    assert all(e["reason"] == "RECORDED" for e in shortened["events"])
    assert shortened["vee"] == baseline
    add_cases(4999)
    full = ops(web)
    assert full["counts"]["cases"] == 5000 and full["vee"]["sessions"] == 1
    assert full["case_traces_truncated"] and len(full["case_traces"]) == 20
    add_cases(1)
    overflow = ops(web)
    assert overflow["vee"]["sessions"] is None and overflow["truncated"]
    assert overflow["vee"]["missing_fields"]["sessions"] == "SOURCE_LIMIT"
