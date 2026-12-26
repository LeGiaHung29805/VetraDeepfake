"""Per-case EXPLAIN lifecycle for the bounded local payment fixture."""

from datetime import timedelta
from time import perf_counter_ns

from ..content_events.fixtures import scenario
from ..storage.db import execute, one
from ..storage.transactions import now
from .explain_response import PHRASES

PROFILE = "EXPLAIN_PAY_V1"
SOURCE = "PAY_01_V1"
TOTAL = timedelta(seconds=3)
ADAPTER = timedelta(seconds=2.5)


def ready(c):
    return bool(one(c, "SELECT to_regclass('vee_explain_attempts') AS relation").relation)


def payment_fixture(c, case):
    return (
        case.synthetic
        and scenario(case.source_sha256) == "01"
        and one(
            c,
            """SELECT 1 FROM ku_pins
            WHERE request_id=:r AND environment='fixture' AND locale='vi'""",
            r=case.request_id,
        )
        is not None
    )


def prefix(case):
    return f"vee-explain:{case.org_id}:"


def lookup(c, case, state):
    # EXPLAIN_PAY_V1 is the approved, pinned empty KB for this fixture.
    if state.explain_profile != PROFILE or not payment_fixture(c, case):
        return "UNAVAILABLE"
    execute(c, "SELECT pg_advisory_xact_lock_shared(hashtextextended(:k,0))", k=prefix(case))
    withdrawn = one(
        c,
        """SELECT 1 FROM ku_revocations WHERE target_kind='SOURCE'
        AND target_id=:fixture AND effective_at<=clock_timestamp() LIMIT 1""",
        fixture=prefix(case) + SOURCE,
    )
    return "REVOKED" if withdrawn else "MISS"


def _eligibility(state, bundle):
    if state.stopped or state.open_issue:
        return None, "USER_STOP" if state.stopped else "OPEN_QUESTION"
    hit = state.result(bundle)[0]
    if hit.action != "VERIFY" or hit.rule != "R06":
        return None, "PAUSE" if hit.action == "PAUSE" else "NOT_VERIFY"
    scope = next(s for s in state.project(bundle) if s.action_ref == hit.action_ref)
    if "PAY" not in scope.direct or "CONFLICT" in scope.signals or scope.quoted:
        return None, "CONFLICT" if "CONFLICT" in scope.signals else "NEEDS_EVIDENCE"
    issue = next(
        (
            answer.issue.number
            for answer in state.answers
            if answer.issue.action_ref == hit.action_ref
            and answer.issue.question_id == "Q10"
            and answer.codes == ("CONFIRMED",)
        ),
        None,
    )
    return issue, "ELIGIBLE" if issue is not None else "NEEDS_EVIDENCE"


def evidence_issue(state, bundle):
    return _eligibility(state, bundle)[0]


def attempt(c, case):
    return one(c, "SELECT * FROM vee_explain_attempts WHERE request_id=:r", r=case.request_id)


def can_reserve(c, case, state, bundle, enabled):
    from .step_context import note

    if not enabled or state.explain_profile != PROFILE or state.finalized:
        return False
    issue, reason = _eligibility(state, bundle)
    if issue is None:
        note("EXPLAIN", reason, "SKIPPED", mode="SIMULATION")
        return False
    if not ready(c):
        note("EXPLAIN", "UNAVAILABLE", "SKIPPED", mode="SIMULATION")
        return False
    started = perf_counter_ns()
    result = lookup(c, case, state)
    note(
        "KNOWLEDGE",
        "NO_CARD" if result == "MISS" else "QUESTION_ONLY" if result == "HINT" else result,
        "OK" if result == "MISS" else "ERROR" if result == "ERROR" else "SKIPPED",
        ms=(perf_counter_ns() - started) // 1_000_000,
        purpose="EXPLAIN_GATE",
        lookup=result,
        release="EXPLAIN_PAY_V1",
    )
    if result != "MISS":
        note("EXPLAIN", "INELIGIBLE", "SKIPPED", mode="SIMULATION", lookup=result)
        return False
    if one(
        c,
        """SELECT 1 FROM vee_session_versions WHERE request_id=:r
            AND state->>'finalized'='true' LIMIT 1""",
        r=case.request_id,
    ):
        note("EXPLAIN", "ALREADY_FINALIZED", "SKIPPED", mode="SIMULATION")
        return False
    if attempt(c, case):
        note("EXPLAIN", "ALREADY_RESERVED", "SKIPPED", mode="SIMULATION")
        return False
    return True


