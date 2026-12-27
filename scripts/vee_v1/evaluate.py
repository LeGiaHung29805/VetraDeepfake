"""Split, calibrate on dev, lock, then evaluate once on a separate wording set."""

import argparse
import csv
import json
import math
import statistics
from collections import Counter
from pathlib import Path

from backend.app.vee.guide_search import decide, rank
from scripts.vee_rag_index import digest, save
from scripts.vee_v1.data import GUIDE, QUESTIONS, read_questions, run_dir
from scripts.vee_v1.embedding import METHODS, vectors
from scripts.vee_v1.pipeline import GATED, MODES, Trial

MIN_PRECISION = 0.95
MIN_RECALL = 0.90
MARGINS = (0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10)


def pct95(values):
    return sorted(values)[math.ceil(len(values) * 0.95) - 1] if values else None


def ratio(n, d):
    return n / d if d else None


def chosen(row, method, gate):
    if row["scope"] != "OK" and method in GATED:
        return None
    scores = row["scores"][method]
    return decide(scores, *gate) if gate else next(iter(rank(scores)), None)


def metrics(rows, method, gate=None):
    p = n = good = wrong = fp = top = top3 = 0
    rr = []
    ndcg = []
    for row in rows:
        gold = set(row["gold"])
        pick = chosen(row, method, gate)
        if gold:
            if len(gold) != 1:
                raise ValueError("SINGLE_INTENT_BENCHMARK")
            p += 1
            order = rank(row["scores"][method])
            at = next((i for i, k in enumerate(order, 1) if k in gold), None)
            top += at == 1
            top3 += int(at is not None and at <= 3)
            rr.append(1 / at if at else 0)
            ndcg.append(1 / math.log2(at + 1) if at and at <= 3 else 0)
            good += pick in gold
            wrong += int(pick is not None and pick not in gold)
        else:
            n += 1
            fp += int(pick is not None)
    returned = good + wrong + fp
    precision = ratio(good, returned)
    recall = ratio(good, p)
    return {
        "cases": len(rows),
        "positive": p,
        "negative": n,
        "top1": top,
        "top3": top3,
        "mrr": ratio(sum(rr), p),
        "ndcg3": ratio(sum(ndcg), p),
        "returned": returned,
        "correct": good,
        "wrong": wrong,
        "false_returns": fp,
        "abstained_positive": p - good - wrong,
        "abstained_negative": n - fp,
        "precision": precision,
        "recall": recall,
        "pass_m005_proxy": bool(
            (precision or 0) >= MIN_PRECISION and (recall or 0) >= MIN_RECALL
        ),
        "p95_local_ms": pct95([row["times"][method] for row in rows]),
    }


def calibrate(rows, method):
    if (
        not rows
        or any(r["split"] != "dev" for r in rows)
        or len({r["id"] for r in rows}) != len(rows)
    ):
        raise ValueError("INVALID_CALIBRATION_SET")
    observations = []
    for r in rows:
        scores = r["scores"][method]
        order = rank(scores)
        if r["scope"] != "OK" or not order:
            continue
        high = scores[order[0]]
        lead = high - (scores[order[1]] if len(order) > 1 else 0)
        observations.append((high, lead, order[0] in r["gold"], not r["gold"]))

    def score(params):
        threshold, margin = params
        kept = [
            (hit, neg)
            for value, dist, hit, neg in observations
            if value >= threshold and dist >= margin
        ]
        tp = sum(hit for hit, _ in kept)
        fp = sum(neg for _, neg in kept)
        precision = ratio(tp, len(kept)) or 0
        # First meet the precision target, then maximize correct returns.
        return (precision >= MIN_PRECISION, tp, -fp, precision, margin, threshold)

    return max(((i / 100, m) for i in range(1, 96) for m in MARGINS), key=score)


def measure_chunks(rows, parts, method):
    mapping = {part.key: part for part in parts}
    counts = Counter()
    for row in rows:
        if not row["gold"]:
            continue
        counts["positive"] += 1
        gold = row["gold"][0]
        for k in (1, 3):
            retrieved = [mapping[t] for t in row["chunks"][method][:k]]
            matched = sum(gold in c.ids for c in retrieved)
            counts[f"hit{k}"] += bool(matched)
            counts[f"full{k}"] += matched >= (2 if method == "sentence" else 1)
            counts[f"exposed{k}"] += sum(len(c.ids) for c in retrieved)
    return {
        **counts,
        "parts": len(parts),
        "median_chars": statistics.median(len(c.text) for c in parts),
        "max_chars": max(len(c.text) for c in parts),
    }


def measure_split(trial, name):
    # Only the text and opaque request key enter retrieval, never its gold label.
    rows = []
    for q in read_questions():
        if q["split"] != name:
            continue
        data = trial.measure(q["id"], q["text"])
        data.update({k: q[k] for k in ("split", "variant", "gold")})
        rows.append(data)
    return rows


