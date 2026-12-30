"""Gate the simulated catalog by case and apply current revocations at read time."""

from sqlalchemy.exc import SQLAlchemyError

from ..access.scope import staff
from ..analysis.service import FIXTURES
from ..storage.db import execute, one, rows
from ..storage.transactions import Problem, lock
from .sample_catalog import CURRENT, load_sample_kb
from .step_context import kb_failure

SAMPLE_DIGEST = "7ed1868c4a2c894766558971097da819a856790155766a6fbe16e5031b4a7ba2"
REASONS = {"SOURCE_WITHDRAWN", "INCORRECT_CONTENT", "EXPIRED"}


def allowed(c, case, enabled):
    return (
        enabled
        and case.synthetic
        and case.source_sha256.hex() in FIXTURES
        and one(
            c,
            """SELECT 1 FROM ku_pins
            WHERE request_id=:r AND environment='fixture' AND locale='vi'""",
            r=case.request_id,
        )
        is not None
    )


def new_pin(c, case, enabled):
    # Pin immutable TEST_R8 metadata without loading the catalog on the
    # warning path. projection() validates the actual content before use.
    return SAMPLE_DIGEST if allowed(c, case, enabled) else None


def namespace(org):
    return f"vee-sample:{org}:"


def restrictions(c, org_id, kb):
    """Keep the shared org lock until the caller finishes its transaction."""
    prefix = namespace(org_id)
    targets = [
        prefix + code for code in (*kb.references, *(row["id"] for row in kb.cards), kb.release)
    ]
    execute(c, "SELECT pg_advisory_xact_lock_shared(hashtextextended(:key,0))", key=prefix)
    return {
        (row.target_kind, row.target_id.removeprefix(prefix)): row.reason
        for row in rows(
            c,
            """SELECT target_kind,target_id,reason FROM ku_revocations
            WHERE target_id=ANY(CAST(:ids AS text[])) AND effective_at<=clock_timestamp()
            ORDER BY effective_at,event_id""",
            ids=targets,
        )
    }


def projection(c, case, enabled, pin):
    if pin is None or not allowed(c, case, enabled):
        kb_failure(
            "UNAVAILABLE",
            "DISABLED" if not enabled else "PIN_MISSING" if pin is None else "RIGHTS_DENIED",
        )
        return None, frozenset()
    try:
        kb = load_sample_kb(CURRENT)
        if kb.digest != pin:
            kb_failure("UNAVAILABLE", "PIN_MISMATCH")
            return None, frozenset()
        with c.begin_nested():
            revoked = frozenset(restrictions(c, case.org_id, kb))
        if ("RELEASE", kb.release) not in revoked:
            return kb, revoked
        kb_failure("REVOKED", "RELEASE_BLOCKED")
    except (SQLAlchemyError, OSError):
        kb_failure("ERROR", "READ_FAILED")
    except (ValueError, KeyError, TypeError):
        kb_failure("ERROR", "VALIDATION_FAILED")
    return None, frozenset()


def revoke(c, actor, kind, target, reason):
    staff(c, actor, "publisher")
    kb = load_sample_kb(CURRENT)
    if reason not in REASONS or not kb.knows(kind, target):
        raise Problem(422, "INVALID_SAMPLE_REVOCATION")
    prefix = namespace(actor.org)
    lock(c, prefix)
    execute(
        c,
        """INSERT INTO ku_revocations(target_kind,target_id,reason,effective_at,actor_id)
        VALUES(:kind,:target,:reason,clock_timestamp(),:actor)""",
        kind=kind,
        target=prefix + target,
        reason=reason,
        actor=actor.id,
    )
