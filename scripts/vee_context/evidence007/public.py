"""Read an anonymized scorecard. No provider, inference, or reservation path."""

import csv
import hashlib
import io
import math
from collections import Counter
from pathlib import Path

from ..pairs import require
from .metrics import ARMS, DONE, REFERENCE, summarize

PUBLIC = Path(__file__).resolve().parents[3] / "reports/vee-007-evidence.csv"
SHA256 = "aa9385478e69dcfa0b4dc6e06e2b483babca9ae7b08581e1af5629b2848e4e06"
SIZES = {
    "dev": 3,
    "confirm": 9,
    "verify": 9,
    "judge": 9,
    "final": 6,
    "holdout": 6,
    "alpha": 6,
    "beta": 6,
    "review": 9,
    "scope": 9,
    "topic": 9,
    "usage": 9,
    "wording": 9,
    "xcheck": 9,
    "yield": 9,
    "zenith": 9,
    "mapping": 9,
    "narration": 9,
    "observation": 9,
    "proof": 9,
    "quartz": 9,
}
REPLICATES = ("alpha", "beta")
CONFIRMATIONS = {
    "quartz": "217e304f938e4c3bac91438a2f6061cb3a699c2c4d6724521e4e8304059050e6",
    "proof": "184679a49b2c86867550e7f53bc3c7f854757bdd4f83a10767cb04574fa2c1ef",
    "observation": "bbc5cbdf3e39f962a967715d62fba0609bed0b91e64bc08bcf74ffc737f9858e",
    "narration": "f319427c23b949c01acd68e633fbe4b61bb3cbb504cdf8f2398accfd68cc1097",
    "mapping": "374bbf4353d0e999386211ef62987d2159daa263f35d6b7dbf186eb1ef88e1c8",
    "zenith": "b4d33e183fbf2a34c2e46c1a2cd2f6a5ef66b8cbafb3e40f59588922ed144acc",
    "yield": "3defd69cec7e56a0534988c3541820b4b8da25c698c526a0b81e21624f234ac0",
    "xcheck": "e408ce357a796c9962c45ffa89288d1cef235fa847237f3efda8946b65b0574e",
    "wording": "f7515fada0921e07695a202158ebfbd24198a801154adbbc60c3a2bb042dc12b",
    "review": "dcb2f879762745b4bf5bb49283f12257b210d43bbbad8505ed76af0f6a59132e",
    "scope": "2a7698b119e20cb6a4ab1fbbad7508f0caf86248c3ba575fb09bc8142307a8e5",
    "topic": "e6ba3192695760c11b5d4f1b16874a43a2f413f79906912ba766e4af76e8146a",
    "usage": "8c612f3fb0da554f67b5ab76dcbc04777364c3f422af800c83db1878b9225a76",
}
INFO = (
    "code",
    "cluster",
    "kind",
    "work",
    "stage",
    "orthography",
    "need",
    "wave",
    "reason",
    "prior_gate",
    "prior_reason",
    "lookup",
    "action_ok",
    "calls",
    "first_hit",
    "rank_mask",
    "last",
    "covered",
    "rescued",
)
INTS = {"rank_mask", "cluster", "need", "wave", "calls", "last"}
BITS = {"lookup", "action_ok", "first_hit", "covered", "rescued", "ok"}


def fields(arm):
    return ("count", "matches", "ok") + (() if arm == "raw" else ("ms",))


def dump_tables(tables):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["trial", *INFO, *(a + "_" + k for a in ARMS for k in fields(a))])
    for name, rows in tables.items():
        for r in rows:
            flat = [
                name,
                *(r[k] for k in INFO),
                *(r[a][k] for a in ARMS for k in fields(a)),
            ]
            writer.writerow([int(x) if isinstance(x, bool) else x for x in flat])
    return buf.getvalue()


def bit(text):
    require(text in {"0", "1"}, "BAD_BOOLEAN")
    return text == "1"


def parse(row):
    r = {
        k: int(row[k]) if k in INTS else bit(row[k]) if k in BITS else row[k]
        for k in INFO
    }
    require(
        0 <= r["need"] <= 3
        and 0 <= r["last"] <= 6
        and 0 <= r["calls"] <= 2
        and (not r["rescued"] or r["covered"] and r["last"] > 5),
        "BAD_CASE",
    )
    require(
        r["work"] in {"pay", "screen", "install"}
        and r["stage"] in {"before", "preparing", "done"}
        and r["orthography"] in {"ascii", "marked"},
        "BAD_SLICE",
    )
    mask = r["rank_mask"]
    require(
        0 <= mask < 64
        and bool(mask & 1) == r["first_hit"]
        and mask.bit_count() <= r["need"]
        and (mask.bit_length() if mask.bit_count() == r["need"] else 0) == r["last"]
        and (
            mask.bit_count() == r["need"] or r["reason"] in {"EMBED_ERROR", "TIMEOUT"}
        ),
        "BAD_RANKING",
    )
    for a in ARMS:
        side = {}
        for k in fields(a):
            s = row[a + "_" + k]
            side[k] = bit(s) if k == "ok" else float(s) if k == "ms" else int(s)
        require(
            0 <= side["matches"] <= min(side["count"], r["need"])
            and side["count"] <= 3,
            "BAD_MATCHES",
        )
        if "ms" in side:
            require(math.isfinite(side["ms"]) and side["ms"] > 0, "BAD_CLOCK")
        complete = side["matches"] == side["count"] == r["need"]
        if r["lookup"] and a in ("guarded", "raw") and r["reason"] not in DONE:
            require(not side["ok"] or (a == "raw" and complete), "INVALID_RESULT")
        else:
            require(complete == side["ok"], "INCONSISTENT")
        r[a] = side
    return r


