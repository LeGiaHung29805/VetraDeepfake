"""Orchestrate pinned, structured verification in the caller's transaction."""

from ..access.scope import owner
from ..content_events import fixtures
from ..content_events.rules import proposal
from ..decision_policy import rules
from ..knowledge_releases import service as knowledge
from ..storage.db import execute, one, rows
from ..storage.transactions import Intent, Problem, emit, now
from ..vee.protocol import require_protocol
from . import store

# Fixed scripts for the approved synthetic examples. No generated questions.
SCRIPTS = {
    "01": ("PRESS", "MISMATCH", "FIRST"),
    "02": ("UNVERIFIED_ORIGIN",),
    "03": ("PRESS", "APP", "PAY"),
    "08": ("AUTH", "PAY", "APP"),
    "10": ("DUBBED", "REPOST", "DISCLOSE"),
    "14": ("PRESS", "FIRST", "APP"),
}
DEPENDENCIES = {"REPOST": "DUBBED", "DISCLOSE": "REPOST"}


def lookup(c, a, sid, *, write=False):
    link = one(
        c,
        """SELECT request_id FROM verification_sessions JOIN analysis_requests USING(request_id)
    WHERE session_id=:s AND owner_id=:a AND org_id=:org""",
        s=sid,
        a=a.id,
        org=a.org,
    )
    if not link:
        raise Problem(404, "NOT_FOUND")
    owner(c, a, link.request_id, write=write)
    return link.request_id


def session(c, r, version=None):
    s = one(
        c,
        """SELECT s.*,t.score FROM verification_sessions s JOIN p1_assessments t USING(request_id)
    WHERE request_id=:r""",
        r=r,
    )
    if not s:
        raise Problem(404, "NOT_FOUND")
    if s.expires_at <= now() or s.state == "EXPIRED":
        return {"session_id": s.session_id, "version": s.version, "state": "EXPIRED"}
    v = s.version if version is None else version
    # Reconstruct a retry using the original receipt, even after further edits.
    turn = one(
        c,
        "SELECT status,result_revision FROM verification_turns WHERE request_id=:r AND version_after=:v",
        r=r,
        v=v,
    )
    rev = s.current_revision if version is None else (turn.result_revision if turn else 1)
    state = turn.status if turn else ("EARLY_STOPPED" if s.stopped_at == s.created_at else "ACTIVE")
    d = one(
        c,
        "SELECT action FROM decision_snapshots WHERE request_id=:r AND revision=:rev",
        r=r,
        rev=rev,
    )
    asked = rows(
        c,
        """SELECT * FROM asked_questions WHERE request_id=:r AND issued_version<=:v ORDER BY ordinal""",
        r=r,
        v=v,
    )
    facts = rows(
        c,
        """SELECT fact_id FROM decision_facts WHERE request_id=:r AND revision=:rev ORDER BY fact_id""",
        r=r,
        rev=rev,
    )
    out = {
        "session_id": s.session_id,
        "version": v,
        "state": state,
        "asked_count": len(asked),
        "revision": rev,
        "p1": s.score,
        "action": d.action,
        "fact_ids": [f.fact_id for f in facts],
        "question": None,
    }
    if asked and not rules.direct_auth(c, r):
        for q in asked:
            if q.closed_version is None or q.closed_version > v:
                out["question"] = knowledge.question(c, r, q.intent_code)
    p = one(
        c,
        """SELECT p.* FROM fact_proposals p
        JOIN verification_turns t ON t.request_id=p.request_id AND t.turn_id=p.source_turn_id
        LEFT JOIN verification_turns x ON x.request_id=p.request_id AND x.turn_id=p.resolved_turn_id
        WHERE p.request_id=:r AND t.version_after<=:v AND (x.version_after IS NULL OR x.version_after>:v)
        AND (p.state!='EXPIRED' OR x.version_after>:v)""",
        r=r,
        v=v,
    )
    if p:
        out.update(proposal_id=p.proposal_id, labels=sorted(p.codes))
    return out


