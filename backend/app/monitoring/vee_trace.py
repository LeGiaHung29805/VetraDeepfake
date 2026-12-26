"""Read-only Vee projection. Never call the owner view, a selector or a scorer."""

from collections import Counter, defaultdict
from uuid import uuid5

from pydantic import ValidationError

from ..storage.db import one, rows
from ..storage.transactions import Problem, now
from .models import OpsTraceV3, VeeEvent, VeeStep
from .telemetry import optional

LIMIT = 50_000
QUERIES = {
    "sessions": """SELECT request_id,version,created_at,
    state->>'risk_revision' rev,state->>'risk_policy'='VETRA_RISK_1.0' pinned,
    state->>'finalized'='true' finalized,state->>'stopped'='true' stopped,
    state->>'asked' asked, CASE WHEN state ? 'sample_kb_digest' THEN 'TEST_R8'
    WHEN state ? 'published_kb_id' THEN 'PUBLISHED'
    WHEN state->>'explain_profile'='EXPLAIN_PAY_V1' THEN 'EXPLAIN_PAY_V1' END release
    FROM vee_session_versions WHERE request_id=ANY(:ids) ORDER BY request_id,version""",
    "legacy": "SELECT DISTINCT request_id FROM verification_sessions WHERE request_id=ANY(:ids)",
    "steps": """SELECT request_id,event_id,version,revision,kind,status,reason,context,
    work_index,duration_ms,observed_at,ordinal FROM vee_monitoring_steps WHERE request_id=ANY(:ids)
    ORDER BY request_id,observed_at,batch,ordinal""",
    "shadow": """SELECT request_id,evidence_revision rev,created_at,result->>'status' result,
    (SELECT b.n FROM vee_session_versions v,
        jsonb_array_elements(v.state->'base') WITH ORDINALITY b(item,n)
        WHERE v.request_id=s.request_id AND v.version=s.evidence_revision
        AND b.item->>'action_ref'=s.action_ref LIMIT 1) work,
    row_number() over (partition by request_id,evidence_revision,action_ref order by operation) op
    FROM vee_risk_shadow s WHERE request_id=ANY(:ids) ORDER BY request_id,evidence_revision,work,op""",
    "explain": """SELECT request_id,version,reserved_at,dispatched_at,completed_at,used_at,
    least(expires_at,dispatched_at+interval '2.5 seconds') expires_at,status,reason
    FROM vee_explain_attempts WHERE request_id=ANY(:ids)""",
}


def revision(row):
    return int(row.rev) if row.rev is not None else None


def state(row):
    return "FINALIZED" if row.finalized else "STOPPED" if row.stopped else "ACTIVE"


def transition(prev, row):
    if not prev:
        return "STARTED"
    if row.finalized and not prev.finalized:
        return "FINALIZED"
    if prev.finalized and not row.finalized:
        return "REOPENED"
    if row.stopped and not prev.stopped:
        return "STOPPED"
    return "UPDATED"


class Sources:
    """Pre-group independent sources, without multiplying versions by calls or cards."""

    def __init__(self, c, ids):
        self.missing = {}
        self.data = {}
        for key, query in QUERIES.items():
            result = (
                optional(c, lambda q=query: rows(c, q + " LIMIT :cap", ids=ids, cap=LIMIT + 1))
                if ids
                else []
            )
            groups = defaultdict(list)
            if result is None or len(result) > LIMIT:
                self.missing[key] = "SOURCE_UNAVAILABLE" if result is None else "SOURCE_LIMIT"
            else:
                for row in result:
                    if key == "sessions" and (
                        not (row.asked or "").isdigit()
                        or int(row.asked) > 3
                        or (
                            row.rev is not None
                            and (not row.rev.isdigit() or int(row.rev) > row.version)
                        )
                    ):
                        self.missing[key] = "INCONSISTENT"
                        continue
                    if key == "explain" and row.status not in (
                        "RESERVED",
                        "DISPATCHED",
                        "ACCEPTED",
                        "FALLBACK",
                    ):
                        self.missing[key] = "INCONSISTENT"
                        continue
                    if key == "steps":
                        try:
                            VeeStep.model_validate(
                                {field: row[field] for field in VeeStep.model_fields}
                            )
                        except ValidationError:
                            self.missing["steps"] = "INCONSISTENT"
                            continue
                    groups[row.request_id].append(row)
            self.data[key] = groups
        self.gaps = set()
        self.unmeasured = set()
        for rid, versions in self.data["sessions"].items():
            if rid in self.data["legacy"] or any(
                row.version != i for i, row in enumerate(versions)
            ):
                self.gaps.add(rid)
            observed = {
                x.version
                for x in self.get("steps", rid)
                if x.kind == "RULE" and x.context.get("transition") and x.context.get("winner")
            }
            if len(observed) != len(versions):
                self.unmeasured.add(rid)
        if self.gaps:
            self.missing["versions"] = "INCONSISTENT"
        if self.unmeasured and "steps" not in self.missing:
            self.missing["observations"] = "LEGACY_UNOBSERVED"

    def get(self, key, rid):
        return self.data[key].get(rid, ())

    def link(self, rid):
        if "sessions" in self.missing or "legacy" in self.missing or rid in self.gaps:
            return None, None
        v = self.get("sessions", rid)
        if v:
            return "V2", state(v[-1])
        return ("LEGACY" if self.get("legacy", rid) else "NONE"), None

    def issues(self):
        return ["vee." + k + "." + v for k, v in self.missing.items()]


