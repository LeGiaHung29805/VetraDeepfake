"""Editor, reviewer and publisher bound to an immutable release in their organization."""

from uuid import UUID

from psycopg.types.json import Jsonb
from sqlalchemy.exc import SQLAlchemyError

from ..access.scope import staff
from ..analysis.service import FIXTURES
from ..knowledge_releases.service import digest
from ..storage.db import execute, one, rows
from ..storage.transactions import Problem, lock
from .published_catalog import catalog, plain
from .published_models import VeeSourceRights

DEFAULT_POLICY = "ENG03_44"


def namespace(org):
    return f"vee-published:{org}:"


def _ready(c):
    return bool(one(c, "SELECT to_regclass('vee_kb_releases') AS relation").relation)


def _require_schema(c):
    if not _ready(c):
        raise Problem(503, "VEE_KB_SCHEMA_UPGRADE_REQUIRED")


def stage(c, actor, body):
    staff(c, actor, "editor")
    _require_schema(c)
    lock(c, namespace(actor.org))
    cards, sources = catalog()
    chosen = [plain(cards[key]) for key in sorted(body.cards)]
    required = {key for card in chosen for key in card["sources"]}
    if {row.source_id for row in body.source_rights} != required:
        raise Problem(422, "VEE_KB_SOURCE_SET")
    payload = {
        "format": "vee-authorized-v1",
        "locale": "vi",
        "policy": DEFAULT_POLICY,
        "environment": body.environment,
        "cards": chosen,
        "sources": [
            plain(sources[row.source_id]) | {"rights": row.model_dump(mode="json")}
            for row in sorted(body.source_rights, key=lambda item: item.source_id)
        ],
    }
    checksum = digest(payload)
    if one(
        c,
        "SELECT 1 FROM vee_kb_releases WHERE org_id=:o AND digest=:d",
        o=actor.org,
        d=checksum,
    ):
        raise Problem(409, "VEE_KB_RELEASE_EXISTS")
    release = execute(
        c,
        """INSERT INTO vee_kb_releases(org_id,editor_id,environment,digest,payload)
        VALUES(:o,:editor,:env,:d,:payload) RETURNING release_id""",
        o=actor.org,
        editor=actor.id,
        env=body.environment,
        d=checksum,
        payload=Jsonb(payload),
    ).scalar_one()
    return {
        "release_id": release,
        "digest": checksum.hex(),
        "version": 0,
        "environment": body.environment,
    }


def _release(c, org, release_id):
    return one(
        c,
        """SELECT r.*,v.reviewer_id FROM vee_kb_releases r
        LEFT JOIN vee_kb_reviews v USING(org_id,release_id)
        WHERE r.org_id=:o AND r.release_id=:r""",
        o=org,
        r=release_id,
    )


def _verified(row, expected=None):
    return (
        row.digest == digest(row.payload)
        and (expected is None or row.digest.hex() == expected)
        and row.payload["environment"] == row.environment
        and row.payload["format"] == "vee-authorized-v1"
        and row.payload["policy"] == DEFAULT_POLICY
        and row.payload["locale"] == "vi"
    )


def _receipt(row, version):
    return {
        "release_id": row.release_id,
        "digest": row.digest.hex(),
        "version": version,
        "environment": row.environment,
    }


def for_review(c, actor, release_id):
    staff(c, actor, "reviewer")
    _require_schema(c)
    row = _release(c, actor.org, release_id)
    if row is None:
        raise Problem(404, "NOT_FOUND")
    if not _verified(row):
        raise Problem(409, "VEE_KB_DIGEST_MISMATCH")
    return _receipt(row, 0) | {
        "editor_id": row.editor_id,
        "reviewer_id": row.reviewer_id,
        "created_at": row.created_at,
        "payload": row.payload,
    }


def _require_release(c, actor, body):
    row = _release(c, actor.org, body.release_id)
    if not row:
        raise Problem(404, "NOT_FOUND")
    if not _verified(row, body.digest):
        raise Problem(409, "VEE_KB_DIGEST_MISMATCH")
    return row


