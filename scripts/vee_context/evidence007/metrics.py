"""Source-set, refusal and deadline scoring. Independent of the provider and predictor."""

import math
from collections import Counter, defaultdict
from random import Random

from ..paired007.score import correct, ratio, timing
from ..pairs import require

ARMS = ("v2", "accents", "raw", "guarded")
REFERENCE = {
    "scope": "filter_r",
    "topic": "filter_s",
    "usage": "filter_t",
    "wording": "filter_u",
    "xcheck": "filter_w",
    "yield": "filter_x",
    "zenith": "filter_y",
    "mapping": "filter_z",
    "narration": "filter_m",
    "observation": "filter_n",
    "proof": "filter_o",
    "quartz": "filter_p",
}
DONE = {
    "SUPPORTED",
    "MODEL_ABSTAIN",
    "AMBIGUOUS_FOCUS",
    "UNSUPPORTED_OPERATION",
    "PARTIAL",
    "MISSING_ASPECT",
    "UNBOUND_ASPECT",
    "WEAK_RETRIEVAL",
    "DENSE_DISAGREEMENT",
    "NO_SUPPORT",
    "UNSUPPORTED_INTENT",
    "WRONG_STAGE",
}


def totals(rows, arm, *, timed=True):
    c = Counter()
    for r in rows:
        side = r[arm]
        c["n"] += 1
        c["positive"] += r["need"] > 0
        c["answered"] += side["count"] > 0
        c["sources"] += side["count"]
        c["needed"] += r["need"]
        c["right_sources"] += side["matches"]
        c["ok"] += side["ok"]
        c["correct"] += side["ok"] and r["need"] > 0
        c["negative"] += not r["need"]
        c["refused"] += not r["need"] and side["ok"]
        c["overreach"] += not r["need"] and bool(side["count"])
        c["lost"] += bool(r["need"]) and not side["count"]
        c["wrong_set"] += bool(r["need"]) and bool(side["count"]) and not side["ok"]
        c["timely"] += bool(
            timed and side["ok"] and r["need"] and r["guarded"]["ms"] < 3000
        )
    result = {
        "n": c["n"],
        "exact": ratio(c["ok"], c["n"]),
        "precision": ratio(c["correct"], c["answered"]),
        "source_precision": ratio(c["right_sources"], c["sources"]),
        "source_recall": ratio(c["right_sources"], c["needed"]),
        "recall": ratio(c["correct"], c["positive"]),
        "answer_f1_pct": ratio(2 * c["correct"], c["positive"] + c["answered"])["pct"],
        "refusal_precision": ratio(c["refused"], c["n"] - c["answered"]),
        "refusal": ratio(c["refused"], c["negative"]),
        "unsupported_answers": c["overreach"],
        "false_refusals": c["lost"],
        "wrong_answered_sets": c["wrong_set"],
    }
    if timed and arm != "raw" and arm not in REFERENCE.values():
        result["time_ms"] = timing([r[arm]["ms"] for r in rows])
    if timed and arm == "guarded":
        result["on_time_recall"] = ratio(c["timely"], c["positive"])
        result["late"] = sum(r["guarded"]["ms"] >= 3000 for r in rows)
        result["failed"] = sum(r["lookup"] and r["reason"] not in DONE for r in rows)
    return result


def ci(rows, key, arm="guarded", previous=None):
    """Re-sample complete source clusters. Empty denominators are never successes."""
    counts = defaultdict(Counter)
    for r in rows:
        c = counts[r["cluster"]]
        cur = r[arm]
        if previous:
            c["x"] += int(cur["ok"]) - int(r[previous]["ok"])
            c["n"] += 1
        else:
            require(
                key in ("precision", "recall", "refusal", "refusal_precision"),
                "BAD_METRIC",
            )
            if key == "precision":
                valid = bool(cur["count"])
            elif key == "refusal_precision":
                valid = not cur["count"]
            elif key == "recall":
                valid = bool(r["need"])
            else:
                valid = not r["need"]
            c["n"] += valid
            c["x"] += (
                valid and cur["ok"] and (key != "refusal_precision" or not r["need"])
            )
    if len(counts) < 2:
        return None
    data = [(counts[k]["n"], counts[k]["x"]) for k in sorted(counts)]
    rng = Random(2912267)
    samples = []
    for _ in range(5000):
        draw = rng.choices(data, k=len(data))
        n = sum(i for i, _ in draw)
        if n:
            samples.append(100 * sum(i for _, i in draw) / n)
    if not samples:
        return None
    samples.sort()
    return [round(samples[math.ceil(len(samples) * q) - 1], 2) for q in (0.025, 0.975)]


