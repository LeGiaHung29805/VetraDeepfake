import pytest

from backend.app.access import consent
from backend.app.access.scope import operator_summary, review_access
from backend.app.storage.db import execute
from backend.app.storage.transactions import Problem

from .conftest import person
from .test_context_store import opened, turn
from .test_retention import asset


def test_db07_revocation(env, clock):
    r = opened(env)
    obj = asset(env, r, clock)
    proposal = turn(env, r, 0, "propose", answers={"PRESS": "YES"})
    turn(env, r, 1, "confirm", proposal=proposal["id"])
    turn(env, r, 2, "finalize")
    with env.migrate.begin() as c:
        operator = person(c, "operator")
        other = person(c, "case_reviewer")
        rid = execute(
            c,
            """INSERT INTO case_reviews(request_id,revision,state,reviewer_id)
          VALUES(:r,2,'ASSIGNED',:u) returning review_id""",
            r=r,
            u=env.reviewer.id,
        ).scalar_one()
        aid = execute(c, "select asset_id from media_assets").scalar_one()
    with env.app.begin() as c:
        consent.put(c, env.a, r, "media", True, 0, consent.NOTICE, "m")
        assert review_access(c, env.reviewer, rid, "media", aid) == obj
        assert set(operator_summary(c, operator, r)) == {
            "case_ref",
            "synthetic",
            "state",
            "bundle_id",
            "release_id",
            "score",
            "revision",
            "action",
        }
    for a, scope in [(operator, "media"), (other, "media"), (env.reviewer, "chat")]:
        with pytest.raises(Problem), env.app.begin() as c:
            review_access(c, a, rid, scope, aid)
    with env.app.begin() as c:
        consent.put(c, env.a, r, "chat", True, 1, consent.NOTICE, "c")
        consent.put(c, env.a, r, "media", False, 2, consent.NOTICE, "m2")
    with pytest.raises(Problem), env.app.begin() as c:
        review_access(c, env.reviewer, rid, "media", aid)
    with env.app.begin() as c:
        assert review_access(c, env.reviewer, rid, "chat")[0]["fact_code"] == "PRESS"
        consent.put(c, env.a, r, "chat", False, 3, consent.NOTICE, "c2")
        assert execute(c, "SELECT state FROM case_reviews").scalar_one() == "CANCELLED"


def test_public_topics(env):
    r = opened(env)
    turn(
        env,
        r,
        0,
        "finalize",
        share_codes=True,
        topic="PAY",
        notice=consent.NOTICE,
        consent_version=0,
    )
    with env.migrate.begin() as c:
        editor = person(c, "editor")
    with env.app.begin() as c:
        assert dict(consent.topics(c, editor)[0]) == {
            "topic_code": "PAY",
            "evidence_group": "SELF_REPORT",
            "dictionary_version": "v1",
            "count": 1,
        }
    turn(env, r, 1, "reopen", revision=1)
    with env.app.begin() as c:
        assert not consent.topics(c, editor)


def test_db06_separate_pins_and_revocations(env):
    from backend.app.analysis.service import assessment
    from backend.app.storage.projections import cards

    def release(c, idx):
        release_id = execute(
            c,
            """INSERT INTO ku_releases(manifest_hash,kb_hash,questions_hash,index_hash,question_bank_version,index_version)
            VALUES(:h,:h,:h,:h,:v,:v) RETURNING release_id""",
            h=bytes([idx]) * 32,
            v=str(idx),
        ).scalar_one()
        execute(
            c,
            """INSERT INTO ku_current_release VALUES ('fixture','vi',:id,0)
         ON CONFLICT(environment,locale) DO UPDATE SET release_id=excluded.release_id,version=ku_current_release.version+1""",
            id=release_id,
        )
        return release_id

    with env.migrate.begin() as c:
        old = release(c, 1)
    before = opened(env)
    with env.migrate.begin() as c:
        new = release(c, 2)
        bundle = execute(
            c,
            """INSERT INTO model_bundles(manifest_hash,pipeline_id,model_version,transform_version,
        calibration_version,components,approval_ref,synthetic) VALUES(:h,'fixture','m2','t1','c1','{}','test',true)
        RETURNING bundle_id""",
            h=b"2" * 32,
        ).scalar_one()
        execute(c, "UPDATE model_pointers SET bundle_id=:b,version=version+1", b=bundle)
        execute(
            c,
            """INSERT INTO ku_sources(source_id,host,owner,rights_ref,rights_scope,expires_at,status)
           VALUES('s','local',:id,'test','INTERNAL',now()+interval '1 day','APPROVED')""",
            id=env.a.id,
        )
        doc = execute(
            c,
            """INSERT INTO ku_documents(source_id,external_id,revision_hash,fingerprint,privacy_state)
           VALUES('s','fixture',:h,:h,'APPROVED') RETURNING document_id""",
            h=bytes(32),
        ).scalar_one()
        execute(
            c,
            """INSERT INTO knowledge_base VALUES('K05',1,'FIRST','vi','fixture',:doc,
            now()+interval '1 day','{}','{}','{}')""",
            doc=doc,
        )
        execute(c, "INSERT INTO release_items VALUES(:id,'K05',1)", id=new)
    after = opened(env)
    with env.app.begin() as c:
        assert not cards(c, env.a, before)
        assert cards(c, env.a, after)[0].card_id == "K05"
        assert assessment(c, env.a, before)["knowledge_update_available"]
        assert "knowledge_update_available" not in assessment(c, env.a, after)
    with env.migrate.begin() as c:
        execute(
            c,
            """INSERT INTO ku_revocations(target_kind,target_id,reason,effective_at,actor_id)
            VALUES('CARD','K05','test',now(),:actor)""",
            actor=env.a.id,
        )
        execute(c, "UPDATE ku_current_release SET release_id=:old,version=version+1", old=old)
    with env.app.begin() as c:
        assert not cards(c, env.a, after)
        assert execute(
            c, "SELECT bundle_id,release_id FROM ku_pins WHERE request_id=:r", r=after
        ).one() == (bundle, new)
        assert execute(
            c, "SELECT bundle_id,release_id FROM ku_pins WHERE request_id=:r", r=before
        ).one() == (env.bundle, old)


