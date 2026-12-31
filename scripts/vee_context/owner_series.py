"""Precommit three disjoint 18-case releases before any model call.

A study gets one immutable envelope, three isolated databases and three
independent durable outboxes. Only freeze_series reads the sealed labels.
"""

from .evidence007 import study
from .latency.report import receipts
from .owner_history import SPENT, TIMELINE_SEAL, ensure_open
from .owner_plan import LIMITS, NEXT, Catalog, batch_inputs, compile_plan
from .pairs import check_groups, digest, exclusive, fingerprint, read, require

WINDOWS = ("ga", "gb", "gc")
# Only these three ordered catalogs share the new grant with VT06.
AUTHORIZED_CATALOGS = (
    "861bcc67c0796600794372f7a841e275a1f26e93bb62daf5552ee659dabbe889",
    "6d3674740faf00a596a15706c1baaba9bd0255284122b304812963a4757d4cb2",
    "3848c1066e3d0d8af808b876c53759d34effdbea12f1b87ad7ac15b972858fd0",
)
PROTOCOL = {
    "seed": 31122671,
    "parent": TIMELINE_SEAL,
    "candidate": "70bfa3995ab6f6d182827f51bb8f6ea2d2b7afa2",
    "baseline": "911734e",
    "authorization_micro_usd": 120000,
    "judges": ["gpt-5.6-luna", "gpt-6.3-astra"],
    "thresholds": {
        "pipeline_p95_ms_lt": 3000,
        "precision_min": 0.95,
        "recall_min": 0.90,
    },
    "releases": list(WINDOWS),
    "conditions": "three fresh HTTPS/DB runs, one owner at a time, first case included",
    "case_count": 54,
    "denominator": "all registered, any missing observation, failure or unresolved output blocks success",
    "per_window": LIMITS,
    "uncertainty": "resample nine interface clusters with replacement, percentile interval, 10000 draws",
}


def no_overlap(catalogs, plans):
    require(len(catalogs) == len(plans) == len(WINDOWS), "BATCH_COUNT")
    questions = [q for c in catalogs for q in c.questions]
    cards = [x for c in catalogs for x in c.cards]
    wires = [w for p in plans for options in p["allow"].values() for w in options]
    require(
        len({q.ref for q in questions})
        == len({fingerprint(q.probe) for q in questions})
        == 54
        and len({c.topic for c in cards})
        == len({c.key for c in cards})
        == len({fingerprint(c.title) for c in cards})
        == 54
        and len({fingerprint(v) for c in catalogs for v in c.interfaces.values()}) == 9
        and len(set(wires)) == len(wires) == 432,
        "SERIES_OVERLAP",
    )
    check_groups(
        [
            {"text": q.probe, "family": name, "groups": [name], "split": name}
            for name, catalog in zip(("dev", "pilot", "test"), catalogs, strict=True)
            for q in catalog.questions
        ]
    )
    for p in plans:
        require(
            p["history"] == plans[0]["history"]
            and all(p[k] == v for k, v in LIMITS.items())
            and p["reserved_max"] <= LIMITS["budget"],
            "PLAN_DRIFT",
        )


def envelope(catalogs, plans):
    no_overlap(catalogs, plans)
    fresh = tuple(p.get("catalog") for p in plans) == AUTHORIZED_CATALOGS and all(
        p.get("history", {}).get("parent") == TIMELINE_SEAL for p in plans
    )
    remaining = min(
        PROTOCOL["authorization_micro_usd"], len(WINDOWS) * LIMITS["budget"]
    )
    if fresh:
        require(sum(p["reserved_max"] for p in plans) <= 41623, "SERIES_BUDGET")
    else:
        remaining -= SPENT
    require(sum(p["reserved_max"] for p in plans) <= remaining, "SERIES_BUDGET")
    return {
        "protocol": PROTOCOL,
        "pins": {w: digest(p) for w, p in zip(WINDOWS, plans, strict=True)},
        "reserved_max": sum(p["reserved_max"] for p in plans),
        "budget": remaining,
    }


def freeze_series():
    # Reject a lab directory that would collide with an archived 007 cohort
    # before committing any multi-window manifests.
    for name in (NEXT.name, *WINDOWS):
        study.require_open(name)
    require(
        not any(
            (NEXT / k).exists()
            for k in (
                "plan.json",
                "started.json",
                "closed.json",
                "series.json",
                "outbox.sqlite3",
            )
        ),
        "ALREADY_STARTED",
    )
    catalogs = []
    plans = []
    for wave in WINDOWS:
        root = NEXT / wave
        catalog, gold = batch_inputs(root)
        catalogs.append(catalog)
        plans.append(compile_plan(catalog, gold))
    top = envelope(catalogs, plans)
    for wave, plan in zip(WINDOWS, plans, strict=True):
        exclusive(NEXT / wave / "plan.json", plan)
    exclusive(NEXT / "series.json", top)
    print("series", digest(top), "max micro USD", top["reserved_max"])


def verified(pin):
    ensure_open(pin)
    return verified_after_close(pin)


def verified_after_close(pin):
    """Read-only evidence check. Never use this function to authorize a dispatch."""
    top = read(NEXT / "series.json")
    require(pin == digest(top) and not (NEXT / "plan.json").exists(), "SERIES_CHANGED")
    plans = [read(NEXT / name / "plan.json") for name in WINDOWS]
    catalogs = [
        Catalog(read(NEXT / name / "catalog.json"), expected=p["catalog"])
        for name, p in zip(WINDOWS, plans, strict=True)
    ]
    require(top == envelope(catalogs, plans), "SERIES_CHANGED")
    return top


def require_complete(root, plan):
    """Never advance through a halt, 429, uncertain send or missing case."""
    closed = read(root / "closed.json")
    current = receipts(root, plan["run"])
    require(
        closed["adapter"] == "GEMINI"
        and closed["cases"] == 18
        and digest(current) == closed["receipts"]
        and not closed["outbox"]["halt"]
        and closed["outbox"]["held"] == 0
        and closed["outbox"]["states"] == {"SUCCEEDED": 54}
        and len(current)
        == len(plan["allow"])
        == len({r["wire"] for r in current})
        == 54
        and {r["data"]["id"] + "/" + r["step"] for r in current} == set(plan["allow"])
        and all(
            r["state"] == "SUCCEEDED"
            and r["paid"] is not None
            and r["data"]["kind"] == "LIVE"
            and r["wire"] in plan["allow"][r["data"]["id"] + "/" + r["step"]]
            for r in current
        ),
        "PREDECESSOR_INCOMPLETE",
    )


def resolve(pin, wave):
    require(wave in WINDOWS and not (NEXT / "closed.json").exists(), "CLOSED_COHORT")
    top = verified(pin)
    for prev in WINDOWS[: WINDOWS.index(wave)]:
        root = NEXT / prev
        require_complete(root, read(root / "plan.json"))
    return NEXT / wave, top["pins"][wave]


if __name__ == "__main__":
    freeze_series()
