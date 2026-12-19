"""Real pg_dump/restore of one disposable test namespace, never public/live data."""

import os
import re
import shutil
import subprocess
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

from backend.app.storage.db import execute, url
from backend.app.storage.transactions import now
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool


def dump(db, folder):
    assert db.app.url.database == "vetra_test" and re.fullmatch(r"t_[a-f0-9]{32}", db.schema)
    binary = shutil.which("pg_dump") or str(
        Path(os.getenv("VETRA_PG_BIN", r"C:\Program Files\PostgreSQL\15\bin")) / "pg_dump.exe"
    )
    u = url("migrate", True)
    at = now()
    content = subprocess.run(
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
            "--no-owner",
            "--inserts",
            "--schema=" + db.schema,
        ],
        env={**os.environ, "PGPASSWORD": u.password},
        capture_output=True,
        check=True,
        timeout=60,
    ).stdout.decode("utf8")
    target = folder / "backup.sql"
    target.write_text(content, encoding="utf8")
    return at, target


@contextmanager
def restored(db, backup):
    name = "restore_" + uuid4().hex
    assert db.app.url.database == "vetra_test"
    root = create_engine(url("migrate", True), poolclass=NullPool, hide_parameters=True)
    content = re.sub(r"\b" + re.escape(db.schema) + r"\b", name, backup.read_text(encoding="utf8"))
    content = "\n".join(
        line
        for line in content.splitlines()
        if not line.startswith(("\\restrict ", "\\unrestrict "))
    )
    engines = {
        role: create_engine(
            url(role, True),
            poolclass=NullPool,
            hide_parameters=True,
            connect_args={"options": f"-c search_path={name} -c lock_timeout=5000"},
        )
        for role in ("app", "worker", "purge", "migrate")
    }
    try:
        with root.begin() as c:
            assert execute(c, "SELECT current_database()").scalar_one() == "vetra_test"
            c.exec_driver_sql(content, execution_options={"no_parameters": True})
            c.exec_driver_sql(f"UPDATE {name}.recovery_state SET state='LOCKED'")
        yield SimpleNamespace(**engines, schema=name)
    finally:
        for engine in engines.values():
            engine.dispose()
        with root.begin() as c:
            c.exec_driver_sql(f"DROP SCHEMA IF EXISTS {name} CASCADE")
        root.dispose()
