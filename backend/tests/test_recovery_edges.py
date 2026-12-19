import pytest

from backend.app.analysis.store import accept
from backend.app.jobs.leases import claim, complete
from backend.app.storage import recovery
from backend.app.storage.db import execute
from backend.app.storage.objects import PrivateObjects
from backend.app.storage.transactions import Problem, now

from .fakes.inference import result


def test_recovery_gate_fences_inflight_and_new_worker_leases(env, tmp_path):
    with env.app.begin() as c:
        accept(c, env.a, "gate-worker", bytes(32))
    with env.worker.begin() as c:
        job = claim(c, "old")
    with pytest.raises(Problem, match="LEDGER"):
        recovery.reconcile(env, None, backup_at=now(), objects=PrivateObjects(tmp_path / "objects"))
    with env.worker.begin() as c:
        assert claim(c, "new") is None
    with pytest.raises(Problem, match="RECOVERY_PENDING"), env.worker.begin() as c:
        complete(c, job, result())


def test_m11_keeps_older_deletion_inserts_compatible(env):
    with env.app.begin() as c:
        execute(
            c,
            """INSERT INTO deletion_jobs(request_ref,actor_key_mac,delete_key_mac,requested_at,deadline,next_attempt_at)
            VALUES(:r,:a,:k,now(),now()+interval '1 hour',now())""",
            r=bytes(32),
            a=bytes(32),
            k=bytes(32),
        )
        row = (
            execute(c, "SELECT receipt_expires_at,backup_expires_at,updated_at FROM deletion_jobs")
            .mappings()
            .one()
        )
        assert row.receipt_expires_at > row.backup_expires_at > row.updated_at


def test_signed_ledger_from_another_database_instance_is_rejected(env, tmp_path):
    from uuid import uuid4

    from backend.app.storage.transactions import mac

    backup_at = now()
    ledger = recovery.export_ledger(env)
    ledger["payload"]["instance_id"] = str(uuid4())
    ledger["signature"] = mac(ledger["payload"], True).hex()
    with pytest.raises(Problem, match="LEDGER_INVALID"):
        recovery.reconcile(
            env, ledger, backup_at=backup_at, objects=PrivateObjects(tmp_path / "objects")
        )


def test_only_migration_role_can_change_recovery_gate_or_policy_head(env):
    from sqlalchemy.exc import DBAPIError

    with env.app.begin() as c:
        assert execute(c, "SELECT state FROM recovery_state").scalar_one() == "READY"
    for role in ("app", "worker", "purge"):
        with pytest.raises(DBAPIError), getattr(env, role).begin() as c:
            execute(c, "UPDATE recovery_state SET state='LOCKED'")
        with pytest.raises(DBAPIError), getattr(env, role).begin() as c:
            execute(c, "UPDATE retention_policy_heads SET version=version+1")
