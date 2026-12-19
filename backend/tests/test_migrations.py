import os
import shutil
import subprocess
from pathlib import Path

import pytest
from sqlalchemy.exc import IntegrityError

from backend.app.analysis.store import accept
from backend.app.storage.db import execute, url
from backend.app.storage.purge import purge, remove, restore_barrier
from backend.app.storage.transactions import Problem

from .conftest import person


def test_db12_restart_migration(db):
    db.upgrade("m01")
    with db.migrate.begin() as c:
        actor = person(c)
    with pytest.raises(IntegrityError), db.migrate.begin() as c:
        execute(
            c,
            """INSERT INTO analysis_requests(request_id,org_id,owner_id,idempotency_key,digest,source_sha256,deadline,expires_at,synthetic,retention_policy_id)
        VALUES(gen_random_uuid(),:org,NULL,:h,:h,:h,now(),now()+interval '1 day',true,'fixture-v1')""",
            org=actor.org,
            h=bytes(32),
        )
    db.upgrade("m03")
    # Stop after DDL, before the version is recorded. No half-upgraded schema may survive.
    with pytest.raises(RuntimeError), db.migrate.begin() as c:
        c.exec_driver_sql("CREATE TABLE ku_sources (invalid int)")
        raise RuntimeError("interrupted")
    db.upgrade()
    db.upgrade()
    with db.migrate.begin() as c:
        assert execute(c, "SELECT principal_id FROM principals").scalar_one() == actor.id
        assert execute(c, "SELECT count(*) FROM alembic_version").scalar_one() == 1
        assert (
            execute(
                c,
                "SELECT count(*) FROM information_schema.tables WHERE table_schema=current_schema()",
            ).scalar_one()
            >= 45
        )
        plan = execute(
            c,
            """EXPLAIN (ANALYZE,FORMAT JSON) SELECT request_id FROM analysis_requests
            WHERE owner_id=:uid AND org_id=:org AND deleted_at IS NULL ORDER BY created_at DESC,request_id DESC LIMIT 20""",
            uid=actor.id,
            org=actor.org,
        ).scalar_one()
        assert "Execution Time" in plan[0]


def test_db08_restore_from_dump(env):
    binary = shutil.which("pg_dump") or str(
        Path(os.getenv("VETRA_PG_BIN", r"C:\Program Files\PostgreSQL\15\bin")) / "pg_dump.exe"
    )
    if not Path(binary).exists():
        pytest.skip("requires PostgreSQL client tools")
    with env.app.begin() as c:
        r = accept(c, env.a, "recover", bytes(32))
    u = url("migrate", True)
    # Only this test's private schema, never a full cluster or a real user's records.
    dump = subprocess.run(
        [
            binary,
            "-h",
            u.host,
            "-p",
            str(u.port or 5432),
            "-U",
            u.username,
            "-d",
            u.database,
            "--data-only",
            "--inserts",
            "--no-owner",
            "--no-privileges",
            *[
                f"--table={env.schema}.{name}"
                for name in ("analysis_requests", "ku_pins", "job_leases")
            ],
        ],
        env={**os.environ, "PGPASSWORD": u.password},
        capture_output=True,
        check=True,
    ).stdout.decode("utf8")
    inserts = [x for x in dump.splitlines() if x.startswith("INSERT INTO " + env.schema + ".")]
    assert len(inserts) == 3
    with env.app.begin() as c:
        remove(c, env.a, r, "erase")
        ledger = {execute(c, "select request_ref from deletion_jobs").scalar_one()}
    assert purge(env.purge, r, lambda _: None)
    with env.migrate.begin() as c:
        for statement in inserts:
            c.exec_driver_sql(statement, execution_options={"no_parameters": True})
        execute(c, "DELETE FROM deletion_jobs")
    with pytest.raises(Problem, match="LEDGER"):
        restore_barrier(env, None, lambda _: None)
    with pytest.raises(Problem, match="LEDGER"):
        restore_barrier(env, ledger, lambda _: None)
    with env.app.begin() as c:
        assert execute(c, "SELECT state FROM recovery_state").scalar_one() == "LOCKED"


def test_role_boundaries(env, monkeypatch):
    from sqlalchemy.exc import DBAPIError

    for role in ("app", "worker", "purge"):
        with pytest.raises(DBAPIError), getattr(env, role).begin() as c:
            execute(
                c, "INSERT INTO model_pointers VALUES ('unauthorized',:bundle,0)", bundle=env.bundle
            )
    monkeypatch.setenv("VETRA_TEST_APP_URL", "postgresql+psycopg://vetra_app:test@localhost/vetra")
    with pytest.raises(ValueError):
        url("app", True)