def replication(tables):
    """Offset source group and wave identifiers. Never pool tuning batches."""
    return summarize(
        [
            r | {"wave": r["wave"] + 3 * i, "cluster": r["cluster"] + 6 * i}
            for i, name in enumerate(REPLICATES)
            for r in tables[name]
        ]
    )


def recount(path=PUBLIC):
    text = path.read_text(encoding="utf8")
    require(hashlib.sha256(text.encode()).hexdigest() == SHA256, "EXPORT_CHANGED")
    tables = {name: [] for name in SIZES}
    for row in csv.DictReader(text.splitlines()):
        name = row.pop("trial")
        require(name in tables, "UNKNOWN_TRIAL")
        case = parse(row)
        require(
            bool(case["prior_reason"]) == (name in REFERENCE and case["lookup"])
            and case["prior_gate"]
            == (REFERENCE.get(name, "") if case["lookup"] else ""),
            "BAD_PRIOR",
        )
        tables[name].append(case)
    require(dump_tables(tables) == text, "INVALID_EXPORT")
    out = {}
    for name, n in SIZES.items():
        rows = tables[name]
        require(
            len(rows) == n * 15
            and [r["code"] for r in rows]
            == [name[0].upper() + f"{i + 1:03}" for i in range(len(rows))]
            and Counter(r["cluster"] for r in rows) == {i + 1: 15 for i in range(n)}
            and Counter(r["wave"] for r in rows) == {1: n * 5, 2: n * 5, 3: n * 5}
            and sum(r["lookup"] for r in rows) == 13 * n
            and sum(bool(r["need"]) for r in rows) == 8 * n,
            "UNPAIRED",
        )
        out[name] = summarize(rows)
    out["combined"] = replication(tables)
    return out


def verify_private(results):
    """Additional check with read-only, local, sealed records."""
    from ..paired007.audit import spend
    from ..pairs import digest, read
    from .audit import report, sealed
    from .study import COHORTS, HOME, old_wires

    tables = {}
    seen, _, _ = old_wires([], [])
    groups = {}
    plans = []
    live = []
    all_groups = set()
    split = {"index": [], "embed": [], "lite": []}
    for name, size in SIZES.items():
        frames = sealed(name)
        table, _, _, calls = frames
        plan = read(HOME / name / "plan.json")
        clusters = {label["cluster"] for label in frames[2].values()}
        require(
            len(clusters) == size and all_groups.isdisjoint(clusters),
            "CLUSTER_REUSE",
        )
        all_groups.update(clusters)
        if name in CONFIRMATIONS:
            require(
                plan["replication"] == {name: list(COHORTS[name][2:])}
                and digest(plan) == CONFIRMATIONS[name]
                and (
                    name not in REFERENCE
                    or REFERENCE[name] in plan["criteria"]["paired"]
                )
                and plan["criteria"]["refusal_precision"] == 0.95
                and plan["criteria"]["refusal_recall"] == 0.90,
                "PLAN_DRIFT",
            )
        possible = [w for options in plan["allow"].values() for w in options]
        require(
            plan["history"]["digest"] == digest(sorted(seen))
            and plan["history"]["count"] == len(seen)
            and len(possible) == len(set(possible))
            and seen.isdisjoint(possible),
            "REPLAY",
        )
        if name in REPLICATES:
            plans.append(plan)
            live.extend(calls)
            lookup_ids = {r["ref"] for r in frames[1]}
            for c in calls:
                role = (
                    "lite"
                    if c["step"] == "G3"
                    else "embed"
                    if c["data"]["id"] in lookup_ids
                    else "index"
                )
                split[role].append(c)
            groups[name] = {label["cluster"] for label in frames[2].values()}
        seen.update(c["wire"] for c in calls)
        tables[name] = table
        details = report(name, frames)
        usage = details.pop("usage")
        require(details == results[name], "SUMMARY_DRIFT")
        results[name] = {**details, "usage": usage, "manifest": digest(plan)}
    require(
        len(seen) == 485 + sum(results[k]["usage"]["all"]["calls"] for k in SIZES),
        "UNSETTLED",
    )
    require(dump_tables(tables) == PUBLIC.read_text(encoding="utf8"), "EXPORT_CHANGED")
    require(
        all(
            p["replication"] == {k: list(COHORTS[k][2:]) for k in REPLICATES}
            for p in plans
        )
        and all(
            plans[0][f] == plans[1][f]
            for f in (
                "source_code",
                "criteria",
                "models",
                "index",
                "policy",
                "bundle",
                "fallback_ms",
                "deadline_ms",
            )
        )
        and len(set.union(*groups.values()))
        == sum(len(g) for g in groups.values())
        == 12
        and replication(tables) == results["combined"],
        "REPLICATION_DRIFT",
    )
    results["combined"]["usage"] = {
        "all": spend(live),
        **{s: spend(entries) for s, entries in split.items()},
    }
    from .costs import FILE, dump_costs

    require(
        FILE.read_text(encoding="utf8")
        == dump_costs({k: results[k]["usage"] for k in SIZES}),
        "COST_EXPORT_CHANGED",
    )
    return results
