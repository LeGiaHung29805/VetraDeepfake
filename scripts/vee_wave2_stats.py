"""Offline companion statistics. No clients, generation or credential access."""

import json
from collections import Counter
from pathlib import Path
from random import Random

from . import vee_wave2_retrieval as lab
from .vee_context.grounding.consensus import UNSAFE_FOCUS
from .vee_context.pairs import digest, fold, read, require
from .vee_context.score import percentile


def ci(groups):
    rng = Random(31122671)
    draws = []
    for _ in range(10000):
        sample = rng.choices(groups, k=len(groups))
        draws.append(sum(a for a, b in sample) / sum(b for a, b in sample))
    return [percentile(draws, 0.025), percentile(draws, 0.975)]


def paired(predictions, gold, questions):
    baseline = predictions["R0/Q1/K0"]
    challenger = predictions["R4/Q1/K0"]
    groups = {}
    changes = Counter()
    changes_same_gate = Counter()
    skipped = []
    for q in questions:
        target = set(gold[q.ref])
        if not target:
            continue
        old = set(baseline[q.ref][1]) == target
        new = set(challenger[q.ref][1]) == target
        blocked = bool(UNSAFE_FOCUS.search(fold(q.probe)))
        if blocked:
            skipped.append(q.ref)
        groups.setdefault(q.group, []).append(int(new) - int(old))
        changes[f"{int(old)}->{int(new)}"] += 1
        changes_same_gate[f"{int(old)}->{int(new and not blocked)}"] += 1
    values = [(sum(rows), len(rows)) for rows in groups.values()]
    return {
        "paired": dict(changes),
        "clusters": len(groups),
        "held_out": False,
        "ci95_exploratory": ci(values),
        "legacy_skips": skipped,
        "paired_same_guard": dict(changes_same_gate),
        "release": False,
    }


def summarize(pin):
    predictions = lab.predict(lab.vectors(pin))
    labels = read(lab.HOME / "gold.json")
    cards, questions = lab.inputs()
    ledger = lab.owner_series.receipts(lab.HOME, lab.RUN)
    require(
        len(ledger) == len({r["wire"] for r in ledger})
        and all(r["paid"] is not None for r in ledger),
        "MISSING_BILL",
    )
    results = lab.evaluate(predictions, labels)
    by_wire = {r["wire"]: r for r in ledger}

    def cost(texts):
        calls = [by_wire[lab.wire_id("EMB", lab.embedding(t))] for t in set(texts)]
        tokens = sum(c["data"]["usage"]["input"] for c in calls)
        return {
            "inputs": len(calls),
            "tokens": tokens,
            "micro_usd": tokens / 5,
            "p95_ms": percentile([r["data"]["elapsed_ms"] for r in calls], 0.95),
        }

    index = {
        m: cost([lab.document(t, s) for _, t, s in lab.chunks(cards, m)])
        for m in lab.MODES
    }
    return {
        "methods": results,
        "comparison": paired(predictions, labels, questions),
        "index": index,
        "input": digest(read(lab.HOME / "input.json")),
        "overall": cost(lab.prepare(cards, questions)),
    }


def m11():
    path = Path("artifacts/vee-risk")
    by_id = {key: [] for key in ("00", "01", "10", "11")}
    for folder, expected in [("ev2main", 12), ("ev2extra", 6)]:
        rows = read(path / folder / "summary.json")
        require(
            len(rows) == expected
            and len({(r["config"], r["round"]) for r in rows}) == expected,
            "INCOMPLETE",
        )
        for row in rows:
            by_id[row["config"]].append(row)
    require([len(v) for v in by_id.values()] == [3, 3, 6, 6], "UNBALANCED")
    return {
        k: {
            "pass": sum(r["pass"] for r in rows),
            "delta": [r["delta_pct"] for r in rows],
        }
        for k, rows in by_id.items()
    }


if __name__ == "__main__":
    import sys

    print(
        json.dumps(m11() if sys.argv[1] == "m11" else summarize(sys.argv[1]), indent=2)
    )
