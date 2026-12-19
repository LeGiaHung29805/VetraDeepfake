"""Persistence boundary for pre-validated, structured events. No agent or policy engine."""

from uuid import uuid4

from psycopg.types.json import Jsonb

from ..access import consent
from ..access.scope import owner
from ..storage.db import execute, one, rows
from ..storage.transactions import Intent, Problem, emit, mac, now
from .vocabulary import CODES, VALUES


def record(c, r, s, v, version, action, trigger, reasons):
    if not set(reasons) <= CODES | {"CONFLICT"}:
        raise Problem(422, "INVALID_CODES")
    from ..knowledge_releases.service import match

    matched = match(c, r, reasons, action)
    execute(
        c,
        """INSERT INTO decision_snapshots(request_id,revision,parent_revision,session_id,session_version,
        action,policy_version,trigger,reason_codes,hit,card_id,card_version) SELECT request_id,:v,:prior,:s,:version,:a,policy_version,:t,:reasons,:hit,:card,:cv
        FROM ku_pins WHERE request_id=:r""",
        r=r,
        v=v,
        prior=v - 1 or None,
        s=s,
        version=version,
        a=action,
        t=trigger,
        reasons=list(reasons),
        hit="MATCH" if matched else None,
        card=matched[0] if matched else None,
        cv=matched[1] if matched else None,
    )
    execute(
        c,
        """INSERT INTO decision_facts SELECT request_id,:v,fact_id FROM fact_versions
        WHERE request_id=:r AND effective_until IS NULL""",
        r=r,
        v=v,
    )

    execute(
        c,
        """INSERT INTO decision_events SELECT request_id,:v,event_id FROM content_events WHERE request_id=:r""",
        r=r,
        v=v,
    )
    execute(
        c,
        """INSERT INTO decision_evidence SELECT DISTINCT request_id,:v,evidence_id FROM event_evidence WHERE request_id=:r""",
        r=r,
        v=v,
    )


def issue(c, r, version, question):
    # A supplied (question_id, fact_code, reason_code) comes from the pinned fixture.
    q, code, reason = question
    if (
        code not in CODES
        or reason not in CODES
        or not q
        or not q.replace("-", "").replace("_", "").isalnum()
    ):
        raise Problem(422, "INVALID_QUESTION")
    if one(
        c,
        "SELECT 1 FROM fact_versions WHERE request_id=:r AND fact_code=:k AND effective_until IS NULL",
        r=r,
        k=code,
    ):
        raise Problem(409, "KNOWN_FACT")
    count = execute(
        c,
        """UPDATE verification_sessions SET asked_count=asked_count+1
        WHERE request_id=:r AND state='ACTIVE' AND asked_count<3 RETURNING asked_count""",
        r=r,
    ).scalar()
    if not count:
        raise Problem(409, "QUESTION_LIMIT")
    execute(
        c,
        """INSERT INTO asked_questions(request_id,session_id,question_id,ordinal,question_bank_version,intent_code,reason_code,issued_version)
        SELECT request_id,session_id,:q,:n,question_bank_version,:code,:reason,:v FROM verification_sessions
        JOIN ku_pins USING(request_id) WHERE request_id=:r""",
        q=q,
        n=count,
        code=code,
        reason=reason,
        v=version,
        r=r,
    )


def start(c, a, r, *, manual=False, action="VERIFY", question=None, reasons=(), at=None):
    at = at or now()
    case = owner(c, a, r, at=at)
    if case.state != "COMPLETED" or not one(
        c, "SELECT 1 FROM p1_assessments WHERE request_id=:r", r=r
    ):
        raise Problem(409, "NOT_MEASURED")
    old = one(c, "SELECT * FROM verification_sessions WHERE request_id=:r", r=r)
    if old:
        if old.expires_at <= at or old.state == "EXPIRED":
            raise Problem(409, "SESSION_EXPIRED")
        return old.session_id
    s = uuid4()
    execute(
        c,
        """INSERT INTO verification_sessions(request_id,session_id,state,stopped_at,current_revision,expires_at,created_at)
      SELECT :r,:s,:state,:stop,1,least(:expiry, :at+session_ttl),:at FROM retention_policies WHERE retention_policy_id=:policy""",
        r=r,
        s=s,
        state="EARLY_STOPPED" if manual else "ACTIVE",
        stop=at if manual else None,
        expiry=case.expires_at,
        at=at,
        policy=case.retention_policy_id,
    )
    record(c, r, s, 1, 0, action, "START", reasons)
    if question and not manual:
        issue(c, r, 0, question)
    return s


