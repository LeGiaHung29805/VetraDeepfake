from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest

from backend.app.access import consent
from backend.app.access.review_sources import SOURCES
from backend.app.feedback_review import cases
from backend.app.storage.db import execute, one
from backend.app.storage.purge import remove, sweep
from backend.app.storage.transactions import Problem

from .conftest import person
from .test_context_store import opened, turn
from .test_retention import asset


def ready(env, open_case=opened):
    r = open_case(env)
    proposal = turn(env, r, 0, "propose", answers={"PRESS": "YES"})
    turn(env, r, 1, "confirm", proposal=proposal["id"])
    turn(env, r, 2, "finalize")
    with env.app.begin() as c:
        consent.put(c, env.a, r, "chat", True, 0, consent.NOTICE, "chat")
    return r


def review(env, r):
    with env.app.begin() as c:
        return cases.create(c, env.a, r, 2, 3, uuid4().hex)["review_id"]


def parallel(*tasks):
    barrier = Barrier(len(tasks))

    def run(task):
        barrier.wait(timeout=5)
        try:
            return (200, task())
        except Problem as e:
            return (e.status, e.code)

    with ThreadPoolExecutor(len(tasks)) as pool:
        return list(pool.map(run, tasks))


def test_rv01_two_creates_and_two_claims(env):
    r = ready(env)
    created = parallel(lambda: review(env, r), lambda: review(env, r))
    assert sorted(x[0] for x in created) == [200, 409]
    rid = next(x[1] for x in created if x[0] == 200)
    with env.migrate.begin() as c:
        second = person(c, "case_reviewer")

    def claim(actor):
        with env.app.begin() as c:
            cases.transition(c, actor, rid, 0, "claim")
        return actor

    claimed = parallel(lambda: claim(env.reviewer), lambda: claim(second))
    assert sorted(x[0] for x in claimed) == [200, 404]
    winner = next(x[1] for x in claimed if x[0] == 200)
    loser = second if winner == env.reviewer else env.reviewer
    with pytest.raises(Problem, match="NOT_FOUND"), env.app.begin() as c:
        cases.transition(c, loser, rid, 1, "bad", outcome="AGREE", reason="VERIFY_SOURCE")

    def resolve():
        with env.app.begin() as c:
            return cases.transition(
                c, winner, rid, 1, "resolve", outcome="AGREE", reason="VERIFY_SOURCE"
            )

    results = parallel(resolve, resolve)
    assert [x[0] for x in results] == [200, 200]
    assert results[0][1] == results[1][1]
    with env.app.begin() as c:
        assert one(c, "SELECT count(*) n FROM review_outcomes").n == 1
        assert one(c, "SELECT count(*) n FROM outbox_events WHERE type='REVIEW_CLOSED'").n == 1
        assert one(c, "SELECT score FROM p1_assessments WHERE request_id=:r", r=r).score == 0.79


@pytest.mark.parametrize("operation", ["reopen", "delete"])
def test_rv04_resolve_races_invalidation(env, operation):
    r = ready(env)
    rid = review(env, r)
    with env.app.begin() as c:
        cases.transition(c, env.reviewer, rid, 0, "claim")

    def resolve():
        with env.app.begin() as c:
            return cases.transition(
                c, env.reviewer, rid, 1, "resolve", outcome="INSUFFICIENT", reason="MISSING_SIGNAL"
            )

    def invalidate():
        if operation == "reopen":
            return turn(env, r, 3, "reopen", revision=2)
        with env.app.begin() as c:
            return remove(c, env.a, r, "delete")

    resolved, invalidated = parallel(resolve, invalidate)
    assert invalidated[0] == 200
    assert resolved[0] in (200, 404, 409)
    with env.app.begin() as c:
        row = one(c, "SELECT state,revision FROM case_reviews WHERE review_id=:id", id=rid)
        assert row.revision == 2
        assert row.state == ("CLOSED" if resolved[0] == 200 else "CANCELLED")
        assert one(c, "SELECT count(*) n FROM review_outcomes").n == int(resolved[0] == 200)
        assert one(c, "SELECT count(*) n FROM outbox_events WHERE type='REVIEW_CLOSED'").n == int(
            resolved[0] == 200
        )
    with pytest.raises(Problem), env.app.begin() as c:
        cases.conversation(c, env.reviewer, rid)


