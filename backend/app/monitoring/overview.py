"""Operator-only, organization-scoped monitoring. Every projection is an allowlist."""

from datetime import timedelta

from ..access.scope import staff
from ..storage.db import one, rows
from ..storage.transactions import Problem, now
from .metrics import distribution, summarize
from .models import OpsOverview, OpsTrace
from .telemetry import optional

MAX_CASES = 5000
MAX_EVENTS = 50000


class EventBatch(list):
    def __init__(self, values, truncated=False):
        super().__init__(values)
        self.truncated = truncated


TELEMETRY_COUNTS = {
    "accepted",
    "rejected",
    "attempts",
    "retries",
    "duplicate_commands",
    "duplicate_deliveries",
    "error_events",
    "affected_cases",
    "timeout_events",
    "timeout_cases",
    "completion_events",
}


def window(filters):
    before = filters.before or now()
    after = filters.after or before - timedelta(days=1)
    if after >= before or before - after > timedelta(days=31):
        raise Problem(422, "INVALID_WINDOW")
    return after, before


def services(c, a, filters):
    records = optional(
        c,
        lambda: rows(
            c,
            """SELECT * FROM service_heartbeats WHERE org_id=:o AND synthetic=:syn
        AND (CAST(:d AS text) IS NULL OR device=:d) AND (CAST(:w AS integer) IS NULL OR worker_count=:w) AND expires_at>clock_timestamp()""",
            o=a.org,
            syn=filters.synthetic,
            d=filters.device,
            w=filters.workers,
        ),
    )
    result = {}
    missing = []
    times = []
    for source in ("api", "worker"):
        source_rows = [x for x in (records or []) if x.source == source]
        last = max((x.observed_at for x in source_rows), default=None)
        live = [x for x in source_rows if x.observed_at > now() - timedelta(seconds=30)]
        expected = max(
            [x.worker_count if source == "worker" else 1 for x in source_rows],
            default=filters.workers if source == "worker" and filters.workers else 1,
        )
        state = "ALIVE" if len(live) >= expected else ("STALE" if last else "UNKNOWN")
        result[source] = {
            "state": state,
            "observed_at": last,
            "live_instances": len(live),
            "expected_instances": expected,
            "reason": None
            if state == "ALIVE"
            else ("HEARTBEAT_STALE" if last else "NO_OBSERVATIONS"),
        }
        if last:
            times.append(last)
        if state != "ALIVE":
            missing.append(source)
    return result, missing, min(times) if times else None


def case_rows(c, a, filters, after, before):
    query = """SELECT r.request_id,r.case_ref,r.trace_id,r.synthetic,r.created_at,r.state,p.bundle_id,r.expires_at
        FROM analysis_requests r JOIN ku_pins p USING(request_id)
        WHERE r.org_id=:o AND r.synthetic=:syn AND r.deleted_at IS NULL AND r.expires_at>clock_timestamp()
        AND r.created_at>=:after AND r.created_at<:before AND (CAST(:m AS uuid) IS NULL OR p.bundle_id=:m)"""
    if filters.device:
        query += " AND EXISTS(SELECT FROM monitoring_events e WHERE e.request_id=r.request_id AND e.device=:d)"
    if filters.workers:
        query += " AND EXISTS(SELECT FROM monitoring_events e WHERE e.request_id=r.request_id AND e.worker_count=:w)"
    return rows(
        c,
        query + " ORDER BY r.created_at DESC,r.request_id DESC LIMIT :cap",
        cap=MAX_CASES + 1,
        o=a.org,
        syn=filters.synthetic,
        after=after,
        before=before,
        m=filters.model_id,
        d=filters.device,
        w=filters.workers,
    )