def invalidate(c, r, fact, version, turn, rules):
    affected = rows(
        c,
        """WITH RECURSIVE tree(id) AS (
       SELECT fact_id FROM fact_versions WHERE request_id=:r AND fact_id=:id AND effective_until IS NULL
       UNION SELECT child_fact_id FROM fact_dependencies JOIN tree ON tree.id=parent_fact_id WHERE request_id=:r)
       UPDATE fact_versions SET effective_until=:v WHERE request_id=:r AND effective_until IS NULL
       AND fact_id IN (SELECT id FROM tree) RETURNING fact_code""",
        r=r,
        id=fact,
        v=version,
    )
    if not affected:
        raise Problem(409, "STALE_FACT")
    codes = [row.fact_code for row in affected]
    if rules:
        codes.extend(rules.dependent_codes(codes))
    execute(
        c,
        """UPDATE asked_questions SET closed_version=:v,close_reason='RETRACT'
       WHERE request_id=:r AND closed_version IS NULL AND reason_code=ANY(:codes)""",
        v=version,
        r=r,
        codes=codes,
    )
    execute(
        c,
        """UPDATE fact_proposals SET state='EXPIRED',resolved_turn_id=:t WHERE request_id=:r AND state='PENDING'
       AND codes ?| CAST(:codes AS text[])""",
        r=r,
        codes=codes,
        t=turn,
    )


