import hmac
import secrets
import unicodedata
from datetime import timedelta
from functools import lru_cache

import pyotp
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from cryptography.fernet import Fernet, InvalidToken
from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator

from ..storage.db import execute, one, rows, setting
from ..storage.transactions import Actor, Intent, Problem, mac, now

HASHER = PasswordHasher()
COOKIE = {"USER": "__Host-vetra-user", "STAFF": "__Host-vetra-staff"}


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    handle: str = Field(min_length=3, max_length=60)
    password: SecretStr = Field(min_length=12, max_length=256)

    @field_validator("handle")
    @classmethod
    def normalize(cls, v):
        name = unicodedata.normalize("NFKC", v).strip().casefold()
        if not 3 <= len(name) <= 60 or not all(x.isalnum() or x in "._-" for x in name):
            raise ValueError("handle")
        return name


class Registration(Credentials):
    display_name: str = Field(min_length=1, max_length=100)

    @field_validator("display_name")
    @classmethod
    def display(cls, v):
        if not v.strip() or not v.isprintable():
            raise ValueError("display_name")
        return v.strip()


class Login(Credentials):
    otp: SecretStr | None = None


@lru_cache
def dummy():
    return HASHER.hash(secrets.token_urlsafe())


def limit(engine, test, realm, ip, handle):
    # Independent transaction: rejected authentication also consumes the allowance.
    with engine.begin() as c:
        for bucket, maximum in [(("ip", ip), 60), (("name", handle), 12)]:
            n = execute(
                c,
                """INSERT INTO auth_limits VALUES(:b,1,now()+interval '1 minute')
            ON CONFLICT(bucket) DO UPDATE SET
            attempts=CASE WHEN auth_limits.until_at<=now() THEN 1 ELSE auth_limits.attempts+1 END,
            until_at=CASE WHEN auth_limits.until_at<=now() THEN excluded.until_at ELSE auth_limits.until_at END
            RETURNING attempts""",
                b=mac([realm, bucket], test),
            ).scalar_one()
            if n > maximum:
                return False
    return True


def register(c, body, key, test):
    org = execute(c, "SELECT org_id FROM organizations WHERE code='local'").scalar_one()
    intent = Intent(
        c,
        Actor(org, org, test=test),
        "POST",
        "auth/register",
        key,
        body.model_dump(mode="json") | {"password": body.password.get_secret_value()},
    )
    if intent.old:
        return {"user_id": intent.old.result_id, "display_name": body.display_name}
    uid = execute(
        c,
        """INSERT INTO principals(org_id,handle_norm,display_name,password_hash)
      VALUES(:org,:h,:d,:pw) ON CONFLICT(org_id,realm,handle_norm) DO NOTHING RETURNING principal_id""",
        org=org,
        h=body.handle,
        d=body.display_name,
        pw=HASHER.hash(body.password.get_secret_value()),
    ).scalar()
    if not uid:
        raise Problem(409, "HANDLE_UNAVAILABLE")
    intent.save("Registration", uid)
    return {"user_id": uid, "display_name": body.display_name}


def capabilities(c, principal):
    if principal.realm == "USER":
        return ("user",)
    return tuple(
        v.role
        for v in rows(
            c,
            """SELECT role FROM role_grants WHERE principal_id=:id AND org_id=:o
        AND valid_from<=now() AND revoked_at IS NULL AND role<>'user' ORDER BY role""",
            id=principal.principal_id,
            o=principal.org_id,
        )
    )


def revoke(c, token, test):
    if token:
        execute(
            c,
            "UPDATE auth_sessions SET revoked_at=now() WHERE token_digest=:d AND revoked_at IS NULL",
            d=mac(token, test),
        )


def profile(p, roles, expires):
    return {
        "id": p.principal_id,
        "display_name": p.display_name,
        "capabilities": roles,
        "expires_at": expires,
    }


