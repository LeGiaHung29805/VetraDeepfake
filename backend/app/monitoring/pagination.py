"""Persist identifiers, never private input or a transaction across requests."""

import hmac
import json
import math
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from cryptography.fernet import Fernet, InvalidToken

from ..storage.db import execute, one, rows, setting
from ..storage.transactions import Problem, lock, mac, now

TTL = timedelta(minutes=10)
MAX_ITEMS = 10_000
MAX_ACTIVE = 32
MAX_MEMBERS = 120_000
PURPOSE = "operator-cases-v1"


def scope(c, actor, filters):
    grants = rows(
        c,
        """SELECT role,valid_from FROM role_grants
        WHERE principal_id=:p AND org_id=:o AND revoked_at IS NULL AND valid_from<=now()
        ORDER BY role,valid_from""",
        p=actor.id,
        o=actor.org,
    )
    roles = mac([PURPOSE, [(g.role, g.valid_from.astimezone(UTC)) for g in grants]], actor.test)
    filtered = mac(
        filters.model_dump(mode="json", exclude={"cursor"}, exclude_none=True), actor.test
    )
    return roles, filtered


def signature(actor, payload, roles, filtered):
    return mac(
        [
            PURPOSE,
            actor.realm,
            actor.org,
            actor.id,
            sorted(actor.roles),
            roles.hex(),
            filtered.hex(),
            payload,
        ],
        actor.test,
    ).hex()


def token(actor, snapshot, before, roles, filtered):
    payload = [
        1,
        str(snapshot.snapshot_id),
        snapshot.created_at.isoformat(),
        before[0].isoformat() if before else None,
        str(before[1]) if before else None,
    ]
    return (
        Fernet(setting("KEY", actor.test))
        .encrypt(
            json.dumps(
                [payload, signature(actor, payload, roles, filtered)], separators=(",", ":")
            ).encode()
        )
        .decode()
    )


def begin(c, actor, filters, selection, params):
    roles, filtered = scope(c, actor, filters)
    at = now()
    if filters.cursor:
        try:
            payload, supplied = json.loads(
                Fernet(setting("KEY", actor.test)).decrypt(
                    filters.cursor.encode(), ttl=int(TTL.total_seconds())
                )
            )
            if (
                not isinstance(payload, list)
                or len(payload) != 5
                or payload[0] != 1
                or not isinstance(supplied, str)
                or not hmac.compare_digest(signature(actor, payload, roles, filtered), supplied)
            ):
                raise ValueError
            sid = UUID(payload[1])
            stamp = datetime.fromisoformat(payload[2])
            before = (datetime.fromisoformat(payload[3]), UUID(payload[4])) if payload[3] else None
            if stamp.tzinfo is None or (before and before[0].tzinfo is None):
                raise ValueError
            snapshot = one(
                c,
                """SELECT * FROM investigation_snapshots WHERE snapshot_id=:sid
                AND org_id=:o AND principal_id=:p AND purpose=:purpose AND page_size=:size
                AND role_mac=:roles AND filter_mac=:filtered AND created_at=:stamp
                AND expires_at>:at AND created_at<=:at""",
                sid=sid,
                o=actor.org,
                p=actor.id,
                purpose=PURPOSE,
                size=filters.limit,
                roles=roles,
                filtered=filtered,
                stamp=stamp,
                at=at,
            )
            if not snapshot:
                raise ValueError
            return snapshot, before, roles, filtered
        except (ValueError, TypeError, IndexError, InvalidToken):
            raise Problem(400, "CURSOR") from None

    lock(c, PURPOSE + ":" + str(actor.id))
    execute(
        c,
        "DELETE FROM investigation_snapshots WHERE principal_id=:p AND expires_at<=:at",
        p=actor.id,
        at=at,
    )
    active = one(
        c,
        "SELECT count(*) n,min(expires_at) earliest FROM investigation_snapshots WHERE principal_id=:p",
        p=actor.id,
    )
    if active.n >= MAX_ACTIVE:
        raise Problem(
            429,
            "SEARCH_LIMIT",
            retry_after_s=max(1, math.ceil((active.earliest - at).total_seconds())),
        )
    snapshot = one(
        c,
        """INSERT INTO investigation_snapshots
        (snapshot_id,org_id,principal_id,purpose,filter_mac,role_mac,page_size,created_at,expires_at)
        VALUES(:sid,:o,:p,:purpose,:filtered,:roles,:size,:at,:expiry) RETURNING *""",
        sid=uuid4(),
        o=actor.org,
        p=actor.id,
        purpose=PURPOSE,
        filtered=filtered,
        roles=roles,
        size=filters.limit,
        at=at,
        expiry=at + TTL,
    )
    inserted = execute(
        c,
        """INSERT INTO investigation_snapshot_items(snapshot_id,request_id,owner_id,opened_at)
        SELECT :sid,selected.* FROM ("""
        + selection
        + """ AND a.created_at<=:as_of
        ORDER BY a.created_at DESC,a.request_id DESC LIMIT :cap) selected""",
        **params,
        sid=snapshot.snapshot_id,
        as_of=at,
        cap=MAX_ITEMS + 1,
    ).rowcount
    if inserted > MAX_ITEMS:
        raise Problem(422, "SEARCH_TOO_BROAD")
    # Permit small interactive searches without increasing the old 12x10k row budget.
    usage = rows(
        c,
        """SELECT s.expires_at,count(*) n FROM investigation_snapshots s
        JOIN investigation_snapshot_items m USING(snapshot_id)
        WHERE s.principal_id=:p AND s.snapshot_id<>:sid
        GROUP BY s.expires_at ORDER BY s.expires_at""",
        p=actor.id,
        sid=snapshot.snapshot_id,
    )
    excess = inserted + sum(item.n for item in usage) - MAX_MEMBERS
    if excess > 0:
        for item in usage:
            excess -= item.n
            if excess <= 0:
                raise Problem(
                    429,
                    "SEARCH_LIMIT",
                    retry_after_s=max(1, math.ceil((item.expires_at - at).total_seconds())),
                )
        raise Problem(422, "SEARCH_TOO_BROAD")
    return snapshot, None, roles, filtered
