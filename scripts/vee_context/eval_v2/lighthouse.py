"""VT05 / VT08. Lock new labels before dispatch, reconcile the one live run offline."""

import json
import sys
from collections import Counter
from pathlib import Path

from scripts import vee_owner_audit as audit

from .. import owner_fields, owner_series
from ..owner_plan import NEXT, STAGES
from ..pairs import digest, exclusive, kappa, read, require
from ..score import percentile
from .grade import refusal, thresholds

WINDOWS = owner_series.WINDOWS
JUDGES = ("luna", "astra")


def adjudicate(votes, answers):
    require(
        len(votes) == 2 and votes[0].keys() == votes[1].keys() == set(WINDOWS),
        "RATER_COVERAGE",
    )
    totals = Counter()
    gold = {}
    decisions = [[], []]
    for wave in WINDOWS:
        data = read(NEXT / wave / "catalog.json")
        stages = {q["code"]: q["stage"] for q in data["questions"]}
        allowed = {c["topic"]: c["stage"] for c in data["cards"]}
        require(
            len(stages) == 18 and all(set(v[wave]) == set(stages) for v in votes),
            "MISSING_VOTE",
        )
        merged = {}
        counts = Counter()
        for key, stage in stages.items():
            pair = [v[wave][key] for v in votes]
            for i, ids in enumerate(pair):
                require(
                    isinstance(ids, list)
                    and len(ids) == len(set(ids)) <= 3
                    and all(allowed.get(t) == stage for t in ids),
                    "INVALID_VOTE",
                )
                decisions[i].append(bool(ids))
            if set(pair[0]) == set(pair[1]):
                merged[key] = pair[0]
            else:
                verdict = answers.get(key)
                require(
                    verdict and verdict["reason"] and verdict["topics"] in pair,
                    "NEEDS_ADJUDICATION",
                )
                merged[key] = verdict["topics"]
                totals["arbitrated"] += 1
            counts[stage, bool(merged[key])] += 1
        require(
            all(counts[s, b] == 3 for s in STAGES for b in (True, False)), "BALANCE"
        )
        gold[wave] = merged
    require(len(answers) == totals["arbitrated"], "EXTRA_ARBITRATION")
    return gold, {
        "agreement": 54 - len(answers),
        "kappa": kappa(*decisions),
        "raters": [digest(v) for v in votes],
        "verdicts": digest(answers),
        "gold": digest(gold),
    }


def freeze():
    votes = [read(Path("artifacts") / (name + ".json")) for name in JUDGES]
    gold, summary = adjudicate(votes, read(Path("artifacts/adjudication.json")))
    require(summary["kappa"] >= 0.8, "RATER_MISMATCH")
    for wave, labels in gold.items():
        exclusive(NEXT / wave / "referee/gold.json", labels)
    exclusive(NEXT / "agreement.json", summary)
    print(summary)
    owner_series.freeze_series()


def metrics(rows, registered):
    times = [r["upload_to_finalize_ms"] for r in rows]
    result = refusal([(not r["expected_sources"], r["decision"]) for r in rows])
    result.update(
        registered=registered,
        observed=len(rows),
        p50_ms=percentile(times, 0.50),
        p95_ms=percentile(times, 0.95),
        max_ms=max(times, default=None),
        under_3s=sum(t < 3000 for t in times),
        delivered=sum(r["delivered_exact"] for r in rows),
        model=sum(r["model_exact"] for r in rows),
        unsupported=sum(
            r["decision"] == "GROUNDED" and not r["delivered_exact"] for r in rows
        ),
    )
    result["thresholds"] = thresholds(result)
    result["rg08"] = result["thresholds"] and not result["unsupported"]
    result["changed"] = sum(r["v8_exact"] != r["offline_exact"] for r in rows)
    result["dense5_all"] = sum(r["dense5_all"] or 0 for r in rows)
    result["positive_sources"] = sum(bool(r["expected_sources"]) for r in rows)
    return result


def review(pin):
    top = owner_series.verified_after_close(pin)
    closed = read(NEXT / "closed.json")
    require(closed["pin"] == pin and len(closed["windows"]) == 3, "UNSEALED")
    all_rows = []
    calls = []
    for wave, seal in zip(WINDOWS, closed["windows"], strict=True):
        root = NEXT / wave
        plan = read(root / "plan.json")
        owner_series.require_complete(root, plan)
        proof = audit.Proof(
            root,
            top["pins"][wave],
            plan["catalog"],
            plan["gold"],
            plan["run"],
            seal,
            wave.upper(),
        )
        prior = {}

        def compare(item, case, unused, previous, changed, prior=prior):
            prior[item.row.ref] = set(previous.topics)
            return {}

        rows, _ = audit.reconcile(
            proof,
            details=compare,
            selection=owner_fields.current,
            comparison_key="filter_timeline",
        )
        labels = read(root / "referee/gold.json")
        for row, q in zip(rows, read(root / "catalog.json")["questions"], strict=True):
            row["v8_exact"] = prior[q["code"]] == set(labels[q["code"]])
        calls.extend(owner_series.receipts(root, plan["run"]))
        all_rows.extend(rows)
    require(len({r["wire"] for r in calls}) == 162, "DUPLICATE")
    stages = {s: metrics([r for r in all_rows if r["stage"] == s], 18) for s in STAGES}
    result = metrics(all_rows, 54)
    result["stage_gate"] = all(
        r["precision"] is not None
        and r["precision"] >= 95
        and r["recall"] is not None
        and r["recall"] >= 90
        for r in stages.values()
    )
    result["stages"] = stages
    result["paired"] = dict(
        Counter(f"{int(r['v8_exact'])}->{r['offline_exact']}" for r in all_rows)
    )
    result["tokens_and_cost"] = dict(
        sum(
            (Counter(audit.metered(r["step"], r["data"]["usage"])) for r in calls),
            Counter(),
        )
    )
    result["receipts"] = len(calls)
    result["trace_events"] = sum(
        len(audit.steps_for(read(f)))
        for w in WINDOWS
        for f in (NEXT / w / "cases").glob("*.json")
    )
    return result


if __name__ == "__main__":
    if sys.argv[1:] == ["freeze"]:
        freeze()
    elif len(sys.argv) == 3 and sys.argv[1] == "review":
        print(json.dumps(review(sys.argv[2]), indent=2))
    else:
        raise SystemExit("freeze | review SERIES_SHA")