def login(c, realm, body, previous, test):
    p = one(
        c,
        """SELECT p.* FROM principals p JOIN organizations o USING(org_id)
      WHERE o.code='local' AND realm=:realm AND handle_norm=:name""",
        realm=realm,
        name=body.handle,
    )
    fallback = dummy()
    invalid = Problem(401, "INVALID_CREDENTIALS")
    try:
        HASHER.verify(p.password_hash if p else fallback, body.password.get_secret_value())
    except (VerificationError, InvalidHashError):
        raise invalid from None
    if not p or p.status != "ACTIVE":
        raise invalid
    roles = capabilities(c, p)
    if not roles:
        raise invalid
    at = now()
    if realm == "STAFF":
        if not body.otp or not p.mfa_cipher:
            raise invalid
        try:
            secret = Fernet(setting("KEY", test)).decrypt(p.mfa_cipher).decode()
            totp = pyotp.TOTP(secret)
            step = totp.timecode(at)
            if not totp.verify(body.otp.get_secret_value(), for_time=at):
                raise invalid
        except (InvalidToken, ValueError):
            raise invalid from None
        if not execute(
            c,
            """UPDATE principals SET last_totp=:step WHERE principal_id=:p
                           AND (last_totp IS NULL OR last_totp<:step)""",
            step=step,
            p=p.principal_id,
        ).rowcount:
            raise invalid
    revoke(c, previous, test)
    token = secrets.token_urlsafe(32)
    csrf = mac(["csrf", token], test).hex()
    expiry = at + timedelta(hours=1 if realm == "STAFF" else 8)
    execute(
        c,
        """INSERT INTO auth_sessions(principal_id,realm,token_digest,csrf_digest,expires_at,mfa_at)
      VALUES(:p,:realm,:token,:csrf,:exp,:mfa)""",
        p=p.principal_id,
        realm=realm,
        token=mac(token, test),
        csrf=mac(csrf, test),
        exp=expiry,
        mfa=at if realm == "STAFF" else None,
    )
    return token, profile(p, roles, expiry) | {"csrf_token": csrf}


def web_bearer(c, request, test, realm="USER"):
    return web_identity(c, request, test, realm)[1]


def web_identity(c, request, test, realm="USER"):
    """Return the locked actor for this transaction and a short-lived token for later work."""
    token = request.cookies.get(COOKIE[realm])
    actor, _ = authenticate(c, request, realm, test, write=request.method != "GET")
    return actor, (
        Fernet(setting("KEY", test))
        .encrypt(realm.lower().encode() + b":" + mac(token, test))
        .decode()
    )


def bearer(c, credential, test, realm="USER"):
    prefix = realm.lower().encode() + b":"
    try:
        payload = Fernet(setting("KEY", test)).decrypt(credential.encode(), ttl=60)
        if len(payload) != len(prefix) + 32 or not payload.startswith(prefix):
            raise InvalidToken
    except InvalidToken:
        raise Problem(401, "INVALID_BEARER") from None
    session = active(c, realm, payload[len(prefix) :])
    return Actor(session.principal_id, session.org_id, realm, capabilities(c, session), test)


def authenticate(c, request, realm, test, write=False):
    token = request.cookies.get(COOKIE[realm])
    if not token:
        raise Problem(401, "SESSION_REQUIRED")
    session = active(c, realm, mac(token, test))
    if (write or "x-csrf-token" in request.headers) and not hmac.compare_digest(
        session.csrf_digest, mac(request.headers.get("x-csrf-token", ""), test)
    ):
        raise Problem(403, "CSRF")
    roles = capabilities(c, session)
    if not roles:
        raise Problem(403, "ROLE_REQUIRED")
    return Actor(session.principal_id, session.org_id, realm, roles, test), profile(
        session, roles, session.expires_at
    ) | {"csrf_token": mac(["csrf", token], test).hex()}


def active(c, realm, digest):
    session = one(
        c,
        """SELECT s.*,p.org_id,p.display_name FROM auth_sessions s JOIN principals p USING(principal_id,realm)
      WHERE s.realm=:realm AND token_digest=:d AND expires_at>clock_timestamp() AND revoked_at IS NULL
      AND p.status='ACTIVE' FOR SHARE OF s,p""",
        realm=realm,
        d=digest,
    )
    if not session:
        raise Problem(401, "SESSION_REQUIRED")
    return session
