import base64
import hmac
import json
from datetime import datetime
from uuid import UUID

from ..storage.db import rows
from ..storage.transactions import Problem, mac, now


def history(c, a, limit=20, cursor=None):
    if a.realm != "USER" or "user" not in a.roles:
        raise Problem(403, "USER_REQUIRED")
    if not 1 <= limit <= 100:
        raise Problem(422, "LIMIT")
    stamp = now()
    before = ""
    params = {"org": a.org, "uid": a.id, "lim": limit + 1}
    scope = [str(a.org), str(a.id), limit]
    if cursor:
        try:
            payload, signature = json.loads(base64.urlsafe_b64decode(cursor))
            if not hmac.compare_digest(mac([scope, payload], a.test).hex(), signature):
                raise ValueError()
            stamp = datetime.fromisoformat(payload[0])
            if (now() - stamp).total_seconds() > 600:
                raise ValueError()
            params.update(last=datetime.fromisoformat(payload[1]), rid=UUID(payload[2]))
            before = " AND (r.created_at,r.request_id)<(:last,:rid)"
        except (ValueError, IndexError, TypeError):
            raise Problem(400, "CURSOR") from None
    items = rows(
        c,
        """SELECT r.request_id,r.created_at,r.state,p.release_id,t.mode,v.session_id
      FROM analysis_requests r JOIN ku_pins p USING(request_id)
      LEFT JOIN p1_assessments t USING(request_id)
      LEFT JOIN verification_sessions v USING(request_id)
      WHERE r.org_id=:org AND r.owner_id=:uid AND r.deleted_at IS NULL AND r.expires_at>now()
      AND r.created_at<=:stamp"""
        + before
        + " ORDER BY r.created_at DESC,r.request_id DESC LIMIT :lim",
        stamp=stamp,
        **params,
    )
    out = {"items": [{k: v for k, v in row.items() if v is not None} for row in items[:limit]]}
    if len(items) > limit:
        last = items[limit - 1]
        value = [stamp.isoformat(), last.created_at.isoformat(), str(last.request_id)]
        out["next_cursor"] = base64.urlsafe_b64encode(
            json.dumps([value, mac([scope, value], a.test).hex()]).encode()
        ).decode()
    return out