def observations(c, a, filters, ids, after, before, *, limit=None, trace_id=None):
    limit = limit or MAX_EVENTS
    args = {
        "o": a.org,
        "syn": filters.synthetic,
        "ids": list(ids),
        "after": after,
        "before": before,
        "device": filters.device,
        "workers": filters.workers,
        "model": filters.model_id,
        "cap": limit + 1,
        "tid": trace_id,
    }
    data = optional(
        c,
        lambda: rows(
            c,
            """SELECT * FROM monitoring_events WHERE org_id=:o AND synthetic=:syn AND expires_at>clock_timestamp()
        AND (request_id=ANY(:ids) OR (request_id IS NULL AND observed_at>=:after AND observed_at<:before))
        AND (CAST(:device AS text) IS NULL OR device=:device) AND (CAST(:workers AS integer) IS NULL OR worker_count=:workers)
        AND (CAST(:model AS uuid) IS NULL OR model_id=:model)
        AND (CAST(:tid AS uuid) IS NULL OR trace_id=:tid) ORDER BY observed_at,event_id LIMIT :cap""",
            **args,
        ),
    )
    if data is None:
        return None
    result = [dict(x) for x in data]
    known = {x["event_id"] for x in result}
    # Import only recognized legacy event codes, never arbitrary stage/result text.
    old = rows(
        c,
        """SELECT event_id,request_ref,created_at,event_type FROM audit_and_orchestration_logs
        WHERE request_ref=ANY(:ids) AND synthetic=:syn AND expires_at>clock_timestamp()
        AND event_type IN ('TIMEOUT','ERROR') ORDER BY created_at,event_id LIMIT :cap""",
        ids=list(ids),
        syn=filters.synthetic,
        cap=limit + 1,
    )
    result.extend(
        {
            "event_id": x.event_id,
            "request_id": x.request_ref,
            "kind": x.event_type,
            "observed_at": x.created_at,
            "environment": "fixture" if filters.synthetic else "production",
            "device": "unknown",
            "worker_count": 1,
            "model_id": None,
            "deliveries": 1,
        }
        for x in old
        if x.event_id not in known
    )
    result = sorted(result, key=lambda x: (x["observed_at"], str(x["event_id"])))
    return EventBatch(result[:limit], len(data) > limit or len(old) > limit or len(result) > limit)


