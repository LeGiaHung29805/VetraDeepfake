"""Offline audit of the sealed L11 study. No live providers or credentials.

The public CSV reproduces the metrics. With --receipts, first verify the
separate private per-release ledgers, HTTP snapshots and operator timelines.
"""

import argparse
import csv
import io
import math
import random
import re
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from . import vee_owner_audit as owner
from .vee_context.evidence007 import screen_context
from .vee_context.owner_history import RELEASES as WINDOWS
from .vee_context.owner_plan import INITIAL as NEXT
from .vee_context.owner_series import PROTOCOL, require_complete
from .vee_context.pairs import digest, read, require

MANIFEST = "c751e320f905aa05d36210a8a814653511d426b864ab74e64dfcbff412fbb5da"
CLOSURE = "cda7933a134ee221be001f2d5e00db52a1e8dbcf03e75205e9fd786ddf7f06e4"
OUTPUT = Path("reports/vee-001-l11-latency.csv")
CSV_SHA = "788a6eec724a96e266f91db36d9ded8d8e7f6e92c97de58e8b138979767f836d"
PARTS = ("upload_ms", "open_ms", "worker_ms", "confirm_ms", "finish_ms")
FULL = "upload_to_finalize_ms"


def details(item, dense, proposal, case, calls, changed):
    # Only the new path after WRONG_STAGE differs from commit 1ea6937.
    # Do not use filter_q as a proxy. It also predates the operation guard.
    with patch.object(screen_context, "_title_boundary", return_value=None):
        _, before = screen_context.checked(item, dense, proposal)
    require(
        before.topics == changed.topics
        or (
            before.reason == "WRONG_STAGE"
            and not before.topics
            and len(changed.topics) == 1
        ),
        "UNEXPECTED_CHANGE",
    )
    if case["status"] != "FALLBACK":
        refs = {c.key: c.topic for c in item.pool}
        require(
            {refs[k] for k in case["sources"]} == set(changed.topics), "DECISION_DRIFT"
        )
    target = bool(re.search(r"\b(?:đá|đa|dạ), xem\b", item.row.probe))
    parts = case["parts"]
    require(
        set(parts) == set(PARTS) and all(0 < t < 60000 for t in parts.values()),
        "BAD_CLOCK",
    )
    residual = round(
        case["through_finalize_ms"] - sum(parts.values()) - case["client_ms"], 3
    )
    require(residual >= -0.005, "OVERLAPPING_CLOCKS")
    code = case["code"]
    emb, gen = (calls[code, k]["data"] for k in ("EMB", "G3"))
    return {
        "boundary": int(target),
        "before_reason": before.reason,
        "before_sources": len(before.topics),
        **{k: parts[k] for k in PARTS},
        "other_ms": residual,
        "embed_reuse": int(emb["reuse"]),
        "select_reuse": int(gen["reuse"]),
        "embed_net_ms": emb["network_ms"],
        "select_net_ms": gen["network_ms"],
        "embed_tokens": emb["usage"]["input"],
        "select_tokens": gen["usage"]["input"],
    }


