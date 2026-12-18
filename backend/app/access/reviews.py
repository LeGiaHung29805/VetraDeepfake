"""Assignment storage for access checks. Review HTTP workflows belong to backend/007."""

from ..storage.db import execute, one
from ..storage.transactions import Intent, Problem, emit
from .scope import staff


def transition(c, a, rid, expected, key, *, outcome=None, reason=None):
    staff(c, a, "case_reviewer")
    ref = one(
        c,
        """SELECT r.request_id FROM analysis_requests r JOIN case_reviews cr USING(request_id)
       WHERE cr.review_id=:id AND r.org_id=:org AND r.deleted_at IS NULL AND r.expires_at>now()
       FOR UPDATE OF r""",
        id=rid,
        org=a.org,
    )
    if not ref:
        raise Problem(404, "NOT_FOUND")
    r = ref.request_id
    cmd = "resolve" if outcome else "claim"
    intent = Intent(c, a, "POST", f"reviews/{rid}/{cmd}", key, [expected, outcome, reason])
    current = one(
        c,
        """SELECT cr.* FROM case_reviews cr JOIN verification_sessions s USING(request_id)
       WHERE cr.request_id=:r AND cr.review_id=:id AND cr.revision=s.current_revision
       AND s.state='COMPLETED' AND s.expires_at>now()
       AND EXISTS(SELECT FROM consent_scopes cs WHERE cs.request_id=:r AND cs.enabled AND
           (cs.scope='chat' OR (cs.scope='media' AND EXISTS(
             SELECT FROM media_assets WHERE request_id=:r AND expires_at>now() AND purge_state='LIVE'))))
       FOR UPDATE OF cr""",
        r=r,
        id=rid,
    )
    if not current or (current.reviewer_id and current.reviewer_id != a.id):
        raise Problem(404, "NOT_FOUND")
    if intent.old:
        return intent.old.result_version
    if current.version != expected or current.state != ("ASSIGNED" if outcome else "PENDING"):
        raise Problem(409, "REVIEW_CONFLICT")
    if outcome:
        execute(
            c,
            "INSERT INTO review_outcomes(review_id,outcome,reason) VALUES(:id,:outcome,:reason)",
            id=rid,
            outcome=outcome,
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
            uid=a.id,
            id=rid,
        )
        emit(c, r, "REVIEW_ASSIGNED", rid)
    intent.save(cmd, rid, expected + 1, r)
    return expected + 1