def overview(c, a, filters, *, vee_config=None):
    staff(c, a, "operator")
    generated = now()
    after, before = window(filters)
    missing = []
    # Device/worker filtering needs its attribution source. Fail partial, never guess.
    cases = optional(c, lambda: case_rows(c, a, filters, after, before))
    cases_unavailable = cases is None
    if cases_unavailable:
        missing.append("case_attribution" if filters.device or filters.workers else "cases")
        cases = []
    case_limit = len(cases) > MAX_CASES
    cases = cases[:MAX_CASES]
    if case_limit:
        missing.append("cohort_limit")
    ids = [x.request_id for x in cases]
    finals = optional(
        c,
        lambda: one(
            c,
            "SELECT count(*) n,count(DISTINCT request_id) cases FROM finalizations WHERE request_id=ANY(:ids)",
            ids=ids,
        ),
    )
    events = observations(c, a, filters, ids, after, before)
    channel_rows = optional(
        c, lambda: rows(c, "SELECT * FROM monitoring_channels WHERE request_id=ANY(:ids)", ids=ids)
    )
    result = summarize(cases, [], events or [], channel_rows or [])
    if finals is None:
        missing.append("finalizations")
        result["counts"].update(finalizations=None, finalized_cases=None, unfinalized_cases=None)
    else:
        result["counts"].update(
            finalizations=finals.n,
            finalized_cases=finals.cases,
            unfinalized_cases=len(ids) - finals.cases,
        )
    result["counts"]["completion_events"] = result["counts"]["completed"]
    result["counts"]["completed"] = sum(x.state == "COMPLETED" for x in cases)
    event_limit = bool(events is not None and events.truncated)
    if event_limit:
        missing.append("event_limit")
    if case_limit or event_limit or cases_unavailable:
        result["latency"] = {
            p: distribution([])
            | {"reason": "SOURCE_LIMIT" if case_limit or event_limit else "SOURCE_UNAVAILABLE"}
            for p in ("wait", "process", "total")
        }
        result["groups"] = []
    if case_limit or cases_unavailable:
        for item in result["coverage"].values():
            item.update(ratio=None, reason="SOURCE_LIMIT" if case_limit else "SOURCE_UNAVAILABLE")
    known = {x["request_id"] for x in (events or []) if x["kind"] == "ACCEPTED"}
    incomplete = len(set(ids) - known)
    if events is None:
        missing.append("telemetry")
    elif incomplete:
        missing.append("case_telemetry")
    if channel_rows is None or any(
        result["coverage"][key]["unobserved"] for key in ("visual", "audio")
    ):
        missing.append("channels")
    if events is None or incomplete or case_limit or event_limit or cases_unavailable:
        for key in TELEMETRY_COUNTS:
            result["counts"][key] = None
    if case_limit or cases_unavailable:
        for key in ("cases", "completed", "finalizations", "finalized_cases", "unfinalized_cases"):
            result["counts"][key] = None
    status, unavailable, as_of = services(c, a, filters)
    missing += unavailable
    current = one(
        c,
        """SELECT b.bundle_id model_id,b.model_version,b.calibration_version calibration_id FROM model_pointers m
        JOIN model_bundles b USING(bundle_id) WHERE m.environment=:env""",
        env="fixture" if filters.synthetic else "production",
    )
    missing_fields = {"candidate_model": "NOT_CONFIGURED"}
    if not current:
        missing_fields["current_model"] = "NOT_CONFIGURED"
    for channel, coverage in result["coverage"].items():
        if coverage["reason"]:
            missing_fields["coverage." + channel] = coverage["reason"]
    for phase, latency in result["latency"].items():
        if not latency["n"]:
            missing_fields["latency." + phase] = (
                "SOURCE_UNAVAILABLE" if events is None else latency["reason"]
            )
    # The deployed verifier is the pinned template policy. No external explanation calls.
    kb = one(
        c,
        "SELECT count(*) n FROM decision_snapshots WHERE request_id=ANY(:ids) AND card_id IS NOT NULL",
        ids=ids,
    ).n
    revoked = one(
        c,
        """WITH targets AS (
        SELECT 'RELEASE' kind,CAST(release_id AS text) id FROM ku_pins WHERE request_id=ANY(:ids)
        UNION SELECT 'CARD',card_id FROM decision_snapshots WHERE request_id=ANY(:ids) AND card_id IS NOT NULL
        UNION SELECT 'SOURCE',doc.source_id FROM decision_snapshots d JOIN knowledge_base k ON k.card_id=d.card_id AND k.version=d.card_version
        JOIN ku_documents doc ON doc.document_id=k.source_revision WHERE d.request_id=ANY(:ids)
        ) SELECT count(*) n FROM ku_revocations v WHERE v.effective_at>=:after AND v.effective_at<:before
        AND EXISTS(SELECT FROM targets t WHERE t.kind=v.target_kind AND t.id=v.target_id)""",
        ids=ids,
        after=after,
        before=before,
    ).n
    result["counts"].update(
        explain_calls=0 if filters.synthetic else None, kb_matches=kb, revoked=revoked
    )
    if case_limit or cases_unavailable:
        result["counts"].update(kb_matches=None, revoked=None)
        missing_fields.update(kb_matches="COHORT_UNAVAILABLE", revoked="COHORT_UNAVAILABLE")
    if not filters.synthetic:
        missing_fields["explain_calls"] = "NOT_INTEGRATED"

    timed_out = {x["request_id"] for x in (events or []) if x["kind"] == "TIMEOUT"}
    links = sorted(
        cases,
        key=lambda x: (x.request_id in timed_out, x.created_at, str(x.case_ref)),
        reverse=True,
    )

    model = OpsOverview
    vee_links = {}
    limited = False
    if vee_config is not None:
        from .models import OpsOverviewV3
        from .vee_metrics import metrics
        from .vee_trace import Sources

        model = OpsOverviewV3
        data = Sources(c, ids)
        if case_limit or cases_unavailable:
            data.missing["cohort"] = "SOURCE_LIMIT" if case_limit else "SOURCE_UNAVAILABLE"
        result["vee"] = metrics(data, cases, filters.synthetic, vee_config)
        missing.extend(data.issues())
        limited = "SOURCE_LIMIT" in data.missing.values()
        for item in cases:
            protocol, session_state = data.link(item.request_id)
            vee_links[item.request_id] = {"protocol": protocol, "vee_state": session_state}
        links = [
            x
            for x in links
            if (not filters.protocol or vee_links[x.request_id]["protocol"] == filters.protocol)
            and (not filters.vee_state or vee_links[x.request_id]["vee_state"] == filters.vee_state)
        ]
        if any(x.expires_at <= now() for x in cases):
            raise Problem(503, "COHORT_EXPIRED")
    return model.model_validate(
        {
            **result,
            "generated_at": generated,
            "as_of": as_of,
            "partial": bool(missing),
            "missing_sources": sorted(set(missing)),
            "missing_fields": missing_fields,
            "services": status,
            "denominators": {
                "retained_cases": len(ids),
                "p1_observed": sum(x.state == "COMPLETED" for x in cases),
                "telemetry_cases": len(set(ids) & known),
                "unobserved_cases": incomplete,
            },
            "window": {
                "from": after,
                "before": before,
                "device": filters.device,
                "model_id": filters.model_id,
                "synthetic": filters.synthetic,
                "workers": filters.workers,
            },
            "current_model": dict(current) if current else None,
            "candidate_model": None,
            "truncated": case_limit or event_limit or limited,
            "case_traces": [
                {
                    "case_ref": x.case_ref,
                    "trace_id": x.trace_id,
                    "opened_at": x.created_at,
                    "state": x.state,
                    "model_id": x.bundle_id,
                    "has_timeout": x.request_id in timed_out,
                    **vee_links.get(x.request_id, {}),
                }
                for x in links[:20]
            ],
            "case_traces_truncated": len(links) > 20,
        }
    )