def windows():
    top = read(NEXT / "series.json")
    require(digest(top) == MANIFEST, "PLAN_CHANGED")
    sealed = read(NEXT / "closed.json")
    require(
        digest(sealed) == CLOSURE
        and sealed["pin"] == MANIFEST
        and read(NEXT / "started.json") == {"pin": MANIFEST},
        "CLOSURE_CHANGED",
    )
    rows = []
    billed = 0
    trace_ids = set()
    for name, seal in zip(WINDOWS, sealed["windows"], strict=True):
        root = NEXT / name
        plan = read(root / "plan.json")
        require_complete(root, plan)
        proof = owner.Proof(
            root,
            top["pins"][name],
            plan["catalog"],
            plan["gold"],
            plan["run"],
            seal,
            name.upper(),
        )
        part, index_fee = owner.reconcile(proof, details=details)
        report = read(root / "overview.json")
        trace_ids.update(r["trace_id"] for r in report["case_traces"])
        require(index_fee % 2 == 0, "INDEX_COST")
        totals = read(root / "closed.json")
        print(name, "index tokens", index_fee // 2, "HTTP requests", totals["requests"])
        billed += index_fee
        rows.extend(part)
    require(len(trace_ids) == len(rows) == PROTOCOL["case_count"], "DUPLICATE_TRACE")
    print("index tenths of micro-USD", billed)
    return owner.table(rows)


def ratio(a, b):
    return round(100 * a / b, 4) if b else None


def score(rows, *, prior=False):
    """The positive class is a refusal. Fallback is never scored as a correct answer."""
    tp = fp = fn = tn = errors = 0
    for r in rows:
        wanted = int(r["expected_sources"]) == 0
        if r["decision"] == "FALLBACK" and not prior:
            errors += 1
            fn += int(wanted)
            continue
        refused = int(r["before_sources"]) == 0 if prior else r["decision"] == "ABSTAIN"
        if wanted and refused:
            tp += 1
        elif wanted:
            fn += 1
        elif refused:
            fp += 1
        else:
            tn += 1
    return {
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "TN": tn,
        "errors": errors,
        "precision": ratio(tp, tp + fp),
        "recall": ratio(tp, tp + fn),
    }


def p95(rows):
    return owner.percentile([float(r[FULL]) for r in rows], 0.95)


def intervals(rows):
    clusters = defaultdict(list)
    for r in rows:
        clusters[r["case"][0], r["stage"]].append(r)
    groups = list(clusters.values())
    require(len(groups) == 9 and all(len(g) == 6 for g in groups), "BAD_CLUSTERS")
    rng = random.Random(30122611)
    samples = defaultdict(list)
    for _ in range(10000):
        subset = [r for g in rng.choices(groups, k=len(groups)) for r in g]
        result = score(subset)
        for key in ("precision", "recall"):
            if result[key] is not None:
                samples[key].append(result[key])
        samples["p95_ms"].append(p95(subset))
    return {
        key: [owner.percentile(items, q) for q in (0.025, 0.975)]
        for key, items in samples.items()
    }


def validate(rows):
    expected = [w.upper() + f"{i:02}" for w in WINDOWS for i in range(1, 19)]
    require([r["case"] for r in rows] == expected, "SAMPLE_CHANGED")
    for r in rows:
        require(
            r["stage"] in owner.STAGES
            and r["decision"] in {"ABSTAIN", "GROUNDED", "FALLBACK"}
            and (r["decision"] == "GROUNDED") == (int(r["sources"]) > 0)
            and math.isfinite(float(r[FULL]))
            and 0 < float(r["client_ms"]) < float(r[FULL])
            and abs(
                sum(float(r[k]) for k in (*PARTS, "other_ms", "client_ms"))
                - float(r[FULL])
            )
            < 0.005,
            "BAD_MEASUREMENT",
        )
        require(
            int(r["input_tokens"]) == int(r["embed_tokens"]) + int(r["select_tokens"])
            and int(r["tenths_micro_usd"])
            == 2 * int(r["embed_tokens"])
            + 3 * int(r["select_tokens"])
            + 25 * int(r["output_tokens"]),
            "COST_CHANGED",
        )
    for w in WINDOWS:
        for stage in owner.STAGES:
            group = [
                r
                for r in rows
                if r["case"].startswith(w.upper()) and r["stage"] == stage
            ]
            require(
                len(group) == 6
                and sum(int(r["expected_sources"]) == 0 for r in group) == 3
                and sum(int(r["boundary"]) for r in group) == 1,
                "GROUP_DRIFT",
            )


def summary(rows):
    validate(rows)
    for w in ("A", "B", "C", ""):
        batch = [r for r in rows if r["case"].startswith(w)]
        result = score(batch)
        full = [float(r[FULL]) for r in batch]
        print(
            w or "all",
            len(batch),
            result,
            "P50/P95/max",
            owner.percentile(full, 0.5),
            p95(batch),
            max(full),
            "under 3s",
            sum(x < 3000 for x in full),
            "exact",
            sum(int(r["delivered_exact"]) for r in batch),
        )
    print("pre-L11 offline", score(rows, prior=True))
    print(
        "paired changes",
        [r["case"] for r in rows if r["before_sources"] != r["offline_sources"]],
    )
    print("cluster 95%", intervals(rows))
    print("reasons", dict(Counter(r["reason"] for r in rows)))
    for field in (
        *PARTS,
        "other_ms",
        "embed_net_ms",
        "select_net_ms",
        "client_ms",
        FULL,
    ):
        print(field, owner.times([float(r[field]) for r in rows]))
    for field in (
        "embed_reuse",
        "select_reuse",
        "expected_sources",
        "sources",
        "dense5_all",
        "shortlist_all",
        "model_exact",
        "delivered_exact",
        "embed_tokens",
        "select_tokens",
        "output_tokens",
        "tenths_micro_usd",
    ):
        values = [int(r[field]) for r in rows if r[field] != ""]
        print(field, sum(values), "n", len(values))
    print("exploratory gates", "PASS" if passes(rows) else "FAIL")


def passes(rows):
    """All registered cases, strict latency boundary, no unsupported answers."""
    limits = PROTOCOL["thresholds"]
    result = score(rows)
    return (
        len(rows) == PROTOCOL["case_count"]
        and not result["errors"]
        and (result["precision"] or 0) >= limits["precision_min"] * 100
        and (result["recall"] or 0) >= limits["recall_min"] * 100
        and p95(rows) < limits["pipeline_p95_ms_lt"]
        and all(int(r["delivered_exact"]) for r in rows if r["decision"] == "GROUNDED")
    )


def diagnostic_table(name, expected):
    path = OUTPUT.with_name("vee-001-l11-" + name + ".csv")
    raw = path.read_text(encoding="utf8")
    require(sha256(raw.encode()).hexdigest() == expected, "DIAGNOSTIC_CHANGED")
    return list(csv.DictReader(io.StringIO(raw)))


def diagnostics():
    """Local component measurements only, excluded from live AI results."""
    from statistics import median

    rows = diagnostic_table(
        "local", "71d84551252b525ea9ee8816c715d7856341a854041603454f8358660f8f1975"
    )
    require(len(rows) == 72, "INCOMPLETE_LOCAL")
    for config in ("before", "after", "bounded"):
        run = [r for r in rows if r["config"] == config]
        require(
            {(int(r["run"]), int(r["position"])) for r in run}
            == {(n, i) for n in range(1, 5) for i in range(1, 7)}
            and all(
                abs(
                    float(r["local_ms"])
                    + float(r["test_lookup_ms"])
                    - float(r["through_ms"])
                )
                < 0.002
                and bool(r["readiness_ms"]) == (r["position"] == "1")
                for r in run
            ),
            "LOCAL_CLOCK_CHANGED",
        )
        for key in ("readiness_ms", "decode_ms", "local_ms"):
            ms = [float(r[key]) for r in run if r[key]]
            print(
                "local only",
                config,
                key,
                len(ms),
                round(median(ms), 3),
                owner.percentile(ms, 0.95),
            )
    trials = diagnostic_table(
        "decode", "ad88376b18a659d589adfc4a807f1e00ed438a7d18d6e0b392cd0b0a185d73dc"
    )
    require(len(trials) == 64, "INCOMPLETE_DECODE")
    for threads in range(1, 5):
        run = [r for r in trials if int(r["threads"]) == threads]
        require(
            {int(r["repetition"]) for r in run} == set(range(1, 17)), "INCOMPLETE_ARM"
        )
        ms = [float(r["decode_ms"]) for r in run]
        print(
            "decode", threads, len(ms), round(median(ms), 3), owner.percentile(ms, 0.95)
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--receipts",
        action="store_true",
        help="Also require original private snapshots",
    )
    args = parser.parse_args()
    text = OUTPUT.read_text(encoding="utf8")
    require(sha256(text.encode("utf8")).hexdigest() == CSV_SHA, "PUBLIC_REPORT_CHANGED")
    if args.receipts:
        require(text == windows(), "SNAPSHOTS_CHANGED")
    diagnostics()
    summary(list(csv.DictReader(io.StringIO(text))))


if __name__ == "__main__":
    main()
