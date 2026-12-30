"""Cohort metrics from durable revisions, never by joining fact tables."""

import itertools
from collections import Counter, defaultdict

from ..storage.transactions import now
from ..vee.risk_shadow import enabled as shadow_enabled
from . import vee_rag
from .metrics import distribution
from .vee_steps import enabled
from .vee_trace import state, transition


def counts(rows):
    q = Counter(
        dict.fromkeys(
            (
                "issued",
                "answered",
                "context_issued",
                "context_answered",
                "skipped",
                "edited",
                "retracted",
            ),
            0,
        )
    )
    decisions = Counter(pause_pending=0)
    stops = {}
    paused = set()
    matched = set()
    kb = Counter(matches=0, matched_cases=0, cards=0, eligible=0, deferred=0)
    durations = defaultdict(list)
    eligible = set()
    first_pause = {}
    sent = {}

    for step in rows:
        ctx = step.context
        rid = step.request_id
        reason = step.reason
        if step.kind == "SESSION" and reason == "PAUSE_SENT":
            sent[(rid, step.version)] = step.duration_ms
        if step.kind in ("EXPLAIN", "SHADOW") and reason == "RECORDED" and step.status == "OK":
            durations[step.kind].append(step.duration_ms)
        if step.kind == "QUESTION":
            if reason == "ISSUED" and step.status == "OK":
                durations["question"].append(step.duration_ms)
            names = {
                "ISSUED": "issued",
                "ANSWERED": "answered",
                "RETRACTED": "retracted",
                "REPLACED": "edited",
                "SKIPPED_BY_USER": "skipped",
            }
            if reason in names:
                key = names[reason]
                if ctx.get("active") is False and key in ("issued", "answered"):
                    key = "context_" + key
                q[key] += 1
            elif reason in (
                "PAUSE",
                "USER_STOP",
                "LIMIT_REACHED",
                "CARD_GATE_CLOSED",
                "CONFLICT",
                "NO_ELIGIBLE_QUESTION",
            ):
                stops[rid] = reason
        if step.kind == "RULE" and ctx.get("transition"):
            if not ctx.get("rule") or not ctx.get("action"):
                continue
            decisions[ctx["rule"]] += 1
            decisions["work_" + ctx["action"]] += 1
            if ctx.get("winner"):
                decisions[ctx["action"]] += 1
                durations["rule"].append(step.duration_ms)
                if ctx["action"] == "PAUSE":
                    version = step.version
                    if rid not in first_pause or version < first_pause[rid]:
                        first_pause[rid] = version
                    if ctx.get("attachment") == "PENDING":
                        paused.add(rid)
        if step.kind == "KNOWLEDGE" and ctx.get("purpose") != "RAG":
            purpose = ctx.get("purpose")
            if not purpose:
                continue
            kb[purpose] += 1
            lookup = ctx.get("lookup")
            if purpose not in ("GUIDANCE", "PAUSE_EXTRA"):
                if step.status == "OK":
                    durations[purpose].append(step.duration_ms)
                kb[purpose + "_" + reason] += 1
                continue
            kb[reason] += 1
            if lookup and lookup != reason:
                kb[lookup] += 1
            if step.status == "DEFERRED":
                kb["deferred"] += 1
            if step.status == "OK":
                durations[purpose].append(step.duration_ms)
            if lookup == "MATCH":
                matched.add(rid)
                kb["matches"] += 1
                kb["cards"] += ctx.get("card_count") or 0
            if lookup in ("MATCH", "HINT") or (lookup == "MISS" and reason == "NO_CARD"):
                kb["eligible"] += 1
        if step.kind == "EXPLAIN" and reason in ("AVAILABLE", "ELIGIBLE"):
            eligible.add(rid)
    durations["pause_first"] = [sent.get(pair) for pair in first_pause.items()]
    decisions["pause_pending"] = len(paused)
    kb["matched_cases"] = len(matched)
    return (
        q,
        decisions,
        Counter(stops.values()),
        kb,
        {k: distribution(v) for k, v in durations.items()},
        eligible,
    )


