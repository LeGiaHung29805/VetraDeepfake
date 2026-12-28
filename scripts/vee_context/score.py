"""Fixed denominators and paired, family-level inference. Scorer only."""

from collections import Counter, defaultdict
from math import ceil, comb, sqrt
from random import Random

from .pairs import SEED, require

STEPS = ("A.change", "A.probe", "B.change", "B.probe")


def percentile(seq, q):
    return sorted(seq)[max(ceil(len(seq) * q) - 1, 0)] if seq else None


def rate(n, d):
    """Wilson 95% interval, descriptive only for correlated utterances."""
    require(0 <= n <= d, "INVALID_DENOMINATOR")
    if not d:
        return {"n": n, "d": d, "value": None, "ci95": None}
    z = 1.959963984540054
    p = n / d
    ctr = p + z * z / (2 * d)
    rad = z * sqrt((p * (1 - p) + z * z / (4 * d)) / d)
    return {
        "n": n,
        "d": d,
        "value": p,
        "ci95": [
            max(0, (ctr - rad) / (1 + z * z / d)),
            min(1, (ctr + rad) / (1 + z * z / d)),
        ],
    }


def matches(expected, predicted):
    if not predicted:
        return False
    return all(
        predicted.get("reason") in v
        if k == "allowed_reasons"
        else predicted.get(k) == v
        for k, v in expected.items()
    )


def judge(gold, actual, *, lifecycle=True, prefix=True):
    require(len(gold) == len(actual) == 4, "FOUR_DECISIONS_REQUIRED")
    errors = [] if prefix else ["prefix"]
    decisions = []
    for stage, ref, out in zip(STEPS, gold, actual, strict=True):
        start = len(errors)
        if not matches(ref["proposal"], out.get("proposal")):
            errors.append(stage + ".understanding")
        for field, value in ref["state"].items():
            if field not in out.get("state", {}) or out["state"][field] != value:
                errors.append(stage + "." + field)
        decisions.append(len(errors) == start)
    if not lifecycle:
        errors.append("lifecycle")
    return {
        "all": not errors,
        "decisions": all(decisions),
        "steps": decisions,
        "first": errors[0] if errors else None,
        "errors": errors,
    }


def proposal_metrics(rows):
    tp = proposed = needed = observed = polar = right = manual = chose = 0
    for gold, out in rows:
        observed += int(out is not None)
        offered = out is not None and out.get("decision") == "SUGGEST"
        need = gold["decision"] == "SUGGEST"
        tp += int(need and offered and matches(gold, out))
        proposed += offered
        needed += need
        if "polarity" in gold:
            polar += 1
            right += int(bool(out and out.get("polarity") == gold["polarity"]))
        if gold["decision"] == "CHOOSE":
            manual += 1
            chose += int(matches(gold, out))
    return {
        "planned": len(rows),
        "observed": observed,
        "precision": rate(tp, proposed),
        "recall": rate(tp, needed),
        "polarity": rate(right, polar),
        "manual": rate(chose, manual),
        "correct": rate(sum(matches(g, p) for g, p in rows), len(rows)),
    }


def compare(rows, seed=SEED):
    """Positive = challenger better. Resample families, never arms or turns."""
    families = defaultdict(list)
    plus = minus = 0
    for family, base, new in rows:
        delta = int(new) - int(base)
        plus += delta > 0
        minus += delta < 0
        families[family].append(delta)
    groups = [(sum(g), len(g)) for g in families.values()]
    rng = Random(seed)
    changes = []
    if rows:
        for _ in range(10_000):
            draw = rng.choices(groups, k=len(groups))
            changes.append(sum(x for x, _ in draw) / sum(n for _, n in draw))
    d = plus + minus
    p = min(1.0, 2 * sum(comb(d, i) for i in range(min(plus, minus) + 1)) / 2**d)
    return {
        "families": len(groups),
        "pairs": len(rows),
        "improved": plus,
        "regressed": minus,
        "delta": (plus - minus) / len(rows) if rows else None,
        "seed": seed,
        "draws": len(changes),
        "ci95": [percentile(changes, q) for q in (0.025, 0.975)] if rows else None,
        "mcnemar": p if len(rows) == len(groups) and groups else None,
    }


def rank_metrics(rows):
    """Each entry is (acceptable parent IDs, required claims, ranked IDs, packed claims, selected)."""
    count = Counter()
    rr = 0.0
    for acceptable, required, ranked, claims, selected in rows:
        count["offered"] += int(selected is not None)
        if not acceptable:
            count["negative"] += 1
            count["rejected"] += int(selected is None)
            continue
        count["positive"] += 1
        count["correct"] += int(selected in acceptable)
        first = next((i for i, k in enumerate(ranked, 1) if k in acceptable), None)
        if first:
            count["hit1"] += first == 1
            count["hit3"] += first <= 3
            rr += 1 / first
        count["enough"] += int(bool(required) and set(required) <= set(claims))
    pos = count["positive"]
    return {
        "n": len(rows),
        "positive": pos,
        "negative": count["negative"],
        "hit1": rate(count["hit1"], pos),
        "hit3": rate(count["hit3"], pos),
        "mrr": rr / pos if pos else None,
        "packed": rate(count["enough"], pos),
        "precision": rate(count["correct"], count["offered"]),
        "recall": rate(count["correct"], pos),
        "reject": rate(count["rejected"], count["negative"]),
    }
