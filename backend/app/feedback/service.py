from ..access.scope import owner
from ..evidence.timeline import segments_for
from ..storage.db import execute, one
from ..storage.transactions import Intent, Problem, emit


def submit(c, a, key, request_id, revision, target, reason, evidence_id=None):
    r = request_id
    case = owner(c, a, r)
    intent = Intent(c, a, "POST", "feedback", key, [r, revision, target, reason, evidence_id])
    if intent.old:
        return {"event_id": intent.old.result_id, "status": "RECEIVED"}
    if not one(
        c, "SELECT 1 FROM decision_snapshots WHERE request_id=:r AND revision=:v", r=r, v=revision
    ):
        raise Problem(422, "INVALID_REVISION")
    if target == "SEGMENT" and not evidence_id:
        raise Problem(422, "EVIDENCE_REQUIRED")
    if evidence_id and evidence_id not in {s.evidence_id for s in segments_for(c, r)}:
        raise Problem(422, "INVALID_EVIDENCE")
    event = execute(
        c,
        """INSERT INTO feedback_events(request_id,revision,target,reason,evidence_id,review_state,expires_at)
     VALUES(:r,:v,:target,:reason,:e,'PENDING',:expiry) RETURNING event_id""",
        r=r,
        v=revision,
        target=target,
        reason=reason,
        e=evidence_id,
        expiry=case.expires_at,
    ).scalar_one()
    intent.save("FEEDBACK", event, revision, r)
    emit(c, r, "FEEDBACK", event)
    return {"event_id": event, "status": "RECEIVED"}
