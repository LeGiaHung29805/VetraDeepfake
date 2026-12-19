from ..access.scope import owner
from ..decision_policy.rules import direct_auth
from ..knowledge_releases.service import question as question_text
from ..storage.db import one, rows
from ..storage.transactions import Problem, now
from ..verification.presentation import context_state


def context(c, a, r, at=None, *, include_vee=False):
    at = at or now()
    owner(c, a, r, write=False, at=at)
    s = one(
        c,
        """SELECT v.*,coalesce(h.version,0) AS cv FROM verification_sessions v
        LEFT JOIN consent_heads h USING(request_id) WHERE request_id=:r""",
        r=r,
    )
    if not s:
        raise Problem(404, "NOT_FOUND")
    if s.state == "EXPIRED" or s.expires_at <= at:
        raise Problem(409, "SESSION_EXPIRED")
    out = {
        "request_id": str(r),
        "session_id": str(s.session_id),
        "version": s.version,
        "state": s.state,
        "stopped": s.stopped_at is not None,
        "asked_count": s.asked_count,
        "revision": s.current_revision,
        "finalized": s.state == "COMPLETED",
        "consent_version": s.cv,
        "expires_at": s.expires_at.isoformat(),
        "facts": [],
    }
    question = one(
        c,
        "SELECT question_id,reason_code,ordinal,intent_code FROM asked_questions WHERE request_id=:r AND closed_version IS NULL",
        r=r,
    )
    direct = direct_auth(c, r)
    if question and not direct and question_text(c, r, question.intent_code):
        out["current_question"] = {
            k: question[k] for k in ("question_id", "reason_code", "ordinal")
        }
    proposal = one(c, "SELECT * FROM fact_proposals WHERE request_id=:r AND state='PENDING'", r=r)
    if proposal:
        out["pending_proposal"] = {
            "proposal_id": str(proposal.proposal_id),
            "items": [{"code": k, "value": v} for k, v in proposal.codes.items()],
        }
    for f in rows(
        c,
        """SELECT f.*,ARRAY(SELECT parent_fact_id FROM fact_dependencies d
      WHERE d.request_id=f.request_id AND child_fact_id=f.fact_id ORDER BY parent_fact_id) parents
      FROM fact_versions f WHERE request_id=:r AND effective_until IS NULL ORDER BY effective_from,fact_code""",
        r=r,
    ):
        out["facts"].append(
            {
                "fact_id": str(f.fact_id),
                "code": f.fact_code,
                "value": f.value,
                "confirmed": True,
                "depends_on": list(map(str, f.parents)),
            }
        )
    if include_vee:
        out["vee_state"] = context_state(out, direct=direct)
    return out


def snapshot(c, a, r, v):
    owner(c, a, r, write=False)
    row = one(
        c,
        """SELECT d.revision,d.trigger,d.action,d.reason_codes,d.policy_version,p.release_id,p.bundle_id,
       d.session_version,f.finalized_at,t.score FROM decision_snapshots d JOIN ku_pins p USING(request_id)
       JOIN p1_assessments t USING(request_id) LEFT JOIN finalizations f USING(request_id,revision)
       WHERE request_id=:r AND revision=:v""",
        r=r,
        v=v,
    )
    if not row:
        raise Problem(404, "NOT_FOUND")
    facts = rows(
        c,
        """SELECT fact_id,fact_code,value FROM decision_facts JOIN fact_versions USING(request_id,fact_id)
         WHERE request_id=:r AND revision=:v ORDER BY fact_code""",
        r=r,
        v=v,
    )
    expected = rows(
        c,
        """SELECT fact_id FROM fact_versions WHERE request_id=:r AND effective_from<=:v
          AND (effective_until IS NULL OR effective_until>:v)""",
        r=r,
        v=row.session_version,
    )
    if {x.fact_id for x in expected} != {x.fact_id for x in facts}:
        raise Problem(409, "INCONSISTENT_HISTORY")
    return dict(row, facts=list(map(dict, facts)))