def _restrictions(c, row, *, expired=None):
    payload = row.payload
    prefix = namespace(row.org_id)
    ids = [
        str(row.release_id),
        *(x["id"] for x in payload["sources"]),
        *(x["id"] for x in payload["cards"]),
    ]
    now = one(c, "SELECT clock_timestamp() AS value").value
    restrictions = {
        (r.target_kind, r.target_id.removeprefix(prefix))
        for r in rows(
            c,
            """SELECT target_kind,target_id FROM ku_revocations
            WHERE target_id=ANY(CAST(:ids AS text[])) AND effective_at<=:at""",
            ids=[prefix + key for key in ids],
            at=now,
        )
    }
    for source in payload["sources"]:
        rights = VeeSourceRights.model_validate(source["rights"])
        if expired is not None and rights.expires_at <= now:
            expired.add(source["id"])
        if (
            rights.source_id != source["id"]
            or not rights.display
            or not rights.starts_at <= now < rights.expires_at
        ):
            restrictions.add(("SOURCE", source["id"]))
    return restrictions


def review(c, actor, body):
    staff(c, actor, "reviewer")
    _require_schema(c)
    lock(c, namespace(actor.org))
    row = _require_release(c, actor, body)
    if row.editor_id == actor.id:
        raise Problem(403, "VEE_KB_INDEPENDENT_REVIEW_REQUIRED")
    if row.reviewer_id is not None:
        raise Problem(409, "VEE_KB_ALREADY_REVIEWED")
    if _restrictions(c, row):
        raise Problem(409, "VEE_KB_RIGHTS_UNAVAILABLE")
    execute(
        c,
        """INSERT INTO vee_kb_reviews(org_id,release_id,reviewer_id,review_ref)
        VALUES(:o,:r,:reviewer,:ref)""",
        o=actor.org,
        r=row.release_id,
        reviewer=actor.id,
        ref=body.review_ref,
    )
    return _receipt(row, 0)


def activate(c, actor, body):
    staff(c, actor, "publisher")
    _require_schema(c)
    lock(c, namespace(actor.org))
    row = _require_release(c, actor, body)
    if row.reviewer_id is None or row.editor_id == row.reviewer_id:
        raise Problem(409, "VEE_KB_REVIEW_REQUIRED")
    if actor.id in (row.editor_id, row.reviewer_id):
        raise Problem(403, "VEE_KB_INDEPENDENT_PUBLISHER_REQUIRED")
    current = one(
        c,
        "SELECT version FROM vee_kb_heads WHERE org_id=:o AND environment=:e",
        o=actor.org,
        e=row.environment,
    )
    version = current.version if current else 0
    if version != body.expected_version:
        raise Problem(409, "VEE_KB_STALE_HEAD", current=version)
    if _restrictions(c, row):
        raise Problem(409, "VEE_KB_RIGHTS_UNAVAILABLE")
    args = {"o": actor.org, "e": row.environment, "r": row.release_id, "v": version + 1}
    execute(
        c,
        """INSERT INTO vee_kb_activations(org_id,environment,release_id,version,publisher_id)
        VALUES(:o,:e,:r,:v,:publisher)""",
        **args,
        publisher=actor.id,
    )
    execute(
        c,
        """INSERT INTO vee_kb_heads(org_id,environment,release_id,version)
        VALUES(:o,:e,:r,:v) ON CONFLICT(org_id,environment)
        DO UPDATE SET release_id=excluded.release_id,version=excluded.version""",
        **args,
    )
    return _receipt(row, version + 1)


def revoke(c, actor, body):
    staff(c, actor, "publisher")
    _require_schema(c)
    lock(c, namespace(actor.org))
    key = body.target
    if body.kind == "RELEASE":
        try:
            key = str(UUID(key))
        except ValueError:
            raise Problem(422, "VEE_KB_INVALID_TARGET") from None
        known = _release(c, actor.org, UUID(key)) is not None
    else:
        field = "cards" if body.kind == "CARD" else "sources"
        known = (
            one(
                c,
                """SELECT 1 FROM vee_kb_releases r
            WHERE r.org_id=:o AND EXISTS (
              SELECT FROM jsonb_array_elements(r.payload -> CAST(:field AS text)) item
              WHERE item->>'id'=:target)
            LIMIT 1""",
                o=actor.org,
                field=field,
                target=key,
            )
            is not None
        )
    if not known:
        raise Problem(404, "NOT_FOUND")
    event_id = execute(
        c,
        """INSERT INTO ku_revocations(target_kind,target_id,reason,effective_at,actor_id)
        VALUES(:kind,:id,:reason,clock_timestamp(),:a) RETURNING event_id""",
        kind=body.kind,
        id=namespace(actor.org) + key,
        reason=body.reason,
        a=actor.id,
    ).scalar_one()
    return {"event_id": event_id, "version": 1}


