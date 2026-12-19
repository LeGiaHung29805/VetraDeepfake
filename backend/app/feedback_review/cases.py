"""Revision-bound human review. All commands share the R -> S -> consent -> review lock order.

Only structured, confirmed chat is available in this deployment. A future media
adapter must prove that live assets can actually be served before enabling them.
"""

from ..access import consent
from ..access.review_sources import SOURCES, confirmed_rows
from ..access.scope import owner, staff
from ..knowledge_releases.service import question as question_text
from ..storage.db import execute, one, rows
from ..storage.transactions import Intent, Problem, emit, now
from ..verification.vocabulary import QUESTIONS

OUTCOMES = {"AGREE", "FLAG_ERROR", "INSUFFICIENT"}
REASONS = {"VERIFY_SOURCE", "MISSING_SIGNAL", "WRONG_CONTEXT", "SECRET_REQUEST", "PAYMENT_REQUEST"}


def confirmed(c, r, revision):
    return [
        {
            "question_id": f.question_id,
            "question": (question_text(c, r, f.fact_code) or f.fact_code)
            if f.question_bank_version.startswith(("manual-v1:", "workflow-v1:"))
            else f.prompt
            or (
                QUESTIONS.get(f.fact_code, f.fact_code)
                if f.question_bank_version == "default-v1"
                else f.fact_code
            ),
            "fact_code": f.fact_code,
            "value": f.value,
        }
        for f in confirmed_rows(c, r, revision)
    ]


def locked_session(c, r):
    s = one(
        c,
        """SELECT s.*,p.question_bank_version FROM verification_sessions s
        JOIN ku_pins p USING(request_id) WHERE request_id=:r FOR UPDATE OF s""",
        r=r,
    )
    consent.head(c, r)
    return s


def reconcile(c, r, s, sources=SOURCES):
    """Materialize invalidation during authorized reads/maintenance as well as writes."""
    active = rows(
        c,
        "SELECT * FROM case_reviews WHERE request_id=:r AND state IN ('PENDING','ASSIGNED') FOR UPDATE",
        r=r,
    )
    if not active:
        return
    reason = None
    if not s or s.expires_at <= now() or s.state == "EXPIRED":
        reason = "EXPIRED"
    elif s.state != "COMPLETED" or any(x.revision != s.current_revision for x in active):
        reason = "REOPEN"
    elif not any(sources.available(c, r, s.current_revision).values()):
        reason = "SOURCE_UNAVAILABLE"
    elif any(
        x.reviewer_id
        and not one(
            c,
            """SELECT 1 FROM principals p JOIN role_grants g USING(principal_id,org_id)
        JOIN analysis_requests r USING(org_id) WHERE r.request_id=:r AND p.principal_id=:uid
        AND p.status='ACTIVE' AND p.realm='STAFF' AND g.role='case_reviewer'
        AND g.valid_from<=clock_timestamp() AND g.revoked_at IS NULL""",
            r=r,
            uid=x.reviewer_id,
        )
        for x in active
    ):
        reason = "REVIEWER_REVOKED"
    if reason:
        consent.cancel(c, r, reason)


def view(c, rid):
    x = one(
        c,
        """SELECT cr.*,o.outcome,o.reason,o.resolved_at FROM case_reviews cr
        LEFT JOIN review_outcomes o USING(review_id) WHERE cr.review_id=:id""",
        id=rid,
    )
    return {
        "review_id": x.review_id,
        "revision": x.revision,
        "state": x.state,
        "version": x.version,
        "created_at": x.created_at,
        "closed_at": x.closed_at,
        "cancel_reason": x.cancel_reason,
        "outcome": {"outcome": x.outcome, "reason": x.reason, "resolved_at": x.resolved_at}
        if x.outcome
        else None,
    }


