"""Select the presentation protocol for authorized cases and prevent parallel sessions."""

from ..storage.db import one
from ..storage.transactions import Problem


def has_v2(c, request_id):
    if one(c, "SELECT to_regclass('vee_session_versions') AS relation").relation is None:
        return False
    return (
        one(c, "SELECT 1 FROM vee_session_versions WHERE request_id=:r AND version=0", r=request_id)
        is not None
    )


def has_legacy(c, request_id):
    return (
        one(c, "SELECT 1 FROM verification_sessions WHERE request_id=:r", r=request_id) is not None
    )


def require_protocol(c, request_id, *, v2):
    # Call with the request row locked for writes in both start paths.
    if v2:
        status = one(
            c,
            """SELECT to_regclass('vee_session_versions') AS relation,
                EXISTS(SELECT FROM verification_sessions WHERE request_id=:r) AS legacy""",
            r=request_id,
        )
        if not status.relation:
            raise Problem(503, "VEE_SCHEMA_UPGRADE_REQUIRED")
        conflict = status.legacy
    else:
        conflict = has_v2(c, request_id)
    if conflict:
        raise Problem(409, "VERIFICATION_PROTOCOL_CONFLICT")


def web_protocol(c, request_id, experiment):
    """Call only after the owner assessment was authorized in this transaction."""
    sample = experiment and one(
        c, "SELECT 1 FROM ku_pins WHERE request_id=:r AND environment='fixture'", r=request_id
    )
    if has_v2(c, request_id):
        return "V2" if sample else "V2_DISABLED"
    if sample and not has_legacy(c, request_id):
        return "V2"
    return None
