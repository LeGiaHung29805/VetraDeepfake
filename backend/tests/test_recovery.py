from datetime import timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.app.main import create_app
from backend.app.storage import recovery, retention
from backend.app.storage.db import execute
from backend.app.storage.objects import PrivateObjects
from backend.app.storage.transactions import Problem, now


def test_db12_resumable_backfill_preserves_existing_data(db):
    db.upgrade("m10")
    from backend.app.analysis.service import seed

    from .conftest import person

    # Construct real m10 rows before adding the new columns.
    with db.migrate.begin() as c:
        actor = person(c)
        seed(c)
        for _ in range(5):
            execute(
                c,
                """INSERT INTO analysis_requests(org_id,owner_id,idempotency_key,digest,source_sha256,
                deadline,expires_at,synthetic,retention_policy_id) VALUES(:o,:a,:k,:k,:k,now()+interval '10 minutes',
                now()+interval '7 days',true,'fixture-v1')""",
                o=actor.org,
                a=actor.id,
                k=uuid4().bytes * 2,
            )
    db.upgrade()
    assert retention.backfill(db.migrate, batch_size=2, stop_after=1) == 2
    with db.app.begin() as c:
        assert (
            execute(
                c, "SELECT count(*) FROM analysis_requests WHERE retention_snapshot IS NULL"
            ).scalar_one()
            == 3
        )
    db.upgrade()
    assert retention.backfill(db.migrate, batch_size=2) == 3
    assert retention.backfill(db.migrate, batch_size=2) == 0
    with db.app.begin() as c:
        assert (
            execute(c, "SELECT count(DISTINCT owner_id) FROM analysis_requests").scalar_one() == 1
        )


def test_recovery_requires_independent_current_ledger_and_blocks_api(env, tmp_path):
    store = PrivateObjects(tmp_path / "objects")
    backup_at = now()
    ledger = recovery.export_ledger(env)
    for document in (None, {**ledger, "signature": "invalid"}):
        with pytest.raises(Problem, match="LEDGER"):
            recovery.reconcile(env, document, backup_at=backup_at, objects=store)
        assert (
            TestClient(create_app(env.app, test=True), base_url="https://testserver")
            .get("/api/v1/deepfake/assessments")
            .status_code
            == 503
        )
    with pytest.raises(Problem, match="LEDGER_STALE"):
        recovery.reconcile(env, ledger, backup_at=now() + timedelta(seconds=1), objects=store)
    recovery.reconcile(env, recovery.export_ledger(env), backup_at=backup_at, objects=store)
    with env.app.begin() as c:
        assert execute(c, "SELECT state FROM recovery_state").scalar_one() == "READY"


def test_objects_reject_late_writes_and_path_escape(tmp_path):
    store = PrivateObjects(tmp_path / "objects")
    a, b, ref = uuid4(), uuid4(), uuid4()
    store.put(a, ref, b"private-a")
    store.put(b, ref, b"private-b")
    store.purge_request(a)
    assert store.remaining(a) == 0 and store.remaining(b) == 1
    with pytest.raises(OSError, match="REQUEST_DELETED"):
        store.put(a, uuid4(), b"late")
    with pytest.raises(ValueError):
        store.case_path("../../outside")


