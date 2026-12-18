from uuid import uuid4

from ..storage.db import execute, one, rows
from ..storage.transactions import Intent, Problem, emit
from .scope import owner, staff

SCOPES = ("media", "chat", "training", "share_codes")
NOTICE = "notice-v1"


def head(c, r):
    execute(c, "INSERT INTO consent_heads(request_id) VALUES(:r) ON CONFLICT DO NOTHING", r=r)
    return one(c, "SELECT * FROM consent_heads WHERE request_id=:r FOR UPDATE", r=r).version


def read(c, a, r):
    owner(c, a, r, write=False)
    return projection(c, r)


def projection(c, r):
    version = execute(c, "SELECT version FROM consent_heads WHERE request_id=:r", r=r).scalar() or 0
    values = dict.fromkeys(SCOPES, False)
    values.update(
        {
            s.scope: s.enabled
            for s in rows(c, "SELECT scope,enabled FROM consent_scopes WHERE request_id=:r", r=r)
        }
    )
    history = rows(
        c,
        """SELECT receipt_id,scope,enabled,version,notice_version,changed_at FROM consent_receipts
        WHERE request_id=:r ORDER BY version DESC LIMIT 50""",
        r=r,
    )
    return {
        "version": version,
        "scopes": values,
        "history": [dict(x) for x in history],
        "notice_version": NOTICE,
    }


def cancel(c, r, reason):
    for row in rows(
        c,
        """UPDATE case_reviews SET state='CANCELLED',version=version+1,cancel_reason=:reason,closed_at=now()
        WHERE request_id=:r AND state IN ('ASSIGNED','PENDING') RETURNING review_id""",
        r=r,
        reason=reason,
    ):
        emit(c, r, "REVIEW_CANCELLED", row.review_id)


def withdraw(c, r):
    group = one(
        c,
        "DELETE FROM topic_contributions WHERE request_id=:r RETURNING topic_code,evidence_group,dictionary_version",
        r=r,
    )
    if group:
        execute(
            c,
            """UPDATE kb_candidates SET count=count-1 WHERE topic_code=:topic_code AND evidence_group=:evidence_group
        AND dictionary_version=:dictionary_version AND count>0""",
            **group,
        )


def change(c, a, r, scope, enabled, expected, notice, *, intent_id=None):
    version = head(c, r)
    if expected != version:
        raise Problem(409, "CONSENT_CONFLICT", version)
    if scope not in SCOPES or notice != NOTICE:
        raise Problem(422, "INVALID_NOTICE_OR_SCOPE")
    old = one(c, "SELECT * FROM consent_scopes WHERE request_id=:r AND scope=:s", r=r, s=scope)
    if (old.enabled if old else False) == enabled:
        return {
            "version": version,
            "enabled": enabled,
            "receipt_id": old.last_receipt_id if old else None,
        }
    version += 1
    receipt = execute(
        c,
        """INSERT INTO consent_receipts(request_id,version,scope,enabled,notice_version,actor_id,operation_id)
     VALUES(:r,:v,:s,:b,:n,:a,:op) RETURNING receipt_id""",
        r=r,
        v=version,
        s=scope,
        b=enabled,
        n=notice,
        a=a.id,
        op=intent_id or uuid4(),
    ).scalar_one()
    execute(c, "UPDATE consent_heads SET version=:v WHERE request_id=:r", v=version, r=r)
    execute(
        c,
        """INSERT INTO consent_scopes VALUES(:r,:s,:b,:id) ON CONFLICT(request_id,scope)
     DO UPDATE SET enabled=excluded.enabled,last_receipt_id=excluded.last_receipt_id""",
        r=r,
        s=scope,
        b=enabled,
        id=receipt,
    )
    if (
        not enabled
        and scope in ("media", "chat")
        and not one(
            c,
            """SELECT 1 FROM consent_scopes WHERE request_id=:r
       AND enabled AND (scope='chat' OR (scope='media' AND EXISTS(
       SELECT 1 FROM media_assets WHERE request_id=:r AND expires_at>now() AND purge_state='LIVE'))) LIMIT 1""",
            r=r,
        )
    ):
        cancel(c, r, "CONSENT_REVOKED")
    if scope == "share_codes" and not enabled:
        withdraw(c, r)
    emit(c, r, "CONSENT_CHANGED", receipt)
    return {"version": version, "enabled": enabled, "receipt_id": receipt}


def put(c, a, r, scope, enabled, expected, notice, key):
    owner(c, a, r)
    intent = Intent(c, a, "PUT", f"{r}/consents/{scope}", key, [enabled, expected, notice])
    if intent.old:
        # A replay is a receipt for an old command, never a new grant.
        return {
            "version": intent.old.result_version,
            "enabled": enabled,
            "receipt_id": None if intent.old.response_kind == "UNCHANGED" else intent.old.result_id,
        }
    out = change(c, a, r, scope, enabled, expected, notice)
    intent.save(
        "CONSENT" if out["receipt_id"] else "UNCHANGED", out["receipt_id"] or r, out["version"], r
    )
    return out


def contribute(c, r, revision, topic):
    row = one(
        c,
        """SELECT s.last_receipt_id,h.version,p.release_id FROM consent_scopes s
      JOIN consent_heads h USING(request_id) JOIN ku_pins p USING(request_id)
      JOIN finalizations f USING(request_id) WHERE s.request_id=:r AND f.revision=:v AND f.share_codes
      AND s.scope='share_codes' AND s.enabled""",
        r=r,
        v=revision,
    )
    if not row or topic not in {"PAY", "AUTH", "APP", "RECOVER", "DUBBED"}:
        raise Problem(422, "INVALID_CONTRIBUTION")
    execute(
        c,
        """INSERT INTO topic_contributions VALUES(:r,:v,:receipt,:topic,'SELF_REPORT',:release,:cv,'v1')""",
        r=r,
        v=revision,
        receipt=row.last_receipt_id,
        topic=topic,
        release=row.release_id,
        cv=row.version,
    )
    execute(
        c,
        """INSERT INTO kb_candidates(topic_code,evidence_group,dictionary_version,count)
    VALUES(:topic,'SELF_REPORT','v1',1) ON CONFLICT(topic_code,evidence_group,dictionary_version)
    DO UPDATE SET count=kb_candidates.count+1""",
        topic=topic,
    )


def topics(c, a):
    staff(c, a, "editor")
    return rows(
        c,
        """SELECT t.topic_code,t.evidence_group,t.dictionary_version,count(distinct t.request_id) AS count
       FROM topic_contributions t JOIN analysis_requests r USING(request_id)
       JOIN consent_scopes s USING(request_id) JOIN verification_sessions v USING(request_id)
       WHERE r.org_id=:o AND r.deleted_at IS NULL AND r.expires_at>now() AND s.scope='share_codes'
       AND s.enabled AND s.last_receipt_id=t.receipt_id AND v.current_revision=t.revision AND v.state='COMPLETED'
       GROUP BY t.topic_code,t.evidence_group,t.dictionary_version""",
        o=a.org,
    )