def _environment(c, case):
    row = one(c, "SELECT environment,locale FROM ku_pins WHERE request_id=:r", r=case.request_id)
    if row is None or row.locale != "vi":
        return None
    if row.environment == "fixture" and case.synthetic and case.source_sha256.hex() in FIXTURES:
        return "fixture"
    if row.environment == "research" and not case.synthetic:
        return "research"
    return None


def new_pin(c, case, enabled):
    if not enabled:
        return None
    try:
        with c.begin_nested():
            if not _ready(c):
                return None
            # Pin the committed head visible to this SELECT. Activation writes
            # the head atomically. Only projection reads card content and must
            # take the revocation lock, which can block an urgent response.
            head = one(
                c,
                "SELECT release_id FROM vee_kb_heads WHERE org_id=:o AND environment=:e",
                o=case.org_id,
                e=_environment(c, case),
            )
            return str(head.release_id) if head else None
    except SQLAlchemyError:
        return None


def _card_view(card, sources):
    return {
        **{key: card[key] for key in ("id", "version", "title", "guidance")},
        "citations": [
            {
                **{key: sources[sid][key] for key in ("id", "publisher", "title", "locator")},
                "version": sources[sid]["rights"]["version"],
            }
            for sid in card["sources"]
        ],
    }


def projection(c, case, enabled, pin, scope, action):
    """Caller has checked case ownership. Every response checks current rights."""
    from .step_context import current, kb_failure

    if not enabled or pin is None:
        kb_failure("UNAVAILABLE", "DISABLED" if not enabled else "PIN_MISSING")
        return None
    try:
        with c.begin_nested():
            if not _ready(c):
                kb_failure("UNAVAILABLE", "PIN_MISSING")
                return None
            execute(
                c,
                "SELECT pg_advisory_xact_lock_shared(hashtextextended(:k,0))",
                k=namespace(case.org_id),
            )
            row = _release(c, case.org_id, UUID(pin))
            if (
                row is None
                or row.reviewer_id is None
                or row.editor_id == row.reviewer_id
                or row.environment != _environment(c, case)
                or not _verified(row)
                or not one(
                    c,
                    "SELECT 1 FROM vee_kb_activations WHERE org_id=:o AND release_id=:r LIMIT 1",
                    o=case.org_id,
                    r=row.release_id,
                )
            ):
                kb_failure("UNAVAILABLE", "RIGHTS_DENIED")
                return None
            expired = set()
            revoked = _restrictions(c, row, expired=expired)
            if ("RELEASE", pin) in revoked:
                kb_failure("REVOKED", "RELEASE_BLOCKED")
                return None
            facts = scope.guidance_signals
            sources = {source["id"]: source for source in row.payload["sources"]}
            for card in sorted(
                row.payload["cards"], key=lambda item: (item["priority"], item["id"])
            ):
                if (
                    action in card["actions"]
                    and set(card["requires"]) <= facts
                    and not facts.intersection(card["blocks"])
                ):
                    blocked = ("CARD", card["id"]) in revoked
                    if blocked or any(("SOURCE", sid) in revoked for sid in card["sources"]):
                        if batch := current.get():
                            batch.excluded = True
                        if not blocked and expired.intersection(card["sources"]):
                            kb_failure("EXPIRED", "EXPIRED")
                        else:
                            kb_failure("REVOKED", "CARD_BLOCKED" if blocked else "SOURCE_BLOCKED")
                        continue
                    return {
                        "release": str(row.release_id),
                        "simulated": False,
                        "cards": [_card_view(card, sources)],
                    }
    except SQLAlchemyError:
        kb_failure("ERROR", "READ_FAILED")
    except (ValueError, TypeError, KeyError):
        kb_failure("ERROR", "VALIDATION_FAILED")
    return None