def reserve(c, case, state, issue, scenario, *, fixture=PROFILE):
    at = now()
    return (
        execute(
            c,
            """INSERT INTO vee_explain_attempts
          (request_id,version,fixture,scenario,status,source_issue,reserved_at,expires_at)
        VALUES(:r,:v,:fixture,:scenario,'RESERVED',:issue,:at,:deadline)
        ON CONFLICT(request_id) DO NOTHING RETURNING request_id""",
            r=case.request_id,
            v=state.version,
            fixture=fixture,
            scenario=scenario,
            issue=issue,
            at=at,
            deadline=at + TOTAL,
        ).scalar_one_or_none()
        is not None
    )


def _stale(c, case, state, bundle, row):
    if row.version != state.version or not state.finalized:
        return "STALE_REVISION"
    # A new PAUSE invalidates the explanation without waiting on the KB lock.
    if state.explain_profile != row.fixture or evidence_issue(state, bundle) != row.source_issue:
        return "STALE_REVISION"
    result = lookup(c, case, state)
    if result != "MISS":
        return "SOURCE_REVOKED" if result == "REVOKED" else "STALE_REVISION"
    return None


def _deadline(row):
    if row.dispatched_at is None:
        return row.expires_at
    return min(row.expires_at, row.dispatched_at + ADAPTER)


def _fallback(c, case, row, reason):
    # A withdrawal overwrites completed_at. Preserve only the prior acceptance
    # timestamp, never the answer, under the same case lifecycle.
    if row.status == "ACCEPTED":
        from ..monitoring.vee_steps import preserve_acceptance

        preserve_acceptance(c, case.request_id, row)
    execute(
        c,
        """UPDATE vee_explain_attempts
        SET status='FALLBACK', variants=NULL, reason=:reason, completed_at=clock_timestamp()
        WHERE request_id=:r AND status=:status""",
        r=case.request_id,
        reason=reason,
        status=row.status,
    )


def claim(c, case, state, bundle):
    row = attempt(c, case)
    if not row or row.status != "RESERVED":
        return None
    reason = _stale(c, case, state, bundle, row)
    if reason or now() >= _deadline(row):
        _fallback(c, case, row, reason or "TIMEOUT")
        return None
    return (
        execute(
            c,
            """UPDATE vee_explain_attempts SET status='DISPATCHED',dispatched_at=clock_timestamp()
        WHERE request_id=:r AND status='RESERVED' RETURNING *""",
            r=case.request_id,
        )
        .mappings()
        .one_or_none()
    )


def remaining(row):
    return max(0.0, (_deadline(row) - now()).total_seconds())


def finish(c, case, state, bundle, variants, failure):
    row = attempt(c, case)
    if not row or row.status != "DISPATCHED":
        return
    reason = _stale(c, case, state, bundle, row) or (
        "TIMEOUT" if now() >= _deadline(row) else failure
    )
    if reason:
        _fallback(c, case, row, reason)
        return
    execute(
        c,
        """UPDATE vee_explain_attempts SET status='ACCEPTED',variants=CAST(:variants AS text[]),
        completed_at=clock_timestamp() WHERE request_id=:r AND status='DISPATCHED'""",
        r=case.request_id,
        variants=variants,
    )


def project(c, case, state, bundle, enabled):
    if state.explain_profile != PROFILE or not ready(c):
        return None
    row = attempt(c, case)
    if not enabled:
        if row and row.status != "FALLBACK":
            _fallback(c, case, row, "DISABLED")
        return None
    if not row:
        return {"status": "AVAILABLE"} if can_reserve(c, case, state, bundle, enabled) else None
    reason = _stale(c, case, state, bundle, row) or row.reason
    if not reason and row.status in {"RESERVED", "DISPATCHED"} and now() >= _deadline(row):
        reason = "TIMEOUT"
    if reason:
        if row.status != "FALLBACK":
            _fallback(c, case, row, reason)
        return {"status": "FALLBACK", "reason": reason}
    if row.status != "ACCEPTED":
        return {"status": "PENDING"}
    if row.used_at is None:
        execute(
            c,
            """UPDATE vee_explain_attempts SET used_at=clock_timestamp()
            WHERE request_id=:r AND status='ACCEPTED' AND used_at IS NULL""",
            r=case.request_id,
        )
    return {"status": "READY", "sentences": [PHRASES[code] for code in row.variants]}


def withdraw(c, case):
    """An owner may withdraw the use of this case's simulated EXPLAIN evidence."""
    row = attempt(c, case)
    if row and row.status != "FALLBACK":
        _fallback(c, case, row, "SOURCE_REVOKED")
