"""Reconcile both diagnostics. Nothing here can launch a generation or read credentials."""

import csv
import io

from ..latency.report import receipts
from ..pairs import digest, read, require
from .audit import sealed, spend, summarize
from .focus import BUDGET, CATALOG2, GOLD2, IN2, LAB, TRIAL
from .score import check_pairs, correct, grade

PIN2 = "fce89c4de42177f33a97a0f9422cc8a5a778173edb673c50b6be3e6327a35038"
RECEIPTS2 = "56fffd9332b3a58c78cec7c943d05ffa846fd54438a1ac3357c558f3e3e7bf97"
PAIRS2 = "305263ca9a8e36e435f16bf9d62311f283de93e126267192d86ce0c94e4e6d8a"
START2 = "3b90f229527ba457fca0af6ce31cb63a9c091eb13edafe30825881e75181876b"


def focus_receipts():
    plan = read(LAB / "plan.json")
    waves = read(LAB / "inputs.json")
    require(
        digest(plan) == PIN2
        and digest(read(LAB / "started.json")) == START2
        and digest(waves) == IN2
        and plan["kb"] == CATALOG2
        and read(LAB / "closed.json")
        == {"pin": PIN2, "pairs": PAIRS2, "receipt": RECEIPTS2},
        "NOT_SEALED",
    )
    rows = [read(LAB / "pairs" / (p["ref"] + ".json")) for wave in waves for p in wave]
    calls = receipts(LAB, TRIAL)
    require(digest(rows) == PAIRS2 and digest(calls) == RECEIPTS2, "INVALID_RECEIPT")
    for r, c, reservation in zip(rows, calls, plan["allow"], strict=True):
        d = c["data"]
        require(
            reservation == [r["id"], c["step"], c["wire"], c["hold"]]
            and d["wire"] == c["wire"]
            and c["task"] == digest([TRIAL, r["id"], "G3"])
            and c["done"]
            and d["kind"] == "LIVE"
            and d["id"] == r["id"]
            and d["display"] == r["lite"]["display"]
            and len(set(d["pool"])) == 4
            and d["model"] in plan["models"],
            "INVALID_CALL",
        )
        if c["state"] == "SUCCEEDED":
            require(
                correct(d["proposal"], r["lite"]["claims"])
                and set(d["proposal"]) <= set(d["pool"]),
                "INVALID_CHOICE",
            )
        else:
            require(
                r["lite"]["display"] == r["v2"]["display"]
                and r["lite"]["outcome"] == "FALLBACK",
                "MISSING_FALLBACK",
            )
    require(
        sum(c["paid"] if c["paid"] is not None else c["hold"] for c in calls) <= BUDGET,
        "LIMIT",
    )
    labels = read(LAB / "referee/gold.json")
    require(digest(labels) == GOLD2, "LABEL_DRIFT")
    check_pairs(labels.keys(), rows)
    return rows, labels, calls


def compare(rows, labels):
    base = grade(rows, labels)
    patch = grade([r | {"lite": r["patch"]} for r in rows], labels)
    return base | {"patch": patch["lite"], "patch_vs_v2": patch["paired"]}


def summary():
    first = sealed()
    rows, labels, calls = focus_receipts()
    require(set(first[1]).isdisjoint(labels), "SHARED_CASE")
    all_calls = first[3] + first[2] + calls
    require(len({x["wire"] for x in all_calls}) == len(all_calls) == 175, "REPLAY")
    detail = compare(rows, labels)
    detail["groups"] = {}
    for by in ("group", "kind", "wave"):
        key = {
            r["id"]: r["wave"] if by == "wave" else labels[r["id"]][by] for r in rows
        }
        for value in sorted(set(key.values())):
            subset = [r for r in rows if key[r["id"]] == value]
            detail["groups"][str(value)] = compare(
                subset, {r["id"]: labels[r["id"]] for r in subset}
            )
    detail["cost"] = spend(calls)
    return {
        "cohort": "DEV_ONLY",
        "rag": summarize(*first),
        "selection": detail,
        "total": spend(all_calls),
        "human_review": {"ratings": 0, "kappa": None, "holdout": "BLOCKED"},
    }


def table():
    """No source text, prompt, output, person or credential in the public export."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    methods = ["R1", "R2", "R3", "R4", "R5"]
    w.writerow(
        [
            "trial",
            "code",
            "wave",
            "cluster",
            "kind",
            "need",
            "action",
            "v2_correct",
            "v2_count",
            "v2_ms",
            "patch_correct",
            "patch_count",
            "patch_ms",
            "lite_correct",
            "lite_count",
            "lite_ms",
            "outcome",
            "changed_text",
            *(m + "_last_required_rank" for m in methods),
        ]
    )
    for mode, (rows, labels, *_) in (
        ("rag", sealed()),
        ("selection", focus_receipts()),
    ):
        for i, r in enumerate(rows, 1):
            l = labels[r["id"]]
            need = l["topics"]
            cols = [
                mode,
                mode[0].upper() + f"{i:02d}",
                r["wave"],
                l["group"],
                l["kind"],
                len(need),
                l["action"],
            ]
            for arm in ("v2", "patch", "lite"):
                if arm not in r:
                    cols += [""] * 3
                    continue
                d = r[arm]
                cols += [int(correct(need, d["claims"])), len(d["claims"]), d["ms"]]
            ranks = r["lite"].get("ranks", {})
            cols.extend(
                [r["lite"]["outcome"], int(r["lite"]["display"] != r["v2"]["display"])]
            )
            for m in methods:
                cols.append(
                    max(ranks[m].index(x) + 1 for x in need)
                    if need and set(need) <= set(ranks.get(m, []))
                    else ""
                )
            w.writerow(cols)
    return buf.getvalue()