def summarize(trial, rows, thresholds):
    return {
        "metrics": {m: metrics(rows, m, thresholds.get(m)) for m in MODES},
        "chunks": {m: measure_chunks(rows, trial.parts[m], m) for m in METHODS},
        "slices": {
            group: {
                m: metrics(
                    [r for r in rows if r["variant"] == group], m, thresholds.get(m)
                )
                for m in GATED
            }
            for group in sorted({r["variant"] for r in rows})
        },
    }


def select_method(report):
    def score(key):
        m = report["metrics"][key]
        return (
            m["pass_m005_proxy"],
            m["correct"],
            -m["false_returns"],
            -m["wrong"],
            key == "local",
        )

    return max(GATED, key=score)


def export(rows, path, thresholds):
    with path.open("x", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "query",
                "split",
                "variant",
                "gold",
                "method",
                "top1",
                "top2",
                "top3",
                "score",
                "lead",
                "selected",
                "reason",
                "rank",
                "latency_ms",
            ]
        )
        for r in rows:
            for method in MODES:
                scores = r["scores"][method]
                order = rank(scores)
                first = scores[order[0]] if order else 0
                second = scores[order[1]] if len(order) > 1 else 0
                predicted = chosen(r, method, thresholds.get(method))
                actual = next(
                    (i for i, k in enumerate(order, 1) if k in r["gold"]), None
                )
                if predicted:
                    reason = (
                        "HIT"
                        if predicted in r["gold"]
                        else "WRONG"
                        if r["gold"]
                        else "FALSE_RETURN"
                    )
                elif r["scope"] != "OK" and method in GATED:
                    reason = r["scope"]
                elif not scores:
                    reason = "EMPTY"
                elif method in thresholds and first < thresholds[method][0]:
                    reason = "BELOW_MIN"
                else:
                    reason = "AMBIGUOUS"
                writer.writerow(
                    [
                        r["id"],
                        r["split"],
                        r["variant"],
                        " ".join(r["gold"]),
                        method,
                        *(order + ["", "", ""])[:3],
                        round(first, 6),
                        round(first - second, 6),
                        predicted,
                        reason,
                        actual,
                        round(r["times"][method], 6),
                    ]
                )


def implementation_pin():
    here = Path(__file__).parent
    api = here.parents[1] / "backend" / "app" / "vee"
    return digest(
        [
            p.read_text(encoding="utf8")
            for p in (
                api / "guide_v1.py",
                api / "guide_search.py",
                here / "data.py",
                here / "pipeline.py",
                here / "evaluate.py",
                here / "embedding.py",
            )
        ]
    )


def benchmark(label, stage):
    path = run_dir(label)
    if stage == "dev":
        path.mkdir(parents=True, exist_ok=False)
    arrays, bills = vectors()
    trial = Trial(arrays)
    inputs = {
        "catalog": GUIDE,
        "queries": QUESTIONS,
        "implementation": implementation_pin(),
        "vectors": digest({m: digest(v) for m, v in arrays.items()}),
    }
    if stage == "dev":
        rows = measure_split(trial, "dev")
        cuts = {key: calibrate(rows, key) for key in GATED}
        report = summarize(trial, rows, cuts)
        decision = {
            "inputs": inputs,
            "thresholds": cuts,
            "winner": select_method(report),
        }
        save(
            path / "dev.json", {"decision": decision, "report": report, "bills": bills}
        )
        save(path / "dev-rows.json", rows)
        export(rows, path / "dev.csv", cuts)
        print("Frozen", digest(decision), decision["winner"], cuts)
    else:
        if (path / "challenge.json").exists() or (path / "challenge.csv").exists():
            raise ValueError("ALREADY_SCORED")
        decision = json.loads((path / "dev.json").read_text(encoding="utf8"))[
            "decision"
        ]
        if decision["inputs"] != inputs or digest(decision) != stage:
            raise ValueError("FROZEN_INPUTS_CHANGED")
        cuts = decision["thresholds"]
        rows = measure_split(trial, "challenge")
        report = summarize(trial, rows, cuts)
        save(path / "challenge.json", {"decision": decision, "report": report})
        save(path / "challenge-rows.json", rows)
        export(rows, path / "challenge.csv", cuts)
    for name, m in report["metrics"].items():
        print(
            name,
            *(m[x] for x in ("top1", "top3", "correct", "wrong", "false_returns")),
            *(round(m[k] or 0, 4) for k in ("precision", "recall", "p95_local_ms")),
        )
    print("chunks", report["chunks"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("label")
    parser.add_argument("stage", help="dev, then the digest of the selected decision")
    args = parser.parse_args()
    benchmark(args.label, args.stage)
