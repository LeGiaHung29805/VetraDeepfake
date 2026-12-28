"""Aggregate only a verified sequence of LIVE receipts. No outbound operations."""

import math
import sqlite3
from collections import Counter

from ..pairs import digest, read, require
from ..provider import decode
from .plan import BUDGET, HOME, RUN, choose, registry
from .runtime import ARMS, charge


def percentile(xs, q):
    return round(sorted(xs)[math.ceil(len(xs) * q) - 1], 3) if xs else None


def stats(rows):
    data = [r["data"] for r in rows]
    known = [r for r in rows if r["paid"] is not None]
    timing = {}
    for field in ("network_ms", "ready_ms", "loopback_ms", "post_ms", "connect_ms"):
        samples = [d[field] for d in data if d.get(field) is not None]
        timing[field] = {
            "count": len(samples),
            "p50": percentile(samples, 0.50),
            "p95": percentile(samples, 0.95),
        }
    good = sum(d["on_time"] for d in data)
    valid = sum(d["valid"] for d in data)
    complete = len(data) == 20 and all(d["turn"] for d in data)
    return {
        "n": len(data),
        "valid": valid,
        "on_time": good,
        "two_sources": sum(d["required"] == 2 for d in data),
        "both_on_time": sum(d["required"] == 2 and d["on_time"] for d in data),
        "failures": dict(
            Counter(d.get("error", "LATE_LOCAL") for d in data if not d["on_time"])
        ),
        "sockets_reused": sum(bool(d.get("reuse")) for d in data),
        "known_micro_usd": sum(r["paid"] for r in known),
        "usage_unknown": len(data) - len(known),
        "tokens": {
            k: sum(r["data"]["usage"][k] for r in known) for k in ("input", "output")
        },
        "timing": timing,
        "pass": (
            good >= 19
            and timing["ready_ms"]["p95"] < 3000
            and timing["loopback_ms"]["p95"] < 3000
        )
        if complete
        else None,
    }


def validate(rows, planned, run):
    require(0 < len(rows) <= len(planned), "BAD_SIZE")
    for r, c in zip(rows, planned):
        d = r["data"]
        require(
            r["run"] == run
            and r["task"] == c.key
            and r["wire"] == d["wire"] == c.wire
            and r["step"] == c.case.step
            and r["hold"] == c.hold
            and r["done"]
            and r["state"] in {"REJECTED", "UNKNOWN_SENT", "SUCCEEDED"}
            and d["kind"] == "LIVE"
            and d["arm"] == c.arm
            and d["model"] == c.model
            and d["group"] == c.case.group
            and d["turn"] == c.case.turn
            and d["required"] == c.case.required,
            "BAD_RECEIPT",
        )
        expected = d["valid"] and not d["deadline_hit"] and d["ready_ms"] < 3000
        require(
            (d["result"] == "ACCEPTED") == expected == (r["state"] == "SUCCEEDED")
            and d["on_time"] == (expected and d["loopback_ms"] < 3000)
            and (not expected or (d.get("proof") and "error" not in d)),
            "BAD_OUTCOME",
        )
        if r["paid"] is not None:
            u = d["usage"]
            require(r["paid"] == charge(c.model, u["input"], u["output"]), "BAD_COST")
    require(sum(r["hold"] for r in rows) <= BUDGET, "BUDGET")


def results(rows):
    pilot, arms = registry()
    chosen = choose(rows[:24]) if len(rows) >= 24 else None
    planned = pilot + (arms[chosen] if chosen else [])
    require(0 < len(rows) <= len(planned), "BAD_SIZE")
    for r, c in zip(rows, planned):
        d = r["data"]
        require(
            r["run"] == RUN
            and r["task"] == c.key
            and r["wire"] == d["wire"] == c.wire
            and r["step"] == "G4a"
            and r["hold"] == c.hold
            and r["done"]
            and d["kind"] == "LIVE"
            and d["arm"] == c.arm
            and d["model"] == c.model
            and d["group"] == c.case.group
            and d["turn"] == c.case.turn
            and d["required"] == len(c.case.cards),
            "BAD_RECEIPT",
        )
        expected = d["valid"] and not d["deadline_hit"] and d["ready_ms"] < 3000
        require(
            (d["result"] == "ACCEPTED") == expected == (r["state"] == "SUCCEEDED")
            and d["on_time"] == (expected and d["loopback_ms"] < 3000)
            and (not expected or (d.get("proof") and "error" not in d)),
            "BAD_OUTCOME",
        )
        if r["paid"] is not None:
            u = d["usage"]
            require(r["paid"] == charge(c.model, u["input"], u["output"]), "BAD_COST")
    require(sum(r["hold"] for r in rows) <= BUDGET, "BUDGET")
    final = rows[24:]
    by_round = [stats([r for r in final if r["data"]["turn"] == n]) for n in (1, 2, 3)]
    reliable = Counter(r["data"]["group"] for r in final if r["data"]["on_time"])
    return {
        "run": RUN,
        "cohort": "DEV_ONLY",
        "receipts": digest(rows),
        "pilot": {
            k: stats([r for r in rows[:24] if r["data"]["arm"] == k]) for k in ARMS
        },
        "chosen": chosen,
        "rounds": by_round,
        "overall": stats(final),
        "total": stats(rows),
        "all_three": sum(n == 3 for n in reliable.values()),
        "gate": all(r["pass"] for r in by_round) if len(final) == 60 else None,
    }


def receipts(home, run):
    uri = (home / "outbox.sqlite3").resolve().as_uri() + "?mode=ro"
    db = sqlite3.connect(uri, uri=True)
    db.row_factory = sqlite3.Row
    try:
        pin = digest(read(home / "plan.json"))
        require(
            db.execute("SELECT pin FROM runs WHERE run=?", (run,)).fetchone()[0] == pin,
            "PLAN_CHANGED",
        )
        rows = [
            dict(r) | {"data": decode(r["data"].encode())}
            for r in db.execute(
                "SELECT * FROM calls WHERE run=? ORDER BY rowid", (run,)
            )
        ]
        return rows
    finally:
        db.close()


def checked():
    rows = receipts(HOME, RUN)
    if len(rows) > 24:
        require(
            read(HOME / "selected.json")
            == {
                "arm": choose(rows[:24]),
                "pilot": digest(rows[:24]),
                "pin": digest(read(HOME / "plan.json")),
            },
            "SELECTION_CHANGED",
        )
    return results(rows)


def report():
    import json

    print(json.dumps(checked(), indent=2))
