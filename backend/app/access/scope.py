from ..storage.db import one, rows
from ..storage.transactions import Problem, now


def owner(c, a, r, *, write=True, at=None):
    if a.realm != "USER" or "user" not in a.roles:
        raise Problem(403, "USER_REQUIRED")
    case = one(
        c,
        """SELECT * FROM analysis_requests WHERE request_id=:r AND org_id=:org
      AND EXISTS(SELECT FROM principals WHERE principal_id=:uid AND org_id=:org AND status='ACTIVE' AND realm='USER')
      AND owner_id=:uid AND deleted_at IS NULL AND expires_at>:at """
        + ("FOR UPDATE" if write else "FOR SHARE"),
        r=r,
        org=a.org,
        uid=a.id,
        at=at or now(),
    )
    if not case:
        raise Problem(404, "NOT_FOUND")
    return case


def staff(c, a, role):
    if (
        a.realm != "STAFF"
        or role not in a.roles
        or not one(
            c,
            """SELECT 1 FROM role_grants g JOIN principals p USING(principal_id,org_id)
    WHERE org_id=:o AND principal_id=:id AND role=:role AND valid_from<=now() AND revoked_at IS NULL
    AND p.realm='STAFF' AND p.status='ACTIVE'""",
            o=a.org,
            id=a.id,
            role=role,
        )
    ):
        raise Problem(403, "ROLE_REQUIRED")


def review_access(c, a, rid, scope, asset_id=None):
    """Authorize again for each range. Only internal callers see the opaque object key."""
    staff(c, a, "case_reviewer")
    if scope not in ("media", "chat"):
        raise Problem(403, "SCOPE")
    target = one(
        c,
        """SELECT r.request_id FROM analysis_requests r JOIN case_reviews cr USING(request_id)
        WHERE cr.review_id=:id AND r.org_id=:o AND r.deleted_at IS NULL AND r.expires_at>clock_timestamp()
        FOR SHARE OF r""",
        id=rid,
        o=a.org,
    )
    if not target:
        raise Problem(404, "NOT_FOUND")
    row = one(
        c,
        """SELECT cr.revision FROM case_reviews cr JOIN consent_scopes s USING(request_id)
        JOIN verification_sessions v USING(request_id)
        WHERE cr.review_id=:rid AND cr.request_id=:r AND cr.state='ASSIGNED' AND cr.reviewer_id=:uid
        AND cr.revision=v.current_revision AND v.state='COMPLETED' AND v.expires_at>clock_timestamp()
        AND s.scope=:scope AND s.enabled""",
        r=target.request_id,
        rid=rid,
        uid=a.id,
        scope=scope,
    )
    if not row:
        raise Problem(404, "NOT_FOUND")
    if scope == "media":
        item = one(
            c,
            """SELECT object_ref FROM media_assets WHERE request_id=:r AND asset_id=:asset
            AND expires_at>clock_timestamp() AND purge_state='LIVE'""",
            r=target.request_id,
            asset=asset_id,
        )
        if not item:
            raise Problem(404, "NOT_FOUND")
        return item.object_ref
    return [
        dict(f)
        for f in rows(
            c,
            """SELECT f.fact_code,f.value,t.question_id
        FROM decision_facts d JOIN fact_versions f USING(request_id,fact_id)
        JOIN verification_turns t USING(request_id,session_id,turn_id)
        WHERE request_id=:r AND revision=:v AND effective_until IS NULL ORDER BY effective_from""",
            r=target.request_id,
            v=row.revision,
        )
    ]


def operator_summary(c, a, r):
    staff(c, a, "operator")
    summary = one(
        c,
        """SELECT q.case_ref,q.synthetic,q.state,p.bundle_id,p.release_id,t.score,d.revision,d.action
       FROM analysis_requests q JOIN ku_pins p USING(request_id)
       LEFT JOIN p1_assessments t USING(request_id) LEFT JOIN verification_sessions s USING(request_id)
       LEFT JOIN decision_snapshots d ON d.request_id=q.request_id AND d.revision=s.current_revision
       WHERE q.request_id=:r AND q.org_id=:o AND q.expires_at>now() AND q.deleted_at IS NULL""",
        r=r,
        o=a.org,
    )
    if not summary:
        raise Problem(404, "NOT_FOUND")
    return dict(summary)