def observed_modes(data, sessions, steps, bad):
    # Each case contributes at most once to a given feature/mode pair.
    features = ("v2", "knowledge", "shadow", "explain")
    observed = {k: defaultdict(set) for k in features}
    for rid in sessions:
        observed["v2"][rid].add("V2")
        if data.get("shadow", rid):
            observed["shadow"][rid].add("SHADOW")
        if data.get("explain", rid):
            observed["explain"][rid].add("SIMULATION")
    for step in steps:
        ctx = step.context
        mode = ctx.get("mode")
        if step.kind == "KNOWLEDGE" and ctx.get("purpose") != "RAG":
            if step.reason == "DISABLED":
                observed["knowledge"][step.request_id].add("DISABLED")
            elif ctx.get("release") and ctx.get("lookup") in ("MATCH", "HINT", "MISS"):
                observed["knowledge"][step.request_id].add(ctx["release"])
        elif step.kind == "EXPLAIN" and step.reason == "NOT_PILOT":
            observed["explain"][step.request_id].add("NOT_PILOT")
        elif step.kind in ("EXPLAIN", "SHADOW") and mode in ("SIMULATION", "SHADOW", "DISABLED"):
            observed[step.kind.lower()][step.request_id].add(mode)
    result = {}
    for key, cases in observed.items():
        if bad or (key != "v2" and ("steps" in data.missing or key in data.missing)):
            result[key] = None
        else:
            result[key] = Counter(m for rid in sessions for m in cases.get(rid, {"UNKNOWN"}))
    return result


