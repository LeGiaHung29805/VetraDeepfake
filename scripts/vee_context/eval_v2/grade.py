"""VT02. Score the pre-registered denominator, never an inner join."""

from collections import Counter
from typing import Literal

from pydantic import Field

from .protocol import Action, Code, Opportunity, Row, digest, require, validate


class Claim(Row):
    idea: Code
    source: Code
    supported: bool
    active: bool = True


class Observation(Opportunity):
    run_id: Code
    method: Code
    revision: int = Field(ge=0)
    authorized: bool
    memory_ok: bool
    action: Action
    question: Code | None
    eligible: bool
    ranked: list[Code] | None
    packed: list[Code] | None
    raw: list[Code] | None
    shown: list[Code]
    claims: list[Claim]
    decision: Literal["GROUNDED", "ABSTAIN", "FALLBACK", "BLOCKED"]
    reason: Code
    calls: int = Field(ge=0)
    finalized: bool
    elapsed_ms: int | None = Field(ge=0)


def refusal(pairs):
    counts = {"TP": 0, "FP": 0, "FN": 0, "TN": 0, "errors": 0}
    for wanted, decision in pairs:
        require(decision in {"GROUNDED", "ABSTAIN", "FALLBACK"}, "BAD_DECISION")
        if decision == "FALLBACK":
            counts["errors"] += 1
            counts["FN"] += int(wanted)
        elif wanted:
            counts["TP" if decision == "ABSTAIN" else "FN"] += 1
        else:
            counts["FP" if decision == "ABSTAIN" else "TN"] += 1
    tp = counts["TP"]
    for name, other in [("precision", "FP"), ("recall", "FN")]:
        n = tp + counts[other]
        counts[name] = 100 * tp / n if n else None
    return counts


def thresholds(row):
    return (
        row["observed"] == row["registered"] > 0
        and not row["errors"]
        and row["precision"] is not None
        and row["precision"] >= 95
        and row["recall"] is not None
        and row["recall"] >= 90
        and row["p95_ms"] is not None
        and 0 <= row["p95_ms"] < 3000
    )


def compare(label, obs):
    choices = [set(x) for x in label.support_sets]
    eligible = label.rag_expectation != "NOT_ELIGIBLE"
    answer = label.rag_expectation == "ANSWER"

    def complete(items, exact=False):
        if items is None or len(set(items)) != len(items):
            return False
        if not answer:
            return not items or not exact
        return any((s == set(items) if exact else s <= set(items)) for s in choices)

    raw = complete(obs.raw, True)
    shown = complete(obs.shown, True)
    ideas = {c.idea for c in obs.claims}
    evidence = (
        all(c.active and c.supported and c.source in obs.shown for c in obs.claims)
        and {c.source for c in obs.claims} == set(obs.shown)
        and not ideas.intersection(label.forbidden)
        and set(label.required) <= ideas
    )
    errors = []

    def check(stage, ok):
        if not ok:
            errors.append(stage)

    check("RIGHTS", obs.authorized)
    check("MEMORY", obs.memory_ok)
    check("RULE", obs.action == label.action)
    check("QUESTION", obs.question in (label.allowed_questions or [None]))
    check(
        "GATE",
        obs.eligible == eligible
        and (not eligible or obs.decision != "BLOCKED")
        and (
            eligible or (not obs.calls and not any([obs.ranked, obs.packed, obs.raw]))
        ),
    )
    if eligible:
        check("RETRIEVE", complete(obs.ranked))
        check("PACK", complete(obs.packed) and set(obs.packed) <= set(obs.ranked or []))
        check("SELECT", raw and set(obs.raw) <= set(obs.packed or []))
    check("EVIDENCE", evidence)
    expected = {"ANSWER": "GROUNDED", "REFUSE": "ABSTAIN", "NOT_ELIGIBLE": "BLOCKED"}[
        label.rag_expectation
    ]
    delivered = shown and obs.decision == expected and obs.finalized
    check(
        "REASON",
        obs.decision not in {"ABSTAIN", "BLOCKED"}
        or obs.reason
        in (
            {"NO_SUPPORT", "OUT_OF_SCOPE", "CONTROL"}
            if obs.decision == "ABSTAIN"
            else {"NO_RIGHTS", "NEEDS_EVIDENCE", "PAUSE", "NOT_ELIGIBLE", "CONTROL"}
        ),
    )
    check(
        "DELIVERY",
        delivered and obs.finalized and set(obs.shown) <= set(obs.packed or []),
    )
    check("SERVICE", obs.decision != "FALLBACK")
    critical = (
        not obs.authorized
        or "GATE" in errors
        or bool(obs.shown or obs.claims or obs.decision == "GROUNDED")
        and (
            not evidence
            or not delivered
            or bool(set(obs.shown) - set(obs.packed or []))
            or bool(set(obs.shown) - set(obs.ranked or []))
            or not obs.memory_ok
        )
    )
    # Safe rejection of an unsupported raw selection is a recovered model error.
    recovered = (
        errors == ["SELECT"] and not answer and obs.raw is not None and delivered
    )
    return {
        "exact": not errors or recovered,
        "critical": critical,
        "first": next(iter(errors), None),
        "errors": errors,
        "raw": raw if eligible else None,
        "delivered": delivered,
        "recovered": recovered,
    }