def test_db10_counts(env):
    from backend.app.storage.projections import counters

    for _ in range(3):
        r = opened(env)
        turn(env, r, 0, "finalize")
    turn(env, r, 1, "reopen", revision=1)
    turn(env, r, 2, "finalize")
    with env.migrate.begin() as c:
        operator = person(c, "operator")
        for e in [1, 1, 2]:
            execute(
                c,
                """INSERT INTO audit_and_orchestration_logs(event_id,trace_id,request_ref,stage,event_type,result,synthetic,expires_at)
            VALUES(:eid,gen_random_uuid(),:r,'WORKER','TIMEOUT','ERR',true,now()+interval '1 day')
            ON CONFLICT DO NOTHING""",
                eid=f"00000000-0000-0000-0000-00000000000{e}",
                r=r,
            )
    with env.app.begin() as c:
        assert list(counters(c, operator, synthetic=True).values()) == [3, 4, 2, 1]
        assert list(counters(c, operator, synthetic=False).values()) == [0, 0, 0, 0]


@pytest.mark.parametrize("reopen", [False, True])
def test_claim_close_and_late_review(env, reopen):
    from concurrent.futures import ThreadPoolExecutor

    from sqlalchemy.exc import IntegrityError

    from backend.app.access.reviews import transition

    r = opened(env)
    proposal = turn(env, r, 0, "propose", answers={"PRESS": "YES"})
    turn(env, r, 1, "confirm", proposal=proposal["id"])
    turn(env, r, 2, "finalize")
    with env.app.begin() as c:
        consent.put(c, env.a, r, "chat", True, 0, consent.NOTICE, "chat")
        rid = execute(
            c,
            "INSERT INTO case_reviews(request_id,revision,state) VALUES(:r,2,'PENDING') RETURNING review_id",
            r=r,
        ).scalar_one()
    with pytest.raises(IntegrityError), env.app.begin() as c:
        execute(
            c, "INSERT INTO case_reviews(request_id,revision,state) VALUES(:r,2,'PENDING')", r=r
        )
    with env.migrate.begin() as c:
        second = person(c, "case_reviewer")

    def claim(actor):
        try:
            with env.app.begin() as c:
                transition(c, actor, rid, 0, "claim")
                return actor
        except Problem:
            return None

    with ThreadPoolExecutor(2) as pool:
        (winner,) = [a for a in pool.map(claim, [env.reviewer, second]) if a]

    def resolve(actor):
        with env.app.begin() as c:
            return transition(c, actor, rid, 1, "close", outcome="AGREE", reason="VERIFY_SOURCE")

    with pytest.raises(Problem):
        resolve(second if winner == env.reviewer else env.reviewer)
    if reopen:
        turn(env, r, 3, "reopen", revision=2)
        with pytest.raises(Problem):
            resolve(winner)
    else:
        assert resolve(winner) == resolve(winner) == 2
    with env.app.begin() as c:
        assert execute(c, "SELECT count(*) FROM review_outcomes").scalar() == int(not reopen)
        assert execute(
            c, "SELECT count(*) FROM outbox_events WHERE type='REVIEW_CLOSED'"
        ).scalar() == int(not reopen)


def test_private_marker_not_in_export_or_foreign_org(env):
    from backend.app.analysis.store import accept
    from backend.app.storage.transactions import Problem

    marker = "private-canary-DO-NOT-LOG"
    with env.migrate.begin() as c:
        operator = person(c, "operator")
        outside = person(
            c,
            "operator",
            execute(
                c, "INSERT INTO organizations(code) VALUES ('outside') RETURNING org_id"
            ).scalar_one(),
        )
    with env.app.begin() as c:
        r = accept(c, env.a, "new", bytes(32), client_ref=marker)
        consent.put(c, env.a, r, "chat", True, 0, consent.NOTICE, marker)
        assert marker not in str(operator_summary(c, operator, r))
        for table in [
            "outbox_events",
            "audit_and_orchestration_logs",
            "consent_receipts",
            "idempotency_records",
        ]:
            assert marker not in str(execute(c, f"SELECT * FROM {table}").all())
    with pytest.raises(Problem), env.app.begin() as c:
        operator_summary(c, outside, r)