class FixturePolicy:
    evaluate = staticmethod(rules.evaluate)

    def __init__(self, c, r):
        pin = one(
            c,
            """SELECT p.*,r.source_sha256,r.synthetic FROM ku_pins p
            JOIN analysis_requests r USING(request_id) WHERE request_id=:r""",
            r=r,
        )
        if (
            not pin.synthetic
            or pin.environment != "fixture"
            or pin.policy_version != "policy-4.4"
            or (
                pin.question_bank_version != "default-v1"
                and not pin.question_bank_version.startswith(("manual-v1:", "workflow-v1:"))
            )
        ):
            raise Problem(409, "UNSUPPORTED_PIN")
        self.example = fixtures.scenario(pin.source_sha256)
        self.script = SCRIPTS.get(self.example, ())

    def next_question(self, c, r):
        if rules.direct_auth(c, r):
            return None
        asked = rows(
            c, "SELECT intent_code,closed_version FROM asked_questions WHERE request_id=:r", r=r
        )
        if len(asked) >= 3 or any(q.closed_version is None for q in asked):
            return None
        known = {
            f.fact_code: f.value
            for f in rows(
                c,
                "SELECT fact_code,value FROM fact_versions WHERE request_id=:r AND effective_until IS NULL",
                r=r,
            )
        }
        for code in self.script:
            if knowledge.question(c, r, code) is None:
                continue
            if code in known or any(q.intent_code == code for q in asked):
                continue
            parent = DEPENDENCIES.get(code)
            if parent and known.get(parent) != "YES":
                continue
            return ("q-" + code.lower(), code, parent or code)
        return None

    def dependent_codes(self, codes):
        if self.example != "10":
            return []
        return [child for child, parent in DEPENDENCIES.items() if parent in codes]

    def parents(self, c, r, code, version):
        if self.example != "10" or code not in DEPENDENCIES:
            return []
        parent = one(
            c,
            """SELECT fact_id FROM fact_versions WHERE request_id=:r AND fact_code=:parent
          AND value='YES' AND effective_from<:v AND effective_until IS NULL""",
            r=r,
            parent=DEPENDENCIES[code],
            v=version,
        )
        if not parent:
            raise Problem(409, "MISSING_PARENT")
        return [parent.fact_id]

    def prepare(self, c, r, op, data):
        if op == "propose":
            answers = proposal(data.pop("text").strip())
            for code in answers:
                if one(
                    c,
                    "SELECT 1 FROM fact_versions WHERE request_id=:r AND fact_code=:k AND effective_until IS NULL",
                    r=r,
                    k=code,
                ):
                    raise Problem(409, "RETRACT_FIRST")
                self.parents(c, r, code, 2**63 - 1)
            data["answers"] = answers
        if op == "finalize":
            yes = {
                x.fact_code
                for x in rows(
                    c,
                    "SELECT fact_code FROM fact_versions WHERE request_id=:r AND effective_until IS NULL AND value='YES'",
                    r=r,
                )
            }
            data["topic"] = next(
                (code for code in ("AUTH", "PAY", "APP", "RECOVER", "DUBBED") if code in yes), None
            )


def reconcile_direct_auth(c, r):
    """Run under the request lock when late observations arrive or resuming an older session."""
    if not rules.direct_auth(c, r):
        return
    s = one(
        c,
        """SELECT * FROM verification_sessions WHERE request_id=:r
           AND state IN ('ACTIVE','EARLY_STOPPED') AND expires_at>now() FOR UPDATE""",
        r=r,
    )
    if not s:
        return
    execute(
        c,
        """UPDATE asked_questions SET closed_version=:v,close_reason='DIRECT_AUTH'
           WHERE request_id=:r AND closed_version IS NULL""",
        r=r,
        v=s.version,
    )
    if one(
        c,
        """SELECT 1 FROM decision_events JOIN content_events USING(request_id,event_id)
        WHERE request_id=:r AND revision=:rev AND label='AUTH' AND polarity='DIRECT' LIMIT 1""",
        r=r,
        rev=s.current_revision,
    ):
        return
    # An observation changes the decision, not the number of user turns or issued questions.
    action, reasons = rules.evaluate(c, r)
    rev = s.current_revision + 1
    store.record(c, r, s.session_id, rev, s.version, action, "DIRECT_AUTH", reasons)
    execute(
        c,
        "UPDATE verification_sessions SET current_revision=:rev WHERE request_id=:r",
        r=r,
        rev=rev,
    )
    emit(c, r, "DIRECT_AUTH", s.session_id)


def start(c, a, r, key, manual):
    case = owner(c, a, r)
    require_protocol(c, r, v2=False)
    intent = Intent(c, a, "POST", "verify/start", key, [r, manual])
    existing = one(c, "SELECT session_id FROM verification_sessions WHERE request_id=:r", r=r)
    if existing:
        sid = store.start(c, a, r)
        reconcile_direct_auth(c, r)
    else:
        policy = FixturePolicy(c, r)
        fixtures.ingest(c, case)
        action, reasons = policy.evaluate(c, r)
        sid = store.start(
            c,
            a,
            r,
            manual=manual,
            action=action,
            reasons=reasons,
            question=policy.next_question(c, r),
        )
        emit(c, r, "VERIFICATION_STARTED", sid)
    if not intent.old:
        intent.save("SESSION", sid, 0, r)
    return session(c, r)


def command(c, a, sid, key, op, event, expected, **data):
    r = lookup(c, a, sid, write=True)
    policy = FixturePolicy(c, r)
    reconcile_direct_auth(c, r)
    s = one(c, "SELECT version FROM verification_sessions WHERE request_id=:r", r=r)
    for q in rows(
        c,
        "SELECT question_id,intent_code FROM asked_questions WHERE request_id=:r AND closed_version IS NULL",
        r=r,
    ):
        if knowledge.question(c, r, q.intent_code) is None:
            execute(
                c,
                "UPDATE asked_questions SET closed_version=:v,close_reason='KNOWLEDGE_UNAVAILABLE' WHERE request_id=:r AND question_id=:q AND closed_version IS NULL",
                r=r,
                v=s.version,
                q=q.question_id,
            )
    result = store.apply(c, a, r, event, expected, op, key=key, rules=policy, **data)
    if op == "finalize":
        from .views import assessment

        return assessment(c, a, r, result["revision"])
    return session(c, r, result["version"])
