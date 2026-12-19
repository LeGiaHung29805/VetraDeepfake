"""Disposable MFA identities for isolated integration schemas."""

import pyotp
from backend.app.access.auth import HASHER
from backend.app.storage.db import execute, setting
from backend.tests.conftest import person
from cryptography.fernet import Fernet


def provision(env, role="operator", *, handle=None):
    login = {"handle": handle or "test-" + role, "password": "only-a-test-password"}
    secret = pyotp.random_base32()
    with env.migrate.begin() as c:
        actor = person(c, role)
        execute(
            c,
            """UPDATE principals SET handle_norm=:h,password_hash=:pw,mfa_cipher=:m
          WHERE principal_id=:id""",
            id=actor.id,
            h=login["handle"],
            pw=HASHER.hash(login["password"]),
            m=Fernet(setting("KEY", True)).encrypt(secret.encode()),
        )
    return actor, login, secret
