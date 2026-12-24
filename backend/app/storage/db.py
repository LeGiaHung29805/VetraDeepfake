import os
from contextlib import contextmanager
from contextvars import ContextVar
from functools import lru_cache
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

_command_settings = ContextVar("command_settings", default=None)


@contextmanager
def command_settings():
    """Reuse only requested file-backed values for the lifetime of one command."""
    values = {}
    token = _command_settings.set(values)
    try:
        yield
    finally:
        values.clear()
        _command_settings.reset(token)


def setting(name, test=False):
    k = ("VETRA_TEST_" if test else "VETRA_") + name
    value = os.environ.get(k)
    if not value and "LOCALAPPDATA" in os.environ:
        values = _command_settings.get()
        if values is not None and k in values:
            return values[k]
        value = dotenv_values(
            Path(os.environ["LOCALAPPDATA"]) / "VetraDeepfake/postgres/local.env"
        ).get(k)
        if values is not None and value:
            values[k] = value
    if not value:
        raise RuntimeError(f"Missing {k}")
    return value


def url(role, test=False):
    if role not in {"migrate", "app", "worker", "purge"}:
        raise ValueError("unknown role")
    u = make_url(setting(role.upper() + "_URL", test))
    name = "vetra_test" if test else "vetra"
    if (
        u.drivername != "postgresql+psycopg"
        or u.database != name
        or u.username != name + "_" + role
        or not u.password
        or not u.host
        or (test and (u.host not in {"localhost", "127.0.0.1"} or u.query))
    ):
        raise ValueError("Invalid Vetra DSN or role")
    return u


@lru_cache
def engine(role="app", test=False):
    return create_engine(
        url(role, test),
        pool_pre_ping=True,
        hide_parameters=True,
        connect_args={
            "connect_timeout": 5,
            "options": "-c timezone=UTC -c lock_timeout=5000 -c statement_timeout=15000",
        },
    )


def execute(c, query, **params):
    return c.execute(text(query), params)


def one(c, query, **params):
    return execute(c, query, **params).mappings().one_or_none()


def rows(c, query, **params):
    return execute(c, query, **params).mappings().all()
