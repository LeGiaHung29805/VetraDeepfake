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


def d07(label):
    from .vee_wave2_load import CODES, ORDER

    require(label.isascii() and label.isalnum(), "BAD_LABEL")
    root = Path("artifacts") / ("d07-" + label)
    require(
        read(root / "plan.json")
        == {"order": list(ORDER), "codes": list(CODES), "clients": 4, "cycles": 10},
        "LOAD_PLAN",
    )
    result = []
    seen = set()
    for i, workers in enumerate(ORDER):
        folder = root / str(i)
        require(not (folder / "failed.json").exists(), "FAILED_ROUND")
        data = read(folder / "samples.json")
        summary = read(folder / "summary.json")
        require(
            summary["workers"] == workers
            and summary["n"] == len(data) == 840
            and not summary["errors"]
            and summary["clients"] == 4
            and summary["codes"] == list(CODES)
            and summary["throughput"] > 0,
            "LOAD_COVERAGE",
        )
        drains = []
        for cycle in range(10):
            rows = read(folder / f"cycle-{cycle + 1}.json")
            require(
                data[84 * cycle : 84 * (cycle + 1)] == rows
                and [r["case"] for r in rows] == [c for c in CODES for _ in range(4)],
                "LOAD_ORDER",
            )
            for offset in range(0, 84, 4):
                batch = rows[offset : offset + 4]
                drains.append(
                    (max(r["ended"] for r in batch) - max(r["admitted"] for r in batch))
                    * 1000
                )
        times = [r["ms"] for r in data]
        require(
            min(times) > 0
            and all(
                summary[f"p{q}"] == percentile(times, q / 100) for q in (50, 95, 99)
            )
            and summary["worker_wait_p95_ms"]
            == percentile([r["wait_ms"] for r in data], 0.95)
            and summary["drain_p95_ms"] == percentile(drains, 0.95)
            and summary["empty_polls"] == sum(r["empty_polls"] for r in data),
            "LOAD_MISMATCH",
        )
        seen.update(r["id"] for r in data)
        result.append({k: v for k, v in summary.items() if k != "codes"})
    require(len(seen) == 5040, "DUPLICATE_LOAD")
    return result


def timing(pin):
    """Compare the client clock with 008 phases, keeping index calls separate."""
    from .vee_context.eval_v2 import lighthouse as study

    total = study.review(pin)
    values = {}
    costs = {}
    clusters = []
    traces = set()
    differences = Counter()
    for name in study.WINDOWS:
        folder = study.NEXT / name
        gold = read(folder / "referee/gold.json")
        calls = study.owner_series.receipts(folder, read(folder / "plan.json")["run"])
        for r in calls:
            kind = r["step"] if r["data"]["id"] in gold else "INDEX"
            costs.setdefault(kind, Counter()).update(
                study.audit.metered(r["step"], r["data"]["usage"])
            )
        groups = {s: [] for s in study.STAGES}
        for code, expected in gold.items():
            case = read(folder / "cases" / (code + ".json"))
            traces.add(case["trace"]["trace_id"])
            steps = study.audit.steps_for(case)
            _, server = study.audit.check_provider(
                code, case, {(r["data"]["id"], r["step"]): r for r in calls}, steps
            )
            clocks = {
                **case["parts"],
                "lookup_ms": case["client_ms"],
                "total_ms": case["through_finalize_ms"],
            }
            for key, ms in clocks.items():
                require(ms >= 0, "NEGATIVE_TIMER")
                values.setdefault(key, []).append(ms)
            for phase, ms in server.items():
                values.setdefault("trace_" + phase, []).append(ms)
            record = read(folder / "results" / (code + ".json"))
            if case["status"] != "FALLBACK" and bool(expected) != bool(case["sources"]):
                differences[record["reason"]] += 1
            groups[case["stage"]].append((not expected, case["status"]))
        clusters.extend(groups.values())
    require(len(traces) == 54 and all(len(c) == 6 for c in clusters), "TRACE_COVERAGE")
    require(
        sum(costs.values(), Counter()) == total["tokens_and_cost"], "METER_MISMATCH"
    )
    counts = [study.refusal(c) for c in clusters]
    intervals = {}
    for metric, error in (("precision", "FP"), ("recall", "FN")):
        groups = [(c["TP"], c["TP"] + c[error]) for c in counts]
        intervals[metric] = ci(groups) if all(b for a, b in groups) else None
    return {
        "times": {
            key: [len(v), percentile(v, 0.5), percentile(v, 0.95)]
            for key, v in values.items()
        },
        "costs": costs,
        "ci95": intervals,
        "disagreements": differences,
    }


if __name__ == "__main__":
    import sys

    cmd = sys.argv[1]
    if cmd == "d07":
        output = d07(sys.argv[2])
    elif cmd == "timing":
        output = timing(sys.argv[2])
    else:
        output = m11() if cmd == "m11" else summarize(cmd)
    print(json.dumps(output, indent=2))
