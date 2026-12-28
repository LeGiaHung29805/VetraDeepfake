"""Offline only. Scoring is the first step allowed to read the names of gold fields."""

from collections import Counter

from ..experiment import write_once
from ..pairs import digest, read, require
from ..report import live_cost, times
from ..score import compare, matches, rate
from .methods import BASE, COMBINED, LOCAL, NEW, REVISED, choose
from .run import checked, receipts
from .study import GOLD, HOME, LABELS

METHODS = (LOCAL, REVISED, BASE, NEW, COMBINED)


def structure(gold, frames):
    groups = gold["pairs"]
    controls = gold["controls"]
    refs = [r for group in groups for r in group] + list(controls)
    require(
        len(groups) == 8
        and all(len(g) == 4 for g in groups)
        and len(controls) == 4
        and len(set(refs)) == len(refs) == 36
        and set(refs) == set(gold["labels"]) == set(frames),
        "BAD_LABELS",
    )
    for a, b, c, d in groups:
        require(
            frames[a]["targets"] == frames[c]["targets"]
            and frames[b]["utterance"] == frames[d]["utterance"]
            and frames[b]["targets"] != frames[d]["targets"],
            "BAD_PAIR",
        )
    return groups, controls, refs


def stats(refs, groups, controls, gold, values):
    ok = {ref: matches(gold[ref], values[ref]) for ref in refs}
    probes = [r for g in groups for r in g[1::2]]
    first = [r for g in groups for r in g[::2]]
    accepted = [r for r in refs if values[r] is not None]

    def count(keys):
        return rate(sum(ok[k] for k in keys), len(keys))

    follow = [r for r in refs if (values[r] or {}).get("intent") == "FOLLOW_UP"]
    writes = [r for r in refs if (values[r] or {}).get("decision") == "SUGGEST"]
    required = [r for r in refs if gold[r]["decision"] == "SUGGEST"]
    pairs = [all(ok[r] for r in g) for g in groups]
    return {
        "all": count(refs),
        "valid": count(accepted),
        "edits": count(first),
        "probes": count(probes),
        "controls": count(controls),
        "follow_precision": count(follow),
        "suggest_precision": count(writes),
        "suggest_recall": count(required),
        "false_follow": sum(r not in probes for r in follow),
        "unsafe_suggestions": sum(r not in required for r in writes),
        "wrong_suggestions": sum(not ok[r] for r in writes),
        "all_four": rate(sum(pairs), len(pairs)),
    }, ok


def comparison(groups, controls, refs, predicted, labels):
    metrics = {}
    correct = {}
    for method, values in predicted.items():
        metrics[method], correct[method] = stats(refs, groups, controls, labels, values)
    family = {r: i for i, g in enumerate(groups + [[k] for k in controls]) for r in g}
    diffs = {}
    for first, last in (
        (LOCAL, REVISED),
        (BASE, NEW),
        (NEW, COMBINED),
        (BASE, COMBINED),
        (REVISED, COMBINED),
    ):
        diffs[last + "-" + first] = compare(
            [(family[r], correct[first][r], correct[last][r]) for r in refs]
        )
    return metrics, correct, diffs


def report(plan, frames, local, *, expected=None):
    rows, done = checked(plan)
    require(done, "NOT_COMPLETE")
    calls = receipts(plan, rows)
    gold = read(LABELS)
    require(digest(gold) == GOLD, "LABEL_CHANGE")
    groups, controls, refs = structure(gold, frames)
    labels = gold["labels"]
    outcomes = {m: {} for m in METHODS}
    reasons = {}
    for ref in refs:
        for method in (LOCAL, REVISED):
            outcomes[method][ref] = local["rows"][ref][method]["value"]
        for method in (BASE, NEW):
            outcomes[method][ref] = calls[ref, method]["data"].get("value")
        outcomes[COMBINED][ref], reasons[ref] = choose(
            outcomes[REVISED][ref], calls[ref, NEW]
        )
    metrics, correct, diffs = comparison(groups, controls, refs, outcomes, labels)
    usage = {}
    for variant in (BASE, NEW):
        items = [calls[ref, variant] for ref in refs]
        usage[variant] = live_cost(items)["G1"]
        usage[variant]["detail"] = dict(
            Counter(r["data"]["detail"] for r in items if "detail" in r["data"])
        )
        usage[variant]["elapsed_ms"] = {
            stage: times(r["data"]["elapsed_ms"].get(stage) for r in items)
            for stage in ("connected", "submitted", "headers", "received")
        }
    require(
        all(
            (r in {k for g in groups for k in g[1::2]})
            == (labels[r]["intent"] == "FOLLOW_UP")
            for r in refs
        ),
        "BAD_PROBE",
    )
    trace = []
    for n, ref in enumerate(refs):
        r = {"index": n, "route": reasons[ref], "methods": {}}
        for key in METHODS:
            v = outcomes[key][ref]
            row = calls.get((ref, key))
            r["methods"][key] = {
                "ok": correct[key][ref],
                "decision": v["decision"] if v else None,
                "intent": v["intent"] if v else None,
                "reason": v["reason"] if v else None,
                "error": row["data"].get("error") if row else None,
            }
        trace.append(r)
    result = {
        "source": "DEV",
        "status": "COMPLETE",
        "plan": digest(plan),
        "calls": digest(rows),
        "local": digest(local),
        "metrics": metrics,
        "changes": diffs,
        "routes": dict(Counter(reasons.values())),
        "trace": trace,
        "usage": usage,
        "local_ms": {
            m: times(local["rows"][r][m]["ms"] for r in refs) for m in (LOCAL, REVISED)
        },
    }
    if expected is not None:
        require(digest(result) == expected, "SCORE_CHANGED")
    path = HOME / ("score-" + digest(result)[:12] + ".json")
    write_once(path, result)
    return {
        "sha256": digest(result),
        "report": path.as_posix(),
        "live": len(rows),
        "frames": len(frames),
    }