def passes(stats):
    def minimum(field, percent):
        v = stats[field]
        return v["n"] > 0 and 100 * v["hits"] >= percent * v["n"]

    return (
        minimum("precision", 95)
        and minimum("source_precision", 95)
        and minimum("recall", 90)
        and minimum("on_time_recall", 90)
        and stats["time_ms"]["n"] > 0
        and stats["time_ms"]["p95"] < 3000
    )


def refusal_passes(stats):
    """Report the requested thresholds with refusal as the positive class, too."""
    precision = stats["refusal_precision"]
    recall = stats["refusal"]
    return (
        precision["n"] > 0
        and precision["hits"] * 100 >= 95 * precision["n"]
        and recall["n"] > 0
        and recall["hits"] * 100 >= 90 * recall["n"]
        and stats["time_ms"]["n"] > 0
        and stats["time_ms"]["p95"] < 3000
    )


def leave_one_source_out(live):
    """Sensitivity only. Omit all questions sharing one source group at once."""
    clusters = sorted({r["cluster"] for r in live})
    if len(clusters) < 2:
        return None
    trials = [
        totals([r for r in live if r["cluster"] != key], "guarded") for key in clusters
    ]
    return {
        "n": len(trials),
        "both": sum(passes(x) and refusal_passes(x) for x in trials),
        "answers": sum(passes(x) for x in trials),
        "refusals": sum(refusal_passes(x) for x in trials),
        "worst_p95_ms": max(x["time_ms"]["p95"] for x in trials),
        "min_pct": {
            key: min((x[key]["pct"] for x in trials), default=None)
            if all(x[key]["n"] > 0 for x in trials)
            else None
            for key in ("precision", "recall", "refusal_precision", "refusal")
        },
    }


def retrieval(positive):
    """Binary relevance at each Dense rank. Use the question as the macro unit."""
    hits = reciprocal = recall = ndcg = 0.0
    for row in positive:
        positions = [i + 1 for i in range(6) if row["rank_mask"] & (1 << i)]
        relevant = [p for p in positions if p <= 3]
        hits += bool(relevant)
        recall += len(relevant) / row["need"]
        reciprocal += 1 / min(positions) if positions else 0
        ideal = sum(1 / math.log2(i + 2) for i in range(min(3, row["need"])))
        ndcg += sum(1 / math.log2(p + 1) for p in relevant) / ideal
    n = len(positive)
    return {
        "hit3": ratio(int(hits), n),
        "recall3": round(recall / n, 6) if n else None,
        "mrr": round(reciprocal / n, 6) if n else None,
        "ndcg3": round(ndcg / n, 6) if n else None,
    }


def previous_filter(row):
    """The reference veto could only return all raw IDs or none, never rewrite."""
    why = row["prior_reason"]
    if why == "SUPPORTED":
        require(row["raw"]["count"] > 0 and row["reason"] in DONE, "BAD_PRIOR")
        return row["raw"].copy()
    require(
        why in DONE
        or why == row["reason"]
        and why in {"TIMEOUT", "EMBED_ERROR", "MODEL_ERROR"},
        "BAD_PRIOR",
    )
    return {"count": 0, "matches": 0, "ok": not row["need"] and why in DONE}


