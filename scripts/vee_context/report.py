"""Reconstruct scores from receipts. Deliberately no network or provider constructors."""

from collections import Counter, defaultdict

from .controller import grade_data, keys
from .pairs import digest, read, require
from .score import compare, judge, matches, percentile, proposal_metrics, rate


def times(seq):
    xs = [x for x in seq if x is not None]
    return {
        "n": len(xs),
        "p50": percentile(xs, 0.5),
        "p95": percentile(xs, 0.95),
        "over_3s": rate(sum(x > 3000 for x in xs), len(xs)),
    }


def receipts(rows, manifest, folder):
    stats = read(folder / "predictions.json")
    cases = {k: read(folder / (k + ".json")) for _, _, k in keys(rows)}
    require(
        stats["pin"] == digest(manifest)
        and stats["episodes"] == {k: digest(v) for k, v in cases.items()}
        and stats["frames"] == digest([f for c in cases.values() for f in c["frames"]])
        and len(stats["results"]) == len(rows) * 4,
        "INCOMPLETE_RECEIPTS",
    )
    return {
        k: c | {"predictions": stats["results"][2 * i : 2 * i + 2]}
        for i, (k, c) in enumerate(cases.items())
    }


def judge_method(rows, gold, cases, mode, external=None):
    pairs = {}
    groups = defaultdict(list)
    proposals = []
    timings = []
    builds = []
    edits = []
    labels = Counter()
    for row in rows:
        expected = []
        actual = []
        lifecycle = prefix = True
        for arm in "ab":
            k = row["id"] + "-" + arm
            ref = gold[k]
            case = cases[k]
            lifecycle &= case["lifecycle"]
            prefix &= all(
                case["before"].get(key) == v for key, v in ref["before"].items()
            )
            for turn, name in enumerate(("after", "reload")):
                reference = ref["probe"] if turn else ref["proposal"]
                if external is not None:
                    prop = external.get((k, turn))
                elif mode == "API":
                    prop = case["api"][turn]
                    reference = {
                        key: value
                        for key, value in reference.items()
                        if key not in {"actor", "scope", "polarity", "kind"}
                    }
                    timings.append(prop["ms"])
                else:
                    trial = case["predictions"][turn][mode]
                    prop = trial["proposal"]
                    timings.append(trial["ms"])
                    builds.append(trial["build_ms"])
                measured = case[name].copy()
                target = ref["state"].copy()
                # Judge the memory ablation on what was actually visible to that arm.
                # Standardized post-command outcomes are also reported independently below.
                if turn and external is None and mode in ("M0", "M1", "M2"):
                    measured["facts"] = trial["visible"]
                expected.append({"proposal": reference, "state": target})
                actual.append({"proposal": prop, "state": measured})
                proposals.append((reference, prop))
                if not turn:
                    edits.append((reference, prop))
                    for group in ref["tags"]:
                        groups[group].append((reference, prop))
                    if ref["command"] and not matches(reference, prop):
                        labels["assisted"] += 1
        pairs[row["id"]] = judge(expected, actual, lifecycle=lifecycle, prefix=prefix)
    summary = {
        "turns": proposal_metrics(proposals),
        "changes": proposal_metrics(edits),
        "manual_commands": labels["assisted"],
        "predict_ms": times(timings),
        "build_ms": times(builds),
        "pairs4": rate(sum(p["decisions"] for p in pairs.values()), len(rows)),
        "full": rate(sum(p["all"] for p in pairs.values()), len(rows)),
        "first": dict(Counter(p["first"] for p in pairs.values() if p["first"])),
        "pairs": pairs,
    }
    summary["groups"] = {}
    for group, seq in groups.items():
        wrong = sum(
            bool(
                p
                and p["decision"] == "SUGGEST"
                and p.get("polarity") == "POS"
                and not matches(g, p)
            )
            for g, p in seq
        )
        summary["groups"][group] = proposal_metrics(seq) | {
            "false_positive": rate(wrong, len(seq))
        }
    return summary


def local_report(rows, manifest, folder):
    gold = grade_data(manifest)
    cases = receipts(rows, manifest, folder)
    memory = {m: judge_method(rows, gold, cases, m) for m in ("M0", "M1", "M2", "API")}
    paired = compare(
        [
            (
                r["family"],
                *(memory[m]["pairs"][r["id"]]["decisions"] for m in ("M1", "M2")),
            )
            for r in rows
        ]
    )
    states = {}
    removed = stale = 0
    answers = []
    for k, c in cases.items():
        g = gold[k]
        old = set(c["history"]["ids"])
        now = set(c["proof"]["ids"])
        closed = {r[0] for r in c["proof"]["closed"]}
        if old - now:
            removed += 1
            stale += bool(
                (old - now) - closed
                or now & closed
                or any(
                    x in old - now
                    for ps in c["proof"]["parents"]
                    for grp in ps
                    for x in grp
                )
            )
        states[k] = [
            name + "." + field
            for name, fields in (
                ("before", g["before"]),
                ("after", g["state"]),
                ("reload", g["state"]),
            )
            for field, want in fields.items()
            if c[name].get(field) != want
        ]
        if old - now and ((old - now) - closed or now & closed):
            states[k].append("invalidated")
        answers.append(c["after"]["asked"])
    pauses = [k for k in gold if gold[k]["state"]["action"] == "PAUSE"]
    return {
        "source": "LOCAL",
        "inputs": manifest["inputs"],
        "status": manifest["status"],
        "kappa": manifest["kappa"],
        "families": len({r["family"] for r in rows}),
        "arms": len(cases),
        "https": sum(c["request_count"] for c in cases.values()),
        "memory": memory,
        "M2-M1": paired,
        "standard": rate(sum(not e for e in states.values()), len(states)),
        "transition_errors": {k: v for k, v in states.items() if v},
        "stale": rate(stale, removed),
        "pause": rate(sum(not states[k] for k in pauses), len(pauses)),
        "questions": {
            "mean": sum(answers) / len(answers),
            "p95": percentile(answers, 0.95),
            "correct": rate(
                sum(
                    c["after"]["question"] == gold[k]["state"]["question"]
                    for k, c in cases.items()
                ),
                len(cases),
            ),
        },
        "command_ms": times(c["command_ms"] for c in cases.values()),
        "lifecycle": rate(sum(c["lifecycle"] for c in cases.values()), len(cases)),
    }


def live_cost(rows):
    by_step = defaultdict(list)
    for row in rows:
        by_step[row["step"]].append(row)
    result = {}
    for step, group in by_step.items():
        info = {
            "sent": len(group),
            "states": dict(Counter(x["state"] for x in group)),
            "errors": dict(
                Counter(x["data"]["error"] for x in group if "error" in x["data"])
            ),
            "latency_ms": times(x["data"].get("ms") for x in group),
            "complete": sum(x["data"].get("complete", False) for x in group),
            "accepted": sum(x["state"] == "SUCCEEDED" for x in group),
            "known_micro_usd": sum(x["paid"] or 0 for x in group),
            "unpriced": sum(x["paid"] is None for x in group),
            "held_micro_usd": sum(x["hold"] for x in group if x["paid"] is None),
        }
        for k in ("input", "output", "total", "thoughts", "cache_input"):
            values = [x["data"].get("usage", {}).get(k) for x in group]
            observed = [v for v in values if v is not None]
            info[k] = {
                "reported": len(observed),
                "sum": sum(observed) if observed else None,
            }
        result[step] = info
    return result