def test_rv05_db07_separate_sources_and_training(env, clock, monkeypatch):
    # A synthetic source adapter models 005 readiness, never opens remote bytes.
    monkeypatch.setattr(
        SOURCES,
        "media_available",
        lambda c, r: bool(
            one(
                c,
                """SELECT 1 FROM media_assets WHERE request_id=:r AND object_ref IS NOT NULL
        AND expires_at>clock_timestamp() AND purge_state='LIVE' LIMIT 1""",
                r=r,
            )
        ),
    )
    r = ready(env)
    asset(env, r, clock)
    with env.app.begin() as c:
        consent.put(c, env.a, r, "media", True, 1, consent.NOTICE, "media")
        consent.put(c, env.a, r, "training", True, 2, consent.NOTICE, "training")
    rid = review(env, r)
    with env.app.begin() as c:
        cases.transition(c, env.reviewer, rid, 0, "claim")
        consent.put(c, env.a, r, "chat", False, 3, consent.NOTICE, "no-chat")
        assert cases.view(c, rid)["state"] == "ASSIGNED"
    with pytest.raises(Problem), env.app.begin() as c:
        cases.conversation(c, env.reviewer, rid)
    with env.app.begin() as c:
        consent.put(c, env.a, r, "media", False, 4, consent.NOTICE, "no-media")
        assert cases.view(c, rid)["state"] == "CANCELLED"
        assert consent.read(c, env.a, r)["scopes"]["training"]
    with pytest.raises(Problem, match="NO_VIEWABLE_SOURCE"), env.app.begin() as c:
        cases.create(c, env.a, r, 2, 3, "again")


def test_expiry_and_revoked_assignment_swept_without_owner_read(env):
    r = ready(env)
    rid = review(env, r)
    with env.app.begin() as c:
        cases.transition(c, env.reviewer, rid, 0, "claim")
    with env.migrate.begin() as c:
        execute(
            c, "UPDATE role_grants SET revoked_at=now() WHERE principal_id=:id", id=env.reviewer.id
        )
    sweep(env, lambda _: None)
    with env.app.begin() as c:
        assert cases.view(c, rid)["cancel_reason"] == "REVIEWER_REVOKED"
    new = review(env, r)
    with env.migrate.begin() as c:
        execute(
            c,
            "UPDATE verification_sessions SET expires_at=now()-interval '1 second' WHERE request_id=:r",
            r=r,
        )
    sweep(env, lambda _: None)
    with env.app.begin() as c:
        assert cases.view(c, new)["state"] == "CANCELLED"


def test_m07_upgrades_existing_review_without_rewriting_history(db):
    from backend.app.analysis.service import seed

    db.upgrade("m06")
    with db.migrate.begin() as c:
        db.a = person(c)
        db.reviewer = person(c, "case_reviewer")
        db.bundle = seed(c)
    from .fakes.legacy import opened_m06

    r = ready(db, open_case=opened_m06)
    rid = review(db, r)
    with db.app.begin() as c:
        before = cases.owner_history(c, db.a, r)
    db.upgrade()
    db.upgrade()
    with db.app.begin() as c:
        assert cases.owner_history(c, db.a, r) == before
        assert cases.transition(c, db.reviewer, rid, 0, "claim")["state"] == "ASSIGNED"
        indexes = (
            execute(c, "SELECT indexname FROM pg_indexes WHERE schemaname=current_schema()")
            .scalars()
            .all()
        )
        assert {"pending_reviews", "owner_review_history", "one_review"} <= set(indexes)
