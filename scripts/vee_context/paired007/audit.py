"""Recompute a report without calling the provider or replaying any session."""

from collections import Counter
from random import Random

from ..latency.report import receipts
from ..latency.runtime import charge
from ..pairs import digest, read, require
from ..provider import EMBED, price
from .experiment import RUN, SEED
from .plan import BUDGET, CATALOG, GOLD, HOME, INPUT, K0_RECEIPTS, SOURCE
from .score import check_pairs, correct, grade, interval, ratio, retrieval, timing


def count_units(calls, k):
    values = [r["data"].get("usage", {}).get(k) for r in calls]
    return (
        sum(x for x in values if x is not None)
        if any(x is not None for x in values)
        else None
    )


def spend(calls):
    known = [r for r in calls if r["paid"] is not None]
    units = 0
    for r in known:
        d = r["data"]
        u = d["usage"]
        if r["step"] == "EMB":
            paid = price(EMBED, u["input"])
            units += u["input"] * 2
        else:
            paid = charge(d["model"], u["input"], u["output"])
            units += u["input"] * 3 + u["output"] * 25
        require(r["paid"] == paid, "WRONG_COST")
    return {
        "calls": len(calls),
        "unknown_cost": len(calls) - len(known),
        "list_usd_known": units / 10_000_000,
        "micro_usd_rounded": sum(r["paid"] for r in known),
        "tokens": {
            k: count_units(calls, k)
            for k in ("input", "output", "thoughts", "cache_input")
        },
        "states": dict(Counter(r["state"] for r in calls)),
        "network_ms": timing(
            [r["data"]["network_ms"] for r in calls if "network_ms" in r["data"]]
        ),
    }


def check_calls(calls, plan, rows):
    planned = {(ref, step): (wire, hold) for ref, step, wire, hold in plan["allow"]}
    require(
        len(planned) == len(plan["allow"])
        and len({c["wire"] for c in calls}) == len(calls),
        "DUPLICATE",
    )
    seen = {}
    for c in calls:
        d = c["data"]
        key = d["id"], c["step"]
        require(
            key not in seen
            and c["done"]
            and c["run"] == RUN
            and c["task"] == digest([RUN, *key])
            and planned.get(key) == (c["wire"], c["hold"])
            and d["wire"] == c["wire"]
            and d["kind"] == "LIVE"
            and d["model"] in plan["models"],
            "UNPLANNED",
        )
        seen[key] = c
    for r in rows:
        ref = r["id"]
        d = r["lite"]
        gen = seen.get((ref, "G4a"))
        require(
            ((ref, "EMB") in seen) == d["lookup"] == r["v2"]["lookup"], "MISSING_LOOKUP"
        )
        require((gen is not None) == ("generation" in d), "MISSING_RECEIPT")
        if gen:
            require(
                gen["task"] == d["generation"]
                and (gen["state"] == "SUCCEEDED") == (d["outcome"] == "LITE"),
                "WRONG_STATUS",
            )
            if d["outcome"] == "LITE":
                require(
                    gen["data"]["proof"] == d["received"]
                    and gen["data"]["valid"]
                    and not gen["data"]["deadline_hit"],
                    "WRONG_DISPLAY",
                )
        if d["outcome"] != "LITE":
            require(d["display"] == r["v2"]["display"], "LOST_FALLBACK")
    require(
        sum(c["paid"] if c["paid"] is not None else c["hold"] for c in calls) <= BUDGET,
        "OVER_BUDGET",
    )


def paired_rank(rows, labels, baseline, method, k):
    deltas = []
    for r in rows:
        label = labels[r["id"]]
        if label["topics"]:
            ranks = r["lite"]["ranks"]

            def hit(m, ranks=ranks, truth=label["topics"]):
                return int(set(truth) <= set(ranks.get(m, [])[:k]))

            deltas.append((label["group"], hit(method) - hit(baseline)))
    return {
        "gain": sum(v > 0 for _, v in deltas),
        "loss": sum(v < 0 for _, v in deltas),
        "n": len(deltas),
        "ci_pp": interval(deltas),
    }