def owner_history(c, a, r, sources=SOURCES):
    owner(c, a, r)
    s = locked_session(c, r)
    reconcile(c, r, s, sources)
    available = (
        sources.available(c, r, s.current_revision) if s else {"chat": False, "media": False}
    )
    reason = "READY"
    if not s or s.state != "COMPLETED" or s.expires_at <= now():
        reason = "NOT_FINALIZED"
    elif not any(available.values()):
        reason = "NO_VIEWABLE_SOURCE"
    elif one(
        c,
        "SELECT 1 FROM case_reviews WHERE request_id=:r AND revision=:v AND state<>'CANCELLED'",
        r=r,
        v=s.current_revision,
    ):
        reason = "ALREADY_REQUESTED"
    items = rows(
        c,
        """SELECT review_id FROM case_reviews WHERE request_id=:r
        ORDER BY created_at DESC,review_id DESC LIMIT 101""",
        r=r,
    )
    return {
        "items": [view(c, x.review_id) for x in items[:100]],
        "truncated": len(items) > 100,
        "revision": s.current_revision if s else None,
        "session_version": s.version if s else None,
        "eligibility": {"can_request": reason == "READY", "reason": reason, "sources": available},
    }


def create(c, a, r, revision, expected, key, sources=SOURCES):
    owner(c, a, r)
    s = locked_session(c, r)
    intent = Intent(c, a, "POST", f"{r}/reviews", key, [revision, expected])
    if intent.old:
        return view(c, intent.old.result_id)
    if not s or s.state != "COMPLETED" or s.expires_at <= now():
        raise Problem(409, "NOT_FINALIZED")
    if s.version != expected or s.current_revision != revision:
        raise Problem(409, "SESSION_CONFLICT", s.version)
    if not any(sources.available(c, r, revision).values()):
        raise Problem(409, "NO_VIEWABLE_SOURCE")
    if one(
        c,
        "SELECT 1 FROM case_reviews WHERE request_id=:r AND revision=:v AND state<>'CANCELLED'",
        r=r,
        v=revision,
    ):
        raise Problem(409, "REVIEW_EXISTS")
    rid = execute(
        c,
        "INSERT INTO case_reviews(request_id,revision,state) VALUES(:r,:v,'PENDING') RETURNING review_id",
        r=r,
        v=revision,
    ).scalar_one()
    emit(c, r, "REVIEW_REQUESTED", rid)
    intent.save("REVIEW", rid, 0, r)
    return view(c, rid)


def cancel(c, a, r, rid, expected, key):
    owner(c, a, r)
    locked_session(c, r)
    review = one(
        c,
        "SELECT * FROM case_reviews WHERE request_id=:r AND review_id=:id FOR UPDATE",
        r=r,
        id=rid,
    )
    if not review:
        raise Problem(404, "NOT_FOUND")
    intent = Intent(c, a, "DELETE", f"{r}/reviews/{rid}", key, expected)
    if intent.old:
        return view(c, rid)
    if review.version != expected or review.state not in ("PENDING", "ASSIGNED"):
        raise Problem(409, "REVIEW_CONFLICT", review.version)
    execute(
        c,
        """UPDATE case_reviews SET state='CANCELLED',closed_at=now(),cancel_reason='OWNER_CANCELLED',
        version=version+1 WHERE review_id=:id""",
        id=rid,
    )
    emit(c, r, "REVIEW_CANCELLED", rid)
    intent.save("CANCELLED", rid, expected + 1, r)
    return view(c, rid)


def target(c, a, rid):
    staff(c, a, "case_reviewer")
    ref = one(
        c,
        """SELECT r.request_id FROM analysis_requests r JOIN case_reviews cr USING(request_id)
        WHERE cr.review_id=:id AND r.org_id=:o AND r.deleted_at IS NULL AND r.expires_at>clock_timestamp()
        FOR UPDATE OF r""",
        id=rid,
        o=a.org,
    )
    if not ref:
        raise Problem(404, "NOT_FOUND")
    s = locked_session(c, ref.request_id)
    x = one(c, "SELECT * FROM case_reviews WHERE review_id=:id FOR UPDATE", id=rid)
    # A role may have been revoked while waiting for the case lock.
    staff(c, a, "case_reviewer")
    if x.reviewer_id and x.reviewer_id != a.id:
        raise Problem(404, "NOT_FOUND")
    return ref.request_id, s, x