def summarize(rows):
    require(len(rows) == len({r["code"] for r in rows}) > 0, "DUPLICATE")
    live = [r for r in rows if r["lookup"]]
    stops = [r for r in rows if not r["lookup"]]
    require(
        all(
            not r["need"] and not r["calls"] and not r["guarded"]["count"]
            for r in stops
        ),
        "CONTROL_LEAK",
    )
    require(all(r["action_ok"] for r in rows), "RULE_DRIFT")
    arms = ARMS
    if any(r.get("prior_reason") for r in live):
        require(all(r.get("prior_reason") for r in live), "MISSING_PRIOR")
        keys = {r["prior_gate"] for r in live}
        require(len(keys) == 1 and keys <= set(REFERENCE.values()), "UNPAIRED_FILTER")
        key = keys.pop()
        live = [r | {key: previous_filter(r)} for r in live]
        arms = (*ARMS[:-1], key, "guarded")
    by = {}
    for field in ("kind", "wave", "cluster", "work", "stage", "orthography"):
        if not any(field in r for r in live):
            continue
        require(all(field in r for r in live), "GROUP_MISSING")
        by[field] = {}
        for key in sorted({r[field] for r in live}):
            pool = [r for r in live if r[field] == key]
            by[field][key] = {a: totals(pool, a) for a in arms}
    matched = {}
    for a in arms[:-1]:
        delta = [int(r["guarded"]["ok"]) - int(r[a]["ok"]) for r in live]
        matched[a] = {
            "gain": delta.count(1),
            "loss": delta.count(-1),
            "tie": delta.count(0),
            "ci_pp": ci(live, "exact", previous=a),
        }
    pos = [r for r in live if r["need"]]
    metrics = {a: totals(live, a) for a in arms}
    return {
        "metrics": metrics,
        "targets": passes(metrics["guarded"]),
        "refusal_targets": refusal_passes(metrics["guarded"]),
        "leave_one_source_out": leave_one_source_out(live),
        "paired": matched,
        "groups": by,
        "decisions": dict(Counter(r["reason"] for r in rows)),
        "n": len(rows),
        "eligible": len(live),
        "no_call": len(stops),
        "all_ms": timing([r["guarded"]["ms"] for r in rows]),
        "positive_ms": timing([r["guarded"]["ms"] for r in pos]),
        "answered_ms": timing(
            [r["guarded"]["ms"] for r in live if r["guarded"]["count"]]
        ),
        "intervals_pct": {
            k: ci(live, k)
            for k in ("precision", "recall", "refusal", "refusal_precision")
        },
        "dense_all": {
            str(k): ratio(sum(0 < r["last"] <= k for r in pos), len(pos))
            for k in (1, 2, 3, 5)
        },
        "dense_first": ratio(sum(r["first_hit"] for r in pos), len(pos)),
        "retrieval": retrieval(pos),
        "shortlist_complete": ratio(sum(r["covered"] for r in pos), len(pos)),
        "extra_covered": sum(r["rescued"] for r in pos),
        "calls": sum(r["calls"] for r in rows),
    }


def score(ref, group, result, gold, ncalls):
    active = result["guarded"]
    label = gold["topics"]
    rank = active.get("ranked", [])
    require(len(set(label)) == len(label) and len(rank) == len(set(rank)), "BAD_IDS")
    short = active.get("shortlist", rank[:5])
    covered = bool(label) and set(label) <= set(short)
    row = {
        "code": ref,
        "cluster": group,
        "kind": gold["kind"],
        "need": len(label),
        "wave": result["wave"],
        "action_ok": gold["action"] == active["action"],
        "reason": active["reason"],
        "lookup": active["lookup"],
        "calls": ncalls,
        "first_hit": bool(rank and rank[0] in label),
        "rank_mask": sum(1 << i for i, t in enumerate(rank) if t in label),
        "covered": covered,
        "rescued": covered and not set(label) <= set(rank[:5]),
        "last": max(rank.index(t) + 1 for t in label)
        if label and set(label) <= set(rank)
        else 0,
    }
    for a in ARMS:
        claims = active.get("raw", []) if a == "raw" else result[a]["claims"]
        require(len(claims) == len(set(claims)), "DUPLICATE_CLAIM")
        valid = (
            a not in ("raw", "guarded")
            or not active["lookup"]
            or (a == "raw" and "raw" in active)
            or (a == "guarded" and active["reason"] in DONE)
        )
        row[a] = {
            "count": len(claims),
            "matches": len(set(label) & set(claims)),
            "ok": valid and correct(label, claims),
        }
        if a != "raw":
            row[a]["ms"] = result[a]["ms"]
    return row