def summarize(rows, labels, calls, initial):
    out = grade(rows, labels)
    out["rank"] = retrieval(rows, labels)
    out["rank_diff"] = {
        f"{method}_vs_R2_at_{k}": paired_rank(rows, labels, "R2", method, k)
        for method in ("R3", "R4")
        for k in (2, 3)
    }
    out["cost"] = {"all": spend(initial + calls), "k0": spend(initial)}
    for kind in ("document", "query", "generation"):
        out["cost"][kind] = spend(
            [r for r in calls if r["data"].get("input_kind", "generation") == kind]
        )
    out["groups"] = {}
    for by in ("kind", "group", "wave"):
        for key in sorted(
            {r["wave"] if by == "wave" else labels[r["id"]][by] for r in rows}
        ):
            subset = [
                r
                for r in rows
                if (r["wave"] if by == "wave" else labels[r["id"]][by]) == key
            ]
            truth = {r["id"]: labels[r["id"]] for r in subset}
            out["groups"][str(key)] = grade(subset, truth) | {
                "rank": retrieval(subset, truth)
            }
    sent = [r for r in rows if "generation" in r["lite"]]
    accepted = [r for r in sent if r["lite"]["outcome"] == "LITE"]
    out["generation"] = {
        "sent": len(sent),
        "accepted": len(accepted),
        "topics": sum(len(r["lite"]["claims"]) for r in accepted),
        "local_ms": timing([r["v2"]["ms"] for r in sent]),
        "total_ms": timing([r["lite"]["ms"] for r in sent]),
        "timely": ratio(sum(r["lite"]["ms"] < 3000 for r in accepted), len(sent)),
        "timely_with_all_sources": ratio(
            sum(
                r["lite"]["ms"] < 3000
                and correct(labels[r["id"]]["topics"], r["lite"]["claims"])
                for r in accepted
            ),
            len(sent),
        ),
        "changed": sum(r["v2"]["display"] != r["lite"]["display"] for r in accepted),
    }
    return out


def blind(rows, prompts, docs, leads, seed=SEED):
    """Make a balanced, separately shuffled review batch. Keep the key private."""
    rng = Random(seed)
    pairs = sorted(rows, key=lambda r: r["id"])
    rng.shuffle(pairs)
    choices = ["v2", "lite"] * (len(pairs) // 2) + ["v2"] * (len(pairs) % 2)
    rng.shuffle(choices)
    ballots = []
    mapping = {}
    for r, side in zip(pairs, choices, strict=True):
        ref = r["id"]
        prompt = prompts[ref]

        def text(arm, r=r):
            d = r[arm]
            return [
                leads[r["id"]],
                *[
                    docs[t]["lines"][v]
                    for t, v in zip(d["claims"], d["variants"], strict=True)
                ],
            ]

        a, b = text(side), text("lite" if side == "v2" else "v2")
        require(
            digest(a) == r[side]["display"]
            and digest(b) == r["lite" if side == "v2" else "v2"]["display"],
            "TAMPERED",
        )
        code = digest([seed, ref])[:12]
        ballots.append(
            {
                "code": code,
                "question": prompt["probe"],
                "work": prompt["work"],
                "stage": prompt["stage"],
                "state": prompt["state"],
                "A": a,
                "B": b,
            }
        )
        mapping[code] = {"id": ref, "A": side}
    return ballots, mapping


PIN = "4459e34d807210548e1b227934392a0e169bcf921f025bc5eb200d0ccc4bed5d"
PAIRS = "0b8113e34732c9b3c98cdf176a30aa78c6a8d60383bd324dee24e3238e1b67aa"
RECEIPTS = "49b0abaad6a2ff46f49fd9ae579bd8c7cdf14c1752ff5b7bac84c6808a7de7c0"
START = "ad8ef84fdbf5f229c7767a6a475044d1f7b4f119d86cf69149b466eeb426a306"


def sealed():
    plan = read(HOME / "plan.json")
    require(
        digest(plan) == PIN
        and digest(read(HOME / "started.json")) == START
        and read(HOME / "closed.json")
        == {"pin": PIN, "pairs": PAIRS, "receipt": RECEIPTS},
        "NOT_SEALED",
    )
    waves = read(SOURCE / "inputs.json")
    require(digest(waves) == INPUT and plan["kb"] == CATALOG, "INPUT_CHANGED")
    rows = [read(HOME / "pairs" / (r["ref"] + ".json")) for wave in waves for r in wave]
    calls = receipts(HOME, RUN)
    initial = receipts(SOURCE, RUN)
    require(
        digest(rows) == PAIRS
        and digest(calls) == RECEIPTS
        and digest(initial) == K0_RECEIPTS,
        "TAMPERED",
    )
    check_calls(calls, plan, rows)
    require(
        len({c["wire"] for c in initial + calls}) == len(initial + calls) == 139,
        "REPLAY",
    )
    # Only open the author key once both journals and the paired output are sealed.
    labels = read(SOURCE / "referee/gold.json")
    require(digest(labels) == GOLD == plan["gold"], "LABEL_DRIFT")
    check_pairs(labels.keys(), rows)
    return rows, labels, calls, initial


def ballots(rows):
    from .experiment import bundle
    from .plan import permitted

    permitted("display")
    catalog = read(SOURCE / "source.json")
    inputs = read(SOURCE / "inputs.json")
    require(digest(catalog) == CATALOG and digest(inputs) == INPUT, "KB_DRIFT")
    docs = {c["topic"]: c for c in catalog}
    prompts = {r["ref"]: r for wave in inputs for r in wave}
    leads = {}
    templates = {t["text"] for t in bundle().templates.values()}
    for r in rows:
        d = r["v2"]
        texts = [
            docs[t]["lines"][v] for t, v in zip(d["claims"], d["variants"], strict=True)
        ]
        (leads[r["id"]],) = [
            s for s in templates if digest([s, *texts]) == d["display"]
        ]
    return blind(rows, prompts, docs, leads)