def metrics(data, cases, synthetic, config):
    sessions = data.data["sessions"]
    missing = data.missing
    bad = next(
        (missing[k] for k in ("cohort", "sessions", "versions", "legacy") if k in missing), None
    )
    step_error = bad or missing.get("steps") or missing.get("observations")
    n = None if bad else len(sessions)
    times = []
    fields = {}
    rates = {}

    def rate(key, num, den):
        ratio = num / den if den and num is not None else None
        if ratio is None:
            fields["coverage." + key] = "EMPTY_DENOMINATOR" if den == 0 else "SOURCE_UNAVAILABLE"
        rates[key] = {"numerator": num, "denominator": den, "ratio": ratio}

    def group(name, reason, value):
        if reason:
            fields[name] = reason
            return None
        return value

    final_cases = set()
    finals = reopens = 0
    states = Counter()
    pinned = set()
    for rid, versions in sessions.items():
        states[state(versions[-1])] += 1
        times.append(versions[-1].created_at)
        if versions[0].pinned:
            pinned.add(rid)
        for prev, item in itertools.pairwise(versions):
            change = transition(prev, item)
            if change == "FINALIZED":
                finals += 1
                final_cases.add(rid)
            if change == "REOPENED":
                reopens += 1
    rate("sessions", n, None if "cohort" in missing else len(cases))
    rate(
        "observations",
        None if bad or "steps" in missing else len(sessions) - len(data.unmeasured),
        n,
    )
    steps = [s for rid in sessions for s in data.get("steps", rid)]
    times.extend(s.observed_at for s in steps)
    questions, decisions, stops, kb, latency, eligible = counts(steps)
    rate(
        "answers",
        None if step_error else questions["answered"],
        None if step_error else questions["issued"],
    )
    rate("matches", None if step_error else kb["matches"], None if step_error else kb["eligible"])
    shadow = Counter(pinned_cases=len(pinned), records=0, scored_records=0)
    saved = set()
    revisions = set()
    for rid in pinned:
        for row in data.get("shadow", rid):
            if row.result not in {"NA", "EXACT", "RANGE", "BASE_ONLY", "CONFLICT"}:
                missing["shadow"] = "INCONSISTENT"
                continue
            saved.add(rid)
            revisions.add((rid, row.rev))
            times.append(row.created_at)
            shadow[row.result] += 1
            shadow["records"] += 1
            shadow["scored_records"] += row.result in ("EXACT", "RANGE")
    shadow.update(saved_cases=len(saved), revisions=len(revisions))
    for step in steps:
        if step.kind == "SHADOW" and step.reason != "RECORDED":
            shadow[step.reason] += 1
    shadow_error = bad or missing.get("shadow")
    rate("shadow", None if shadow_error else len(saved), None if bad else len(pinned))

    assessments = {x.request_id for x in cases if x.state == "COMPLETED"}
    attempts = set()
    explain = Counter(
        reserved=0,
        dispatched=0,
        accepted_now=0,
        fallback_now=0,
        returned=0,
        reserved_now=0,
        dispatched_now=0,
        overdue=0,
    )
    for rid in sessions:
        for row in data.get("explain", rid):
            attempts.add(rid)
            times.extend(
                t for t in (row.reserved_at, row.dispatched_at, row.used_at, row.completed_at) if t
            )
            explain["reserved"] += 1
            explain["dispatched"] += row.dispatched_at is not None
            explain["returned"] += row.used_at is not None
            explain[row.status.lower() + "_now"] += 1
            if row.status in ("RESERVED", "DISPATCHED") and row.expires_at <= now():
                explain["overdue"] += 1
            if row.reason in {
                "TIMEOUT",
                "INVALID_GROUNDING",
                "SCHEMA_INVALID",
                "ADAPTER_ERROR",
                "SOURCE_REVOKED",
                "STALE_REVISION",
                "DISABLED",
            }:
                explain[row.reason] += 1
    explain_error = bad or missing.get("explain")
    rate(
        "reservations",
        None if explain_error else len(attempts & assessments),
        None if bad else len(assessments),
    )
    rate(
        "eligible_reservations",
        None if explain_error or step_error else len(attempts & assessments & eligible),
        None if step_error else len(assessments & eligible),
    )
    explain["eligible"] = group("explain.eligible", step_error, len(eligible))
    explain["provider_calls"] = group(
        "explain.provider_calls", None if synthetic else "NOT_MEASURED", 0
    )
    for field in ("cost", "tokens"):
        explain[field] = group("explain." + field, "NOT_MEASURED", None)
    coverage = {}
    for key, source, error in [
        ("sessions", "m15", bad),
        ("finalizations", "m15", bad),
        ("questions", "m19", step_error),
        ("decisions", "m19", step_error),
        ("knowledge", "m19", step_error),
        ("rag", "m19", step_error),
        ("shadow", "m18", shadow_error),
        ("explain", "m17+m19", explain_error or step_error),
        ("latency", "m19", step_error),
    ]:
        observed = n
        if error:
            observed = (
                n - len(data.unmeasured) if n is not None and error == "LEGACY_UNOBSERVED" else None
            )
        coverage[key] = {
            "source": source,
            "observed_cases": observed,
            "expected_cases": n,
            "complete": not error,
            "reason": error,
        }
    for key, values in latency.items():
        if values["reason"]:
            fields["latency." + key] = values["reason"]
    metrics = {
        "sessions": n,
        "active": states["ACTIVE"],
        "stopped": states["STOPPED"],
        "finalized_now": states["FINALIZED"],
        "finalizations": finals,
        "finalized_cases": len(final_cases),
        "never_finalized": len(sessions) - len(final_cases),
        "reopens": reopens,
    }
    return dict(
        availability="UNAVAILABLE"
        if bad
        else "PARTIAL"
        if missing
        else "AVAILABLE"
        if n
        else "NO_DATA",
        observed_through=max(times, default=None),
        missing_sources=data.issues(),
        missing_fields=fields,
        runtime={
            "scope": "PROCESS_LOCAL",
            **config,
            "risk_configured": "SHADOW" if shadow_enabled() else "DISABLED",
            "risk": "SHADOW" if shadow_enabled() and config["risk_local"] == "ON" else "DISABLED",
            "monitoring": "ON" if enabled() else "OFF",
        },
        coverage=rates,
        group_coverage=coverage,
        modes=observed_modes(data, sessions, steps, bad),
        **{k: group(k, bad, v) for k, v in metrics.items()},
        questions=group("questions", step_error, questions),
        decisions=group("decisions", step_error, decisions),
        stop_reasons=group("stop_reasons", step_error, stops),
        knowledge=group("knowledge", step_error, kb),
        rag=group("rag", step_error, vee_rag.summarize(steps)),
        latency=group("latency", step_error, latency),
        shadow=group("shadow", shadow_error, shadow),
        explain=group("explain", explain_error, explain),
    )