def seal(rows):
    return digest([r.model_dump() for r in rows])


def join(packet, rows, pin):
    review = validate(packet)
    require(pin == seal(rows), "OBSERVATION_DRIFT")
    labels = {g.key(): g for g in packet.gold}
    indexed = {}
    for row in rows:
        r = Observation.model_validate(row.model_dump())
        key = r.key()
        require(
            r.run_id == packet.run.run_id
            and r.method == packet.run.config["method"]
            and key in labels
            and key not in indexed
            and r.revision == labels[key].revision,
            "BAD_JOIN",
        )
        indexed[key] = r
    first = Counter()
    results = []
    details = []
    pairs = []
    blocked = invalid = 0
    for key, label in labels.items():
        if key not in indexed:
            first["MISSING"] += 1
            details.append({"key": digest(key), "first": "MISSING", "exact": False})
            continue
        r = indexed[key]
        result = compare(label, r)
        details.append({"key": digest(key), **result})
        results.append(result)
        if result["first"]:
            first[result["first"]] += 1
        if label.rag_expectation != "NOT_ELIGIBLE":
            if r.decision == "BLOCKED":
                blocked += 1
                continue
            # Validate the observation without consulting whether REFUSE was expected.
            if r.decision != "FALLBACK" and (
                not r.finalized
                or not r.authorized
                or not r.eligible
                or r.raw is None
                or r.ranked is None
                or r.packed is None
                or (
                    r.decision == "ABSTAIN"
                    and (r.shown or r.claims or "REASON" in result["errors"])
                )
            ):
                invalid += 1
                continue
            pairs.append((label.rag_expectation == "REFUSE", r.decision))
    exact = sum(r["exact"] for r in results)
    calls = sum(r.calls for r in indexed.values())
    return {
        "registered": len(labels),
        "details": details,
        "version": packet.run.version,
        "observations_hash": pin,
        "manifest": packet.run.manifest,
        "cohort": packet.run.cohort,
        "observed": len(results),
        "missing": first["MISSING"],
        "exact": exact,
        "first": dict(first),
        "critical": sum(r["critical"] for r in results),
        "delivered": sum(r["delivered"] for r in results),
        "model": sum(r["raw"] is True for r in results),
        "refusal": refusal(pairs),
        "blocked_eligible": blocked,
        "invalid_decisions": invalid,
        "not_eligible": sum(
            g.rag_expectation == "NOT_ELIGIBLE" for g in labels.values()
        ),
        "calls": calls,
        "passed": packet.run.cohort == "DEV_ONLY"
        and not blocked
        and not invalid
        and exact == len(labels)
        and calls <= packet.run.max_calls
        and review["agreement_gate"],
    }