def digest(events, latest, version):
    """Reduce validated, redacted facts before the shared timeline is capped."""
    first = pause = stop = knowledge = gate = None
    questions = {}
    shadow = defaultdict(Counter)
    replayed = deferred = False
    for e in events:
        if e.stage != "VEE":
            continue
        ctx = e.context
        if e.kind == "RULE" and ctx.winner and ctx.transition:
            if first is None or e.version < first.version:
                first = e
            if ctx.action == "PAUSE" and (pause is None or e.version < pause.version):
                pause = e
        elif e.kind == "QUESTION":
            if e.reason == "ISSUED" and ctx.active and ctx.question_id:
                questions[ctx.issue] = ctx.question_id
            if (e.status == "SKIPPED" or e.reason == "ISSUED") and (
                stop is None or e.version >= stop.version
            ):
                stop = e
        elif e.kind == "KNOWLEDGE" and ctx.purpose in ("GUIDANCE", "PAUSE_EXTRA"):
            deferred |= e.reason == "PAUSE_FIRST"
            # A subsequent deferred response for the same evidence is not a lookup.
            if (
                knowledge is None
                or e.revision != knowledge.revision
                or (e.reason != "PAUSE_FIRST" or knowledge.context.lookup == "NOT_RUN")
            ):
                knowledge = e
        elif e.kind == "SHADOW" and e.reason == "SAVED" and ctx.result:
            shadow[e.revision][ctx.result] += 1
        elif e.kind == "EXPLAIN" and e.version == version and e.reason != "RECORDED":
            gate = e.reason
        elif e.kind == "SESSION" and e.reason == "RESUMED":
            replayed = True
    boundary = {min(shadow), max(shadow)} if shadow else set()
    return {
        "first_rule": first.context.rule if first else None,
        "latest_rule": latest.context.rule if latest else None,
        "pause_attachment": pause.context.attachment if pause else None,
        "questions": list(questions.values())[:3],
        "stop_reason": stop.reason if stop and stop.status == "SKIPPED" else None,
        "deferred": deferred,
        "lookup": knowledge.context.lookup if knowledge else None,
        "knowledge_reason": knowledge.reason if knowledge else None,
        "cards": (knowledge.context.cards or []) if knowledge else [],
        "shadow_results": {
            f"r{rev} {result}": count
            for rev in sorted(shadow)
            if rev in boundary
            for result, count in shadow[rev].items()
        },
        "explain_reason": gate,
        "replayed": replayed,
    }