def test_db08_db09_full_backup_reapplies_deletion_and_revocations(env, tmp_path):
    import json
    from types import SimpleNamespace

    from backend.app.access import consent
    from backend.app.history.queries import history
    from backend.app.history.replay import context
    from backend.app.storage.purge import purge, receipt, remove

    from .fakes.backup import dump, restored
    from .test_context_store import opened
    from .test_retention import asset

    a = opened(env)
    other = SimpleNamespace(**(vars(env) | {"a": env.b}))
    b = opened(other)
    clock = SimpleNamespace(time=now())
    ref_a, ref_b = asset(env, a, clock), asset(env, b, clock)
    live = PrivateObjects(tmp_path / "live-objects")
    live.put(a, ref_a, b"PRIVATE_A")
    live.put(b, ref_b, b"PRIVATE_B")
    with env.app.begin() as c:
        consent.put(c, env.b, b, "media", True, 0, consent.NOTICE, "grant")
        execute(
            c,
            """INSERT INTO auth_sessions(principal_id,realm,token_digest,csrf_digest,expires_at)
            VALUES(:id,'USER',:token,:token,now()+interval '1 hour')""",
            id=env.b.id,
            token=bytes(32),
        )
        before = execute(
            c, "SELECT score FROM p1_assessments WHERE request_id=:r", r=b
        ).scalar_one()
    backup_at, backup = dump(env, tmp_path)
    with env.app.begin() as c:
        event = remove(c, env.a, a, "delete-after-backup")
        consent.put(c, env.b, b, "media", False, 1, consent.NOTICE, "withdraw-after-backup")
    assert purge(env.purge, a, live)
    with env.migrate.begin() as c:
        execute(
            c,
            "UPDATE principals SET password_hash='rotated-after-backup' WHERE principal_id=:id",
            id=env.a.id,
        )
        execute(c, "UPDATE principals SET last_totp=42 WHERE principal_id=:id", id=env.reviewer.id)
        execute(
            c,
            "UPDATE role_grants SET revoked_at=clock_timestamp() WHERE principal_id=:id",
            id=env.reviewer.id,
        )
        execute(
            c,
            """INSERT INTO ku_revocations(target_kind,target_id,reason,effective_at,actor_id)
            VALUES('CARD','fixture-revoked','WITHDRAWN',clock_timestamp(),:a)""",
            a=env.reviewer.id,
        )
    ledger = recovery.export_ledger(env)
    assert "PRIVATE_A" not in json.dumps(ledger)
    ledger_folder = tmp_path / "independent-ledger"
    ledger_folder.mkdir(mode=0o700)
    ledger_file = ledger_folder / "suppression.json"
    ledger_file.write_text(json.dumps(ledger), encoding="utf8")
    del ledger
    objects = PrivateObjects(tmp_path / "restore-objects")
    # Simulate misplaced copies plus a late worker temporary, never backup media normally.
    objects.put(a, ref_a, b"PRIVATE_A")
    objects.put(a, uuid4(), b"LATE_WORKER_TEMP")
    objects.put(b, ref_b, b"PRIVATE_B")

    class Offline(PrivateObjects):
        def delete_for_request(self, *args):
            raise OSError("private-storage-path")

        def purge_request(self, *args):
            raise OSError("private-storage-path")

    with restored(env, backup) as copy:
        ledger = json.loads(ledger_file.read_text(encoding="utf8"))
        with pytest.raises(Problem, match="PURGE_PENDING"):
            recovery.reconcile(copy, ledger, backup_at=backup_at, objects=Offline(objects.root))
        web = TestClient(create_app(copy.app, test=True), base_url="https://testserver")
        assert web.get("/api/v1/deepfake/assessments").status_code == 503
        recovery.reconcile(copy, ledger, backup_at=backup_at, objects=objects)
        recovery.reconcile(copy, ledger, backup_at=backup_at, objects=objects)
        with copy.app.begin() as c:
            assert not history(c, env.a)["items"]
            assert history(c, env.b)["items"][0]["request_id"] == b
            assert context(c, env.b, b)["state"] == "ACTIVE"
            assert (
                execute(c, "SELECT score FROM p1_assessments WHERE request_id=:r", r=b).scalar_one()
                == before
            )
            assert not consent.read(c, env.b, b)["scopes"]["media"]
            assert (
                execute(
                    c,
                    "SELECT count(*) FROM role_grants WHERE principal_id=:id AND revoked_at IS NULL",
                    id=env.reviewer.id,
                ).scalar_one()
                == 0
            )
            assert (
                execute(
                    c, "SELECT count(*) FROM ku_revocations WHERE target_id='fixture-revoked'"
                ).scalar_one()
                == 1
            )
            assert receipt(c, env.a, event)["status"] == "VERIFIED"
            assert (
                execute(
                    c, "SELECT count(*) FROM auth_sessions WHERE revoked_at IS NULL"
                ).scalar_one()
                == 0
            )
            assert (
                execute(
                    c, "SELECT status FROM principals WHERE principal_id=:id", id=env.a.id
                ).scalar_one()
                == "DISABLED"
            )
            assert (
                execute(
                    c, "SELECT last_totp FROM principals WHERE principal_id=:id", id=env.reviewer.id
                ).scalar_one()
                == 42
            )
            assert execute(c, "SELECT count(*) FROM deletion_inventory").scalar_one() == 0
        assert objects.remaining(a) == 0 and objects.remaining(b) == 1
        with pytest.raises(OSError, match="REQUEST_DELETED"):
            objects.put(a, uuid4(), b"late-again")


def test_db12_missing_legacy_owner_cannot_be_backfilled(db):
    db.upgrade("m10")
    with db.migrate.begin() as c:
        # Older imports can be malformed; reproduce that state only in this schema.
        execute(c, "ALTER TABLE analysis_requests ALTER COLUMN owner_id DROP NOT NULL")
        execute(
            c,
            """INSERT INTO analysis_requests(org_id,owner_id,idempotency_key,digest,source_sha256,
            deadline,expires_at,synthetic,retention_policy_id) SELECT org_id,NULL,:h,:h,:h,now()+interval '1 minute',
            now()+interval '7 days',true,'fixture-v1' FROM organizations LIMIT 1""",
            h=bytes(32),
        )
    db.upgrade()
    with pytest.raises(Problem, match="OWNER_BACKFILL_REQUIRED"):
        retention.backfill(db.migrate, batch_size=1)