def transition(c, a, rid, expected, key, *, outcome=None, reason=None, sources=SOURCES):
    r, s, x = target(c, a, rid)
    if not s or s.state != "COMPLETED" or s.current_revision != x.revision or s.expires_at <= now():
        raise Problem(404, "NOT_FOUND")
    if not any(sources.available(c, r, x.revision).values()):
        raise Problem(404, "NOT_FOUND")
    op = "resolve" if outcome is not None else "claim"
    if outcome is not None and (outcome not in OUTCOMES or reason not in REASONS):
        raise Problem(422, "INVALID_OUTCOME")
    intent = Intent(c, a, "POST", f"reviews/{rid}/{op}", key, [expected, outcome, reason])
    if intent.old and x.state != "CANCELLED":
        return view(c, rid)
    if x.version != expected or x.state != ("ASSIGNED" if outcome else "PENDING"):
        raise Problem(409, "REVIEW_CONFLICT", x.version)
    if outcome:
        execute(
            c,
            "INSERT INTO review_outcomes(review_id,outcome,reason) VALUES(:id,:o,:reason)",
            id=rid,
            o=outcome,
            reason=reason,
        )
        execute(
            c,
            "UPDATE case_reviews SET state='CLOSED',closed_at=now(),version=version+1 WHERE review_id=:id",
            id=rid,
        )
        emit(c, r, "REVIEW_CLOSED", rid)
    else:
        execute(
            c,
            "UPDATE case_reviews SET state='ASSIGNED',reviewer_id=:uid,version=version+1 WHERE review_id=:id",
            id=rid,
            uid=a.id,
        )
        emit(c, r, "REVIEW_ASSIGNED", rid)
    intent.save(op, rid, expected + 1, r)
    return view(c, rid)


def conversation(c, a, rid, sources=SOURCES):
    r, s, x = target(c, a, rid)
    if (
        not s
        or s.state != "COMPLETED"
        or s.current_revision != x.revision
        or s.expires_at <= now()
        or x.state != "ASSIGNED"
        or x.reviewer_id != a.id
    ):
        raise Problem(404, "NOT_FOUND")
    if not sources.available(c, r, x.revision)["chat"]:
        raise Problem(404, "NOT_FOUND")
    return {
        "review_id": rid,
        "revision": x.revision,
        "version": x.version,
        "items": confirmed(c, r, x.revision),
        "question_bank_version": s.question_bank_version,
    }


def queue(c, a, limit, sources=SOURCES):
    staff(c, a, "case_reviewer")
    candidates = rows(
        c,
        """SELECT cr.review_id,cr.request_id FROM case_reviews cr JOIN analysis_requests r USING(request_id)
        WHERE r.org_id=:o AND r.deleted_at IS NULL AND r.expires_at>clock_timestamp()
        AND (cr.state='PENDING' OR (cr.state='ASSIGNED' AND cr.reviewer_id=:a))
        ORDER BY cr.created_at,cr.review_id LIMIT :lim""",
        o=a.org,
        a=a.id,
        lim=limit + 1,
    )
    # Lock multiple cases in a stable order, also used by the retention sweep.
    for r in sorted({x.request_id for x in candidates}):
        execute(c, "SELECT request_id FROM analysis_requests WHERE request_id=:r FOR UPDATE", r=r)
        reconcile(c, r, locked_session(c, r), sources)
    result = []
    for x in candidates[:limit]:
        current = one(
            c, "SELECT state,reviewer_id FROM case_reviews WHERE review_id=:id", id=x.review_id
        )
        if current.state != "PENDING" and not (
            current.state == "ASSIGNED" and current.reviewer_id == a.id
        ):
            continue
        item = view(c, x.review_id)
        if item["state"] in ("PENDING", "ASSIGNED"):
            result.append(
                {k: item[k] for k in ("review_id", "revision", "state", "version", "created_at")}
            )
    return {"items": result, "truncated": len(candidates) > limit}