def project(c, actor, old):
    base = old.model_dump(exclude={"schema_version", "events"})
    if old.case_ref is None:
        return OpsTraceV3(**base, events=old.events, protocol="NONE", vee=None)
    case = one(
        c,
        """SELECT request_id,expires_at FROM analysis_requests
              WHERE org_id=:org AND trace_id=:tid AND deleted_at IS NULL AND expires_at>clock_timestamp()""",
        org=actor.org,
        tid=old.trace_id,
    )
    if not case:
        raise Problem(404, "NOT_FOUND")
    rid = case.request_id
    data = Sources(c, [rid])
    protocol, _ = data.link(rid)
    versions = data.get("sessions", rid)
    by_version = {v.version: v for v in versions}
    events = list(old.events)
    summary = None

    def append(
        source,
        kind,
        at,
        version,
        reason,
        status="OK",
        *,
        identifier=None,
        rev=None,
        ms=None,
        idx=None,
        salt="",
        **context,
    ):
        try:
            event = VeeEvent(
                source=source,
                kind=kind,
                reason=reason,
                status=status,
                version=version,
                revision=rev,
                observed_at=at,
                work_index=idx,
                duration_ms=ms,
                duration_reason="NOT_MEASURED" if ms is None else None,
                context=context,
                event_id=identifier or uuid5(old.trace_id, f"{source}:{version}:{reason}:{salt}"),
            )
        except ValidationError:
            data.missing[source] = "INCONSISTENT"
            return
        events.append(event)
        return event

    if versions and protocol == "V2":
        last = versions[-1]
        finals = 0
        prev = None
        for row in versions:
            reason = transition(prev, row) if rid not in data.gaps else "RECORDED"
            finals += reason == "FINALIZED"
            append(
                "SESSION",
                "SESSION",
                row.created_at,
                row.version,
                reason,
                rev=revision(row),
                asked=int(row.asked),
                release=row.release,
                mode="V2",
            )
            prev = row

        latest = None
        # Never query a catalog. Suppress sample card IDs when any sample right
        # was withdrawn or the revocation source cannot be verified.
        visible = optional(
            c,
            lambda: (
                one(
                    c,
                    """SELECT NOT EXISTS(SELECT 1 FROM ku_revocations
            WHERE starts_with(target_id,:prefix) AND effective_at<=clock_timestamp()) ok""",
                    prefix=f"vee-sample:{actor.org}:",
                ).ok
            ),
        )
        if visible is None:
            data.missing["rights"] = "SOURCE_UNAVAILABLE"
        elif not visible and any(x.context.get("cards") for x in data.get("steps", rid)):
            data.missing["rights"] = "REDACTED"
        seen = set()
        for step in data.get("steps", rid):
            # Repeated reads must keep new I/O and changes to P1, but need
            # not repeat identical technical snapshots and decision summaries.
            if step.kind in ("RULE", "TECHNICAL"):
                key = (
                    step.version,
                    step.kind,
                    step.work_index,
                    step.context.get("attachment"),
                    step.context.get("rule"),
                    step.context.get("action"),
                )
                if key in seen and not step.context.get("transition"):
                    continue
                seen.add(key)
            ctx = dict(step.context)
            if not visible or ctx.get("release") != "TEST_R8":
                ctx.pop("cards", None)
            event = append(
                "OBSERVATION",
                step.kind,
                step.observed_at,
                step.version,
                step.reason,
                step.status,
                identifier=step.event_id,
                rev=step.revision,
                ms=step.duration_ms,
                idx=step.work_index,
                **ctx,
            )
            if (
                event
                and event.kind == "RULE"
                and event.context.winner
                and (latest is None or event.version >= latest.version)
            ):
                latest = event
        shadow = data.get("shadow", rid)
        for item in shadow:
            append(
                "SHADOW",
                "SHADOW",
                item.created_at,
                item.rev,
                "SAVED",
                rev=item.rev,
                idx=item.work,
                operation_index=item.op,
                policy="VETRA_RISK_1.0",
                mode="SHADOW",
                result=item.result,
                salt=f"{item.work}:{item.op}",
            )
        explain = None
        for x in data.get("explain", rid):
            explain = x.status
            v = by_version.get(x.version)
            for when, why, status in [
                (x.reserved_at, "RESERVED", "OK"),
                (x.dispatched_at, "DISPATCHED", "OK"),
                (x.completed_at, x.reason or "ACCEPTED", "FALLBACK" if x.reason else "OK"),
                (x.used_at, "RETURNED", "OK"),
            ]:
                if when:
                    append(
                        "EXPLAIN",
                        "EXPLAIN",
                        when,
                        x.version,
                        why,
                        status,
                        mode="SIMULATION",
                        rev=revision(v) if v else None,
                    )
            if x.status in ("RESERVED", "DISPATCHED") and x.expires_at <= now():
                explain = "OVERDUE"
        summary = {
            "digest": digest(events, latest, last.version),
            "version": last.version,
            "revision": revision(last),
            "state": state(last),
            "asked": int(last.asked),
            "finalizations": None if rid in data.gaps else finals,
            "release": last.release,
            "attachment": latest.context.attachment if latest else None,
            "action": latest.context.action if latest else None,
            "decision_at": latest.observed_at if latest else None,
            "decision_version": latest.version if latest else None,
            "risk_policy": "VETRA_RISK_1.0" if last.pinned else None,
            "shadow_records": None if "shadow" in data.missing else len(shadow),
            "explain": explain,
            "profile": "ENG03_44" if latest else None,
        }
    # Stable sort preserves source order for identical timestamps and ordinal ties.
    events.sort(key=lambda e: e.observed_at)
    if old.truncated or len(events) > 200 or "SOURCE_LIMIT" in data.missing.values():
        base["truncated"] = True
        data.missing["timeline"] = "SOURCE_LIMIT"
    base["missing_sources"] += data.issues()
    base["partial"] = bool(base["partial"] or data.missing)
    if case.expires_at <= now():
        raise Problem(404, "NOT_FOUND")
    return OpsTraceV3(**base, events=events[:200], protocol=protocol, vee=summary)
