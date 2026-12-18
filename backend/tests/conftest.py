import socket
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

from backend.app.storage.db import execute, url
from backend.app.storage.transactions import Actor, now


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    original = socket.socket.connect

    def connect(sock, addr):
        if isinstance(addr, tuple) and addr[0] not in {"127.0.0.1", "::1", "localhost"}:
            raise AssertionError("external connections forbidden")
        return original(sock, addr)

    monkeypatch.setattr(socket.socket, "connect", connect)


@pytest.fixture
def clock():
    class Clock:
        time = now()

        def tick(self, seconds):
            self.time += timedelta(seconds=seconds)
            return self.time

    return Clock()


@pytest.fixture
def db():
    # Every test gets a new schema, including its own Alembic revision history.
    schema = "t_" + uuid4().hex
    root = create_engine(url("migrate", True), poolclass=NullPool)
    engines = {
        name: create_engine(
            url(name, True),
            connect_args={"options": f"-c search_path={schema} -c lock_timeout=5000"},
            poolclass=NullPool,
            hide_parameters=True,
        )
        for name in ("migrate", "app", "worker", "purge")
    }
    with root.begin() as c:
        assert c.exec_driver_sql("SELECT current_database()").scalar_one() == "vetra_test"
        c.exec_driver_sql(f"CREATE SCHEMA {schema}")
        c.exec_driver_sql(
            f"GRANT USAGE ON SCHEMA {schema} TO vetra_test_app,vetra_test_worker,vetra_test_purge"
        )
    cfg = Config(str(Path(__file__).parents[1] / "alembic.ini"))

    def upgrade(target="head"):
        with engines["migrate"].connect() as c:
            cfg.attributes["connection"] = c
            command.upgrade(cfg, target)

    try:
        yield SimpleNamespace(**engines, upgrade=upgrade, schema=schema)
    finally:
        with root.begin() as c:
            c.exec_driver_sql(f"DROP SCHEMA {schema} CASCADE")
        for e in [*engines.values(), root]:
            e.dispose()


def person(c, role="user", org=None):
    if org is None:
        org = execute(c, "select org_id from organizations where code='local'").scalar_one()
    realm = "USER" if role == "user" else "STAFF"
    uid = execute(
        c,
        """INSERT INTO principals(org_id,realm,handle_norm,display_name,password_hash)
    VALUES(:o,:realm,:h,'fixture','disabled') returning principal_id""",
        o=org,
        realm=realm,
        h=uuid4().hex,
    ).scalar_one()
    if realm == "STAFF":
        execute(
            c,
            "INSERT INTO role_grants(principal_id,org_id,role) VALUES(:u,:o,:role)",
            u=uid,
            o=org,
            role=role,
        )
    return Actor(uid, org, realm, (role,), True)


@pytest.fixture
def env(db):
    db.upgrade()
    with db.migrate.begin() as c:
        db.a = person(c)
        db.b = person(c)
        db.reviewer = person(c, "case_reviewer")
        from backend.app.analysis.service import seed

        db.bundle = seed(c)
    return db