def trace(c, a, trace_id):
    staff(c, a, "operator")
    r = one(
        c,
        """SELECT r.request_id,r.case_ref,r.trace_id,r.synthetic,p.bundle_id,p.release_id,p.policy_version,b.calibration_version
        FROM analysis_requests r JOIN ku_pins p USING(request_id) JOIN model_bundles b USING(bundle_id)
        WHERE r.trace_id=:id AND r.org_id=:o AND r.deleted_at IS NULL AND r.expires_at>clock_timestamp() FOR SHARE OF r""",
        id=trace_id,
        o=a.org,
    )
    if not r:
        rejected = optional(
            c,
            lambda: rows(
                c,
                """SELECT event_id,observed_at,synthetic FROM monitoring_events
            WHERE org_id=:o AND trace_id=:id AND request_id IS NULL AND kind='REJECTED'
            AND expires_at>clock_timestamp() ORDER BY observed_at,event_id LIMIT 201""",
                o=a.org,
                id=trace_id,
            ),
        )
        if rejected is None:
            raise Problem(503, "TELEMETRY_UNAVAILABLE")
        if not rejected:
            raise Problem(404, "NOT_FOUND")
        from .models import OpsFilters

        _, missing, as_of = services(c, a, OpsFilters(synthetic=rejected[0].synthetic))
        return OpsTrace.model_validate(
            {
                "trace_id": trace_id,
                "case_ref": None,
                "synthetic": rejected[0].synthetic,
                "generated_at": now(),
                "as_of": as_of,
                "partial": bool(missing),
                "missing_sources": missing,
                "pins": None,
                "events": [
                    {
                        "event_id": x.event_id,
                        "observed_at": x.observed_at,
                        "kind": "REJECTED",
                        "stage": "ADMISSION",
                    }
                    for x in rejected[:200]
                ],
                "truncated": len(rejected) > 200,
            }
        )
    from .models import OpsFilters

    filters = OpsFilters(synthetic=r.synthetic)
    events = observations(
        c,
        a,
        filters,
        [r.request_id],
        now() - timedelta(days=7),
        now(),
        limit=200,
        trace_id=r.trace_id,
    )
    _, missing, as_of = services(c, a, filters)
    if events is None:
        missing.append("telemetry")
    ordered = sorted(
        [x for x in (events or []) if x["request_id"] == r.request_id],
        key=lambda x: (x["observed_at"], str(x["event_id"])),
    )
    result = []
    for x in ordered[:200]:
        kind = x["kind"]
        stage = (
            "ADMISSION"
            if kind in ("ACCEPTED", "DUPLICATE", "REJECTED")
            else "VERIFICATION"
            if kind == "FINALIZE"
            else "WORKER"
        )
        result.append(
            {
                "event_id": x["event_id"],
                "kind": kind,
                "stage": stage,
                "observed_at": x["observed_at"],
                "duration_ms": x.get("total_ms") if kind == "COMPLETE" else None,
            }
        )
    return OpsTrace.model_validate(
        {
            "trace_id": r.trace_id,
            "case_ref": r.case_ref,
            "synthetic": r.synthetic,
            "generated_at": now(),
            "as_of": as_of,
            "partial": bool(missing),
            "missing_sources": sorted(set(missing)),
            "pins": {
                "model_id": r.bundle_id,
                "release_id": r.release_id,
                "policy_id": r.policy_version,
                "calibration_id": r.calibration_version,
            },
            "events": result,
            "truncated": bool(events is not None and events.truncated),
        }
    )
