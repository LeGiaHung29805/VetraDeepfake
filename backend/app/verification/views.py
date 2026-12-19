"""Owner projections. Snapshots are immutable and never re-run the policy."""

import hmac

from ..access.scope import owner
from ..analysis.service import assessment as technical
from ..content_events.fixtures import observations_for
from ..content_events.rules import classify
from ..decision_policy.rules import ADVICE
from ..evidence.timeline import VERSION, segments_for
from ..storage.db import one, rows
from ..storage.transactions import Problem, mac, now
from .presentation import result_state


def preview(c, r):
    """Expose source-backed alerts before start, without creating a session or a decision."""
    stored = rows(
        c,
        """SELECT e.*,t.evidence_id FROM content_events e
        LEFT JOIN event_evidence t USING(request_id,event_id)
        WHERE request_id=:r ORDER BY e.start_ms,e.event_id""",
        r=r,
    )
    if stored:
        segments = segments_for(c, r)
        return [event_view(e, segments) for e in stored]
    return [
        {
            "id": segment.evidence_id,
            "source": segment.source,
            "label": code,
            "polarity": polarity,
            "start_ms": segment.start_ms,
            "end_ms": segment.end_ms,
            "quality": ["ILLUSTRATIVE"]
            + ([] if segment.extractor_version == VERSION else ["NO_SEGMENT"]),
        }
        for segment in observations_for(c, r)
        for code, polarity in classify(segment.label, segment.source)
        if code == "AUTH"
    ]


def event_view(e, segments):
    linked = any(
        e.evidence_id == s.evidence_id
        and e.source == s.source
        and e.start_ms == s.start_ms
        and e.end_ms == s.end_ms
        and e.extractor_version == s.extractor_version
        for s in segments
    )
    return {
        "id": e.evidence_id or e.event_id,
        "source": e.source,
        "label": e.label,
        "polarity": e.polarity,
        "start_ms": e.start_ms,
        "end_ms": e.end_ms,
        "quality": ["ILLUSTRATIVE"] + ([] if linked else ["NO_SEGMENT"]),
    }


def assessment(c, a, r, revision=None):
    out = technical(c, a, r)
    if revision is not None:
        out.pop("knowledge_update_available", None)
    d = one(
        c,
        """SELECT d.*,f.include_explanation,s.expires_at,s.state FROM decision_snapshots d
        JOIN verification_sessions s USING(request_id)
        LEFT JOIN finalizations f USING(request_id,revision)
        WHERE d.request_id=:r AND d.revision=coalesce(:v,s.current_revision)""",
        r=r,
        v=revision,
    )
    if not d and revision is None and out["simulated"] and out["state"] == "COMPLETED":
        events = preview(c, r)
        if events:
            out["events"] = events
    if not d or d.state == "EXPIRED" or d.expires_at <= now():
        return out
    out["decision"] = {
        "revision": d.revision,
        "action": d.action,
        "reasons": d.reason_codes,
        "policy": d.policy_version,
    }
    if d.include_explanation is not None:
        out["vee_result_state"] = result_state(d.action)
    out["facts"] = [
        {
            "id": f.fact_id,
            "source": "SELF_REPORT",
            "label": f.fact_code,
            "confirmed": True,
            "value": f.value,
        }
        for f in rows(
            c,
            """SELECT fact_id,fact_code,value FROM decision_facts JOIN fact_versions USING(request_id,fact_id)
        WHERE request_id=:r AND revision=:v ORDER BY fact_code""",
            r=r,
            v=d.revision,
        )
    ]
    segments = segments_for(c, r)
    out["events"] = [
        event_view(e, segments)
        for e in rows(
            c,
            """SELECT e.*,t.evidence_id FROM decision_events JOIN content_events e USING(request_id,event_id)
        LEFT JOIN event_evidence t USING(request_id,event_id) WHERE request_id=:r AND revision=:v ORDER BY e.start_ms,e.event_id""",
            r=r,
            v=d.revision,
        )
    ]
    if d.include_explanation:
        message = ADVICE[d.action]
        from ..knowledge_releases.service import snapshot_card

        card = snapshot_card(c, r, d.revision)
        if card:
            message += " " + card.text
        if "DUBBED" in d.reason_codes:
            message += (
                " Lồng tiếng có thể gây lệch hình và tiếng. Chưa thể kết luận từ độ lệch này."
            )
        out["explanation"] = {"provider": "template", "llm_calls": 0, "text_vi": message}
    return out


def revisions(c, a, r, limit, cursor):
    owner(c, a, r, write=False)

    def sign(n):
        return mac(["revision", a.id, r, limit, n], a.test).hex()

    before = 2**63 - 1
    if cursor:
        try:
            n, signature = cursor.split(".")
            before = int(n)
            if not 0 < before < 2**63 or not hmac.compare_digest(sign(before), signature):
                raise ValueError
        except (ValueError, TypeError):
            raise Problem(400, "CURSOR") from None
    records = rows(
        c,
        """SELECT d.revision,d.parent_revision,d.action,d.reason_codes,d.policy_version,p.release_id,f.finalized_at,
    ARRAY(SELECT evidence_id FROM decision_evidence WHERE request_id=d.request_id AND revision=d.revision ORDER BY evidence_id) evidence_ids,
    ARRAY(SELECT DISTINCT fact_code FROM fact_versions WHERE request_id=d.request_id
      AND (effective_from=d.session_version OR effective_until=d.session_version) ORDER BY fact_code) changed_fact_codes,
    CASE WHEN s.expires_at<=now() OR s.state='EXPIRED' THEN 'EXPIRED' ELSE 'AVAILABLE' END availability
    FROM decision_snapshots d JOIN ku_pins p USING(request_id) JOIN verification_sessions s USING(request_id)
    LEFT JOIN finalizations f USING(request_id,revision)
    WHERE d.request_id=:r AND d.revision<:before ORDER BY d.revision DESC LIMIT :lim""",
        r=r,
        before=before,
        lim=limit + 1,
    )
    items = []
    for row in records[:limit]:
        item = {k: v for k, v in row.items() if v is not None}
        if row.availability == "EXPIRED":
            item.update(reason_codes=[], changed_fact_codes=[], evidence_ids=[])
        items.append(item)
    result = {"items": items}
    if len(records) > limit:
        n = records[limit - 1].revision
        result["next_cursor"] = f"{n}.{sign(n)}"
    return result
