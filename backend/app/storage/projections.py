"""Read-only, role-scoped projections. Never return raw source documents or conversations."""

from ..access.scope import owner, staff
from .db import one, rows


def cards(c, a, r):
    owner(c, a, r, write=False)
    return rows(
        c,
        """SELECT k.card_id,k.version,k.reason_code
      FROM ku_pins p JOIN release_items ri USING(release_id)
      JOIN knowledge_base k USING(card_id,version)
      JOIN ku_documents d ON d.document_id=k.source_revision
      JOIN ku_sources s USING(source_id)
      WHERE p.request_id=:r AND k.locale=p.locale AND s.status='APPROVED'
      AND s.expires_at>clock_timestamp() AND k.expires_at>clock_timestamp() AND d.privacy_state='APPROVED'
      AND NOT EXISTS (SELECT FROM ku_revocations x WHERE x.effective_at<=clock_timestamp() AND
         ((x.target_kind='SOURCE' AND x.target_id=s.source_id) OR
          (x.target_kind='RELEASE' AND x.target_id=CAST(p.release_id AS text)) OR
          (x.target_kind='CARD' AND x.target_id=k.card_id)))""",
        r=r,
    )


def counters(c, a, *, synthetic):
    staff(c, a, "operator")
    return one(
        c,
        """WITH cases AS (
        SELECT request_id FROM analysis_requests
        WHERE org_id=:o AND synthetic=:syn AND deleted_at IS NULL AND expires_at>now()
    ), timeouts AS (
        SELECT l.request_ref FROM audit_and_orchestration_logs l
        JOIN cases cs ON cs.request_id=l.request_ref
        WHERE l.event_type='TIMEOUT' AND l.synthetic=:syn AND l.expires_at>now()
    ) SELECT (SELECT count(*) FROM cases) AS cases,
       (SELECT count(*) FROM finalizations JOIN cases USING(request_id)) AS finalizations,
       (SELECT count(*) FROM timeouts) AS timeout_events,
       (SELECT count(DISTINCT request_ref) FROM timeouts) AS affected_cases""",
        o=a.org,
        syn=synthetic,
    )
