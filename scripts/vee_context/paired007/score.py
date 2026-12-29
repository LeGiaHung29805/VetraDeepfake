"""Score only sealed pairs. No credentials, outbound client or model-as-judge."""

import math
from collections import Counter, defaultdict
from random import Random
from statistics import median

from ..pairs import kappa, require
from .experiment import SEED


def ratio(hits, n):
    require(0 <= hits <= n, "BAD_DENOMINATOR")
    return {"hits": hits, "n": n, "pct": round(100 * hits / n, 2) if n else None}


def interval(deltas):
    """Micro-average paired differences, resampling intact source families."""
    by_group = defaultdict(list)
    for k, value in deltas:
        by_group[k].append(value)
    groups = list(by_group.values())
    if len(groups) < 2:
        return None
    rng = Random(SEED)
    draws = []
    for _ in range(5000):
        block = rng.choices(groups, k=len(groups))
        draws.append(100 * sum(map(sum, block)) / sum(map(len, block)))
    draws.sort()
    return [round(draws[i], 2) for i in (124, 4874)]


def check_pairs(ids, rows):
    require(
        bool(ids) and Counter(r["id"] for r in rows) == Counter(list(ids)),
        "PAIR_MISMATCH",
    )
    for row in rows:
        require(
            row["v2"]["policy"] == row["lite"]["policy"]
            and row["v2"]["policy"]
            and all(row["v2"][k] == row["lite"][k] for k in ("action", "rule")),
            "DECISION_DRIFT",
        )


def correct(gold, claims):
    return len(set(gold)) == len(gold) == len(claims) and set(gold) == set(claims)


def adjudication(ids, ratings, ties):
    """Each ballot maps blinded ID to A, B or TIE. A third person resolves disagreements."""
    require(bool(ids) and len(ratings) == 2, "RATERS")
    names = {name.strip().casefold() for name in ratings}
    require(len(names) == 2, "RATERS")
    first, second = ratings.values()
    for name, ballot in ratings.items():
        require(
            name.strip()
            and set(ballot) == set(ids)
            and set(ballot.values()) <= {"A", "B", "TIE"},
            "BALLOT",
        )
    verdicts = {k: first[k] for k in ids if first[k] == second[k]}
    agreement = ratio(len(verdicts), len(ids))
    require(set(ties) <= set(ids) - set(verdicts), "BAD_TIE")
    for k, (name, decision, why) in ties.items():
        require(
            name.strip()
            and name.strip().casefold() not in names
            and decision in {"A", "B", "TIE"}
            and why.strip(),
            "BAD_TIE",
        )
        verdicts[k] = decision
    return {
        "agreement": agreement,
        "kappa": kappa(
            [first[k] for k in sorted(ids)], [second[k] for k in sorted(ids)]
        ),
        "blocked": len(ids) - len(verdicts),
        "verdicts": verdicts,
    }


def timing(xs):
    t = sorted(xs)
    return {
        "n": len(t),
        "p50": round(median(t), 3) if t else None,
        "p95": round(t[math.ceil(0.95 * len(t)) - 1], 3) if t else None,
        "max": round(max(t), 3) if t else None,
    }


def grade(rows, labels):
    check_pairs(labels.keys(), rows)
    eligible = [r for r in rows if labels[r["id"]]["topics"]]
    absent = [r for r in rows if not labels[r["id"]]["topics"]]
    report = {}
    for arm in ("v2", "lite"):

        def hit(r, arm=arm):
            return correct(labels[r["id"]]["topics"], r[arm]["claims"])

        sent = [r for r in rows if r[arm]["claims"]]
        report[arm] = {
            "pairs": ratio(sum(map(hit, rows)), len(rows)),
            "precision": ratio(sum(map(hit, sent)), len(sent)),
            "coverage": ratio(sum(map(hit, eligible)), len(eligible)),
            "abstain": ratio(sum(map(hit, absent)), len(absent)),
            "on_time_with_all_sources": ratio(
                sum(hit(r) and r[arm]["ms"] < 3000 for r in eligible), len(eligible)
            ),
            "all_ms": timing([r[arm]["ms"] for r in rows]),
            "lookup_ms": timing([r[arm]["ms"] for r in rows if r[arm]["lookup"]]),
            "action": ratio(
                sum(r[arm]["action"] == labels[r["id"]]["action"] for r in rows),
                len(rows),
            ),
            "outcomes": dict(Counter(r[arm]["outcome"] for r in rows)),
        }
    paired = []
    for r in rows:
        truth = labels[r["id"]]["topics"]
        paired.append(
            (
                labels[r["id"]]["group"],
                int(correct(truth, r["lite"]["claims"]))
                - int(correct(truth, r["v2"]["claims"])),
            )
        )
    report["paired"] = {
        "improved": sum(v > 0 for _, v in paired),
        "lost": sum(v < 0 for _, v in paired),
        "ties": sum(v == 0 for _, v in paired),
        "groups": len({g for g, _ in paired}),
        "ci_pp": interval(paired),
    }
    return report


def retrieval(rows, labels):
    answerable = [r for r in rows if labels[r["id"]]["topics"]]
    out = {}
    for method in ("R1", "R2", "R3", "R4", "R5"):
        hits = Counter()
        rr = []
        for row in answerable:
            truth = set(labels[row["id"]]["topics"])
            ranks = row["lite"]["ranks"].get(method, [])
            hits["observed"] += bool(ranks)
            hits["first"] += bool(ranks and ranks[0] in truth)
            for k in [1, 2, 3]:
                hits[k] += truth <= set(ranks[:k])
            rr.append(next((1 / i for i, t in enumerate(ranks, 1) if t in truth), 0))
        out[method] = {
            str(k): ratio(hits[k], len(answerable))
            for k in ("observed", "first", 1, 2, 3)
        }
        out[method]["mrr"] = round(sum(rr) / len(rr), 4) if rr else None
    return out