def apply(c, a, r, event, expected, op, *, key=None, at=None, rules=None, **data):
    at = at or now()
    owner(c, a, r, at=at)
    session = one(c, "SELECT * FROM verification_sessions WHERE request_id=:r FOR UPDATE", r=r)
    if not session:
        raise Problem(404, "NOT_FOUND")
    if session.expires_at <= at or session.state == "EXPIRED":
        raise Problem(409, "SESSION_EXPIRED")
    sid = session.session_id
    if not event or len(event) > 128:
        raise Problem(400, "EVENT_ID")
    payload = [op, event, expected, data]
    intent = Intent(c, a, "POST", f"{sid}/turn", key or event, payload)
    digest = mac(payload, a.test)
    old = one(
        c,
        "SELECT * FROM verification_turns WHERE session_id=:sid AND client_event_id=:e",
        sid=sid,
        e=event,
    )
    if old:
        if old.payload_mac != digest:
            raise Problem(409, "EVENT_CONFLICT")
        if not intent.old:
            intent.save("TURN", old.turn_id, old.version_after, r)
        return {"version": old.version_after, "revision": old.result_revision, "id": old.result_id}
    if expected != session.version or (session.state == "COMPLETED") != (op == "reopen"):
        raise Problem(409, "VERSION_CONFLICT", session.version)
    version = expected + 1
    state = session.state
    stopped = session.stopped_at
    turn, receipt = uuid4(), uuid4()
    rev = session.current_revision
    previous = one(
        c, "SELECT * FROM decision_snapshots WHERE request_id=:r AND revision=:v", r=r, v=rev
    )
    pending = one(c, "SELECT * FROM fact_proposals WHERE request_id=:r AND state='PENDING'", r=r)
    q = one(c, "SELECT * FROM asked_questions WHERE request_id=:r AND closed_version IS NULL", r=r)
    # Only resolve mutable references after matching retries against the original request.
    if rules:
        rules.prepare(c, r, op, data)
    answers = data.get("answers", {})
    if answers and (
        op != "propose" or not set(answers) <= CODES or not set(answers.values()) <= VALUES
    ):
        raise Problem(422, "INVALID_CODES")
    result_id = None
    if op == "propose":
        if pending or not answers:
            raise Problem(409, "PROPOSAL")
        result_id = uuid4()
    elif op in ("confirm", "reject"):
        if not pending or str(pending.proposal_id) != str(data.get("proposal")):
            raise Problem(409, "STALE_PROPOSAL")
        answers = pending.codes
    elif op in ("skip", "quick"):
        if not q or (
            pending and (op != "quick" or pending.codes != {q.intent_code: data.get("value")})
        ):
            raise Problem(409, "NO_CURRENT_QUESTION")
        if op == "quick":
            if data.get("question") != q.question_id or data.get("value") not in VALUES:
                raise Problem(422, "INVALID_ANSWER")
            answers = {q.intent_code: data["value"]}
    elif op == "stop" and state == "ACTIVE":
        state, stopped = "EARLY_STOPPED", at
    elif op == "finalize" and not pending:
        state = "COMPLETED"
    elif op == "reopen" and data.get("revision") == rev:
        state = "EARLY_STOPPED" if stopped else "ACTIVE"
    elif op != "retract":
        raise Problem(409, "INVALID_TRANSITION")
    changes = op in ("confirm", "quick", "retract", "reopen")
    rev += int(changes)
    execute(
        c,
        """INSERT INTO verification_turns(request_id,session_id,turn_id,client_event_id,op,payload_mac,
      question_id,status,version_after,result_revision,receipt_id,result_id)
      VALUES(:r,:s,:t,:event,:op,:digest,:q,:state,:v,:rev,:receipt,:result)""",
        r=r,
        s=sid,
        t=turn,
        event=event,
        op=op,
        digest=digest,
        q=q.question_id if q else None,
        state=state,
        v=version,
        rev=rev,
        receipt=receipt,
        result=result_id,
    )
    if op == "propose":
        execute(
            c,
            "INSERT INTO fact_proposals VALUES(:r,:s,:id,:t,:codes,'PENDING',NULL)",
            r=r,
            s=sid,
            id=result_id,
            t=turn,
            codes=Jsonb(answers),
        )
    if op in ("confirm", "reject") or (op == "quick" and pending):
        execute(
            c,
            "UPDATE fact_proposals SET state=:state,resolved_turn_id=:t WHERE request_id=:r AND proposal_id=:id",
            state="REJECTED" if op == "reject" else "CONFIRMED",
            t=turn,
            r=r,
            id=pending.proposal_id,
        )
    if q and (
        op in ("quick", "skip", "stop", "finalize")
        or (op == "confirm" and q.intent_code in answers)
    ):
        execute(
            c,
            """UPDATE asked_questions SET closed_version=:v,close_reason=:op,answered_turn_id=:t
         WHERE request_id=:r AND closed_version IS NULL""",
            r=r,
            v=version,
            op=op,
            t=turn if op in ("confirm", "quick") else None,
        )
    if op in ("confirm", "quick"):
        for code, value in answers.items():
            if one(
                c,
                "select 1 from fact_versions where request_id=:r and fact_code=:code and effective_until is null",
                r=r,
                code=code,
            ):
                raise Problem(409, "RETRACT_FIRST")
            fid = execute(
                c,
                """INSERT INTO fact_versions(request_id,session_id,turn_id,fact_code,value,proposal_id,effective_from,previous_fact_id)
                VALUES(:r,:s,:t,:code,:val,:p,:v,(SELECT fact_id FROM fact_versions WHERE request_id=:r AND fact_code=:code
                ORDER BY effective_from DESC LIMIT 1)) RETURNING fact_id""",
                r=r,
                s=sid,
                t=turn,
                code=code,
                val=value,
                p=pending.proposal_id if pending else None,
                v=version,
            ).scalar_one()
            parents = rules.parents(c, r, code, version) if rules else data.get("parents", [])
            for parent in parents:
                if not execute(
                    c,
                    """INSERT INTO fact_dependencies SELECT request_id,fact_id,:child FROM fact_versions
                   WHERE request_id=:r AND fact_id=:id AND effective_until IS NULL AND effective_from<:v""",
                    child=fid,
                    r=r,
                    id=parent,
                    v=version,
                ).rowcount:
                    raise Problem(409, "INVALID_PARENT")
    if op == "retract":
        invalidate(c, r, data["fact"], version, turn, rules)
    if op == "reopen":
        consent.head(c, r)
        consent.cancel(c, r, "REOPEN")
        consent.withdraw(c, r)
    if changes:
        if rules:
            data["action"], data["reasons"] = rules.evaluate(c, r)
        record(
            c,
            r,
            sid,
            rev,
            version,
            data.get("action", previous.action),
            op.upper(),
            data.get("reasons", previous.reason_codes),
        )
    if op == "finalize":
        allowed = bool(
            data.get("share_codes")
            and data.get("notice")
            and data.get("consent_version") is not None
        )
        cv = consent.head(c, r)
        consent.change(
            c,
            a,
            r,
            "share_codes",
            allowed,
            data["consent_version"] if allowed else cv,
            data["notice"] if allowed else consent.NOTICE,
            intent_id=turn,
        )
        execute(
            c,
            """INSERT INTO finalizations VALUES(:r,:rev,:s,:t,:at,:explain,:share,'template',:receipt)""",
            r=r,
            rev=rev,
            s=sid,
            t=turn,
            at=at,
            share=allowed,
            explain=data.get("include_explanation", False),
            receipt=receipt,
        )
        if allowed and data.get("topic"):
            consent.contribute(c, r, rev, data["topic"])
    execute(
        c,
        """UPDATE verification_sessions SET version=:v,state=:state,current_revision=:rev,stopped_at=:stop
      WHERE request_id=:r""",
        r=r,
        v=version,
        state=state,
        rev=rev,
        stop=stopped,
    )
    if rules and state == "ACTIVE" and op in ("skip", "quick", "confirm"):
        data["next_question"] = rules.next_question(c, r)
    if data.get("next_question"):
        issue(c, r, version, data["next_question"])
    intent.save("TURN", turn, version, r)
    emit(c, r, "TURN", turn)
    return {"version": version, "revision": rev, "id": result_id}
