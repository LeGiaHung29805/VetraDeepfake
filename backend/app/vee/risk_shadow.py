"""Best-effort after-response evaluation. No HTTP or prompt reads this store."""

import json
import logging
import os
from dataclasses import asdict
from time import perf_counter_ns

from ..storage.db import execute, one, rows
from ..storage.transactions import Problem, now
from . import risk

log = logging.getLogger(__name__)


def enabled():
    return os.environ.get("VETRA_VEE_RISK_SHADOW") == "1"


def _current(c, token, test, request_id):
    from .service import _dispatch_context

    case, state, bundle = _dispatch_context(c, token, test, request_id)
    if state.risk_policy != risk.POLICY or not enabled():
        return ()
    if not one(c, "SELECT to_regclass('vee_risk_shadow') AS relation").relation:
        raise ValueError("MISSING_SCHEMA")
    items = risk.snapshots(state, state.project(bundle), state.result(bundle))
    if case.expires_at <= now():
        return ()
    return items


def dispatch(db, token, test, request_id, state, scopes, hits):
    """The response has already been sent. Never hold a case lock while scoring."""
    from ..monitoring.vee_steps import failure, record_background

    def missed(reason):
        failure(db, request_id, state, reason)

    if not enabled():
        missed("DISABLED")
        return
    try:
        items = risk.snapshots(state, scopes, hits)
        started = perf_counter_ns()
        results = [risk.score(item) for item in items]
        elapsed = (perf_counter_ns() - started) // 1_000_000
        with db.begin() as c:
            # Re-check bearer, organisation, live owner, bundle and effective facts
            # under the case lock. A newer non-evidence command is harmless.
            if items != _current(c, token, test, request_id) or not enabled():
                log.info("VEE_RISK_STALE")
                raise ValueError("STALE")
            for item, result in zip(items, results, strict=True):
                execute(
                    c,
                    """INSERT INTO vee_risk_shadow
                    (request_id,evidence_revision,policy,action_ref,operation,snapshot,result)
                    VALUES(:r,:revision,:policy,:ref,:op,CAST(:snapshot AS jsonb),CAST(:result AS jsonb))
                    ON CONFLICT DO NOTHING""",
                    r=request_id,
                    revision=item.evidence_revision,
                    policy=item.policy,
                    ref=item.action_ref,
                    op=item.operation,
                    snapshot=json.dumps(asdict(item)),
                    result=json.dumps(asdict(result)),
                )
            if not enabled():
                raise ValueError("DISABLED")
        if items:
            record_background("SHADOW", "SHADOW", elapsed)
    except Problem:
        log.info("VEE_RISK_ACCESS_OR_VERSION")
        missed("ACCESS_OR_VERSION")
    except (KeyError, TypeError, ValueError) as exc:
        missed(str(exc) if str(exc) in {"STALE", "DISABLED"} else "INVALID_OR_UNAVAILABLE")
        log.warning("VEE_RISK_INVALID_OR_UNAVAILABLE")
    except Exception:  # noqa: BLE001 - final isolation boundary after the response
        # Never propagate a database or scoring failure to V2 or log credentials.
        log.warning("VEE_RISK_FAILED")
        missed("FAILED")


def current_report(c, token, test, request_id):
    """Internal only. Historical rows cannot be reused after withdrawal or expiry."""
    if not enabled():
        return []
    items = _current(c, token, test, request_id)
    if not items:
        return []
    saved = rows(
        c,
        """SELECT snapshot,result FROM vee_risk_shadow
        WHERE request_id=:r AND evidence_revision=:revision AND policy=:policy
        ORDER BY action_ref,operation""",
        r=request_id,
        revision=items[0].evidence_revision,
        policy=risk.POLICY,
    )
    expected = [json.loads(json.dumps(asdict(item))) for item in items]
    if (
        not enabled()
        or len(saved) != len(expected)
        or any(row.snapshot not in expected for row in saved)
    ):
        return []
    return saved
