"""Open the author labels only after checking complete immutable live receipts."""

import math

from ..latency.report import receipts
from ..paired007.audit import spend
from ..paired007.experiment import bundle
from ..pairs import digest, read, require
from ..retrieve import cosine, order
from .metrics import score, summarize
from .study import HOME, TOP_K

PINS = {
    "verify": "f7196dc92ebe53b3253f50ae432d09b048ab4bcbd79d915e369103f8565fa92d",
    "confirm": "181522711f1111bfc1b904ae18672136a209983de5e20c93fd72756e77b13f6c",
    "dev": "4b96a8bda136be08d163c340919e2f815ebb677cd0dc40fb1af61bdbf49eb89d",
}


def check_rows(rows, ledger, plan, catalog, folder):
    n = sum(1 for row in rows if row["guarded"]["lookup"])
    require(
        n == plan["generation"] and n + len(catalog) == plan["embedding"], "BAD_SCOPE"
    )
    journal = {}
    vectors = {}
    for entry in ledger:
        d = entry["data"]
        key, stage, wire = d["id"], entry["step"], entry["wire"]
        require(
            d["kind"] == "LIVE"
            and entry["done"]
            and d["wire"] == wire
            and entry["run"] == plan["run"]
            and entry["task"] == digest([plan["run"], key, stage])
            and (key, stage) not in journal
            and d["model"] in plan["models"]
            and entry["hold"] == plan["allow"][key + "/" + stage][wire],
            "UNPLANNED_CALL",
        )
        journal[key, stage] = entry
        if entry["state"] == "SUCCEEDED" and stage == "EMB":
            vec = read(folder / "vectors" / (wire + ".json"))
            require(
                len(vec) == 768
                and math.isclose(math.hypot(*vec), 1, abs_tol=1e-8)
                and digest(vec) == d["vector"],
                "VECTOR_DRIFT",
            )
            vectors[key] = vec
    require(
        len({entry["wire"] for entry in ledger}) == len(ledger)
        and sum(
            entry["paid"] if entry["paid"] is not None else entry["hold"]
            for entry in ledger
        )
        <= plan["budget"],
        "BUDGET_OR_REPLAY",
    )
    releases = {
        s["topic"]: digest([plan["policy"]["revision"], s["topic"]])[:12]
        for s in catalog
    }
    require(set(releases.values()) <= vectors.keys(), "MISSING_INDEX")
    for r in rows:
        ref = r["ref"]
        d = r["guarded"]
        require(
            all(
                len({r[a][k] for a in ("v2", "accents", "guarded")}) == 1
                for k in ("lookup", "rule", "policy", "action")
            ),
            "V2_DRIFT",
        )
        emb = journal.get((ref, "EMB"))
        gen = journal.get((ref, "G3"))
        require(
            bool(emb) == d["lookup"]
            and (not gen or emb)
            and (not d["lookup"] or d["action"] == "VERIFY"),
            "CALL_MISMATCH",
        )
        if "ranked" in d:
            ranks = {
                topic: cosine(vectors[ref], vectors[releases[topic]])
                for topic in d["ranked"]
            }
            require(
                d["dense"] == ranks and order(ranks, releases) == d["ranked"],
                "RANK_DRIFT",
            )
            selected = d.get("shortlist", d["ranked"][:TOP_K])
            require(
                len(selected) == len(set(selected)) == TOP_K
                and set(selected) <= set(d["ranked"]),
                "BAD_SHORTLIST",
            )
        if "raw" in d:
            require("ranked" in d, "NO_RANKING")
            require(
                gen
                and gen["state"] == "SUCCEEDED"
                and gen["data"]["proposal"] == d["raw"]
                and set(gen["data"]["candidates"]) == set(selected)
                and set(d["raw"]) <= set(selected),
                "UNVERIFIED_SELECTION",
            )
        if d["claims"]:
            require(
                bool(d["lookup"])
                and d["reason"] == "SUPPORTED"
                and sorted(d["raw"]) == sorted(d["claims"]),
                "UNSUPPORTED_DISPLAY",
            )
    return journal


def sealed(name):
    root = HOME / name
    closing = read(root / "closed.json")
    plan = read(root / "plan.json")
    require(
        digest(closing) == PINS[name]
        and digest(plan) == closing["pin"] == read(root / "started.json")["pin"],
        "UNSEALED",
    )
    inputs = read(root / "waves.json")
    docs = read(root / "cards.json")
    require(
        digest(inputs) == plan["inputs"]
        and digest(docs) == plan["cards"]
        and bundle().digest == plan["bundle"],
        "DATA_DRIFT",
    )
    rows = [read(root / "results" / (r["ref"] + ".json")) for w in inputs for r in w]
    calls = receipts(root, plan["run"])
    require(
        digest(rows) == closing["results"] and digest(calls) == closing["receipts"],
        "RECEIPT_DRIFT",
    )
    journal = check_rows(rows, calls, plan, docs, root)
    gold = read(root / "referee/labels.json")
    require(
        digest(gold) == plan["gold"]
        and len(gold) == len(rows)
        and {r["ref"] for r in rows} == gold.keys(),
        "LABEL_DRIFT",
    )
    codes = {
        k: i for i, k in enumerate(sorted({g["cluster"] for g in gold.values()}), 1)
    }
    table = []
    for i, r in enumerate(rows, 1):
        label = gold[r["ref"]]
        count = sum((r["ref"], step) in journal for step in ("EMB", "G3"))
        table.append(
            score(name[0].upper() + f"{i:03}", codes[label["cluster"]], r, label, count)
        )
    return table, rows, gold, calls


def report(name):
    table, _, _, calls = sealed(name)
    release = read(HOME / name / "plan.json")["policy"]["revision"]
    doc_keys = {
        digest([release, d["topic"]])[:12] for d in read(HOME / name / "cards.json")
    }
    result = summarize(table)
    result["usage"] = {
        "all": spend(calls),
        "index": spend([c for c in calls if c["data"]["id"] in doc_keys]),
        "embed": spend(
            [c for c in calls if c["step"] == "EMB" and c["data"]["id"] not in doc_keys]
        ),
        "lite": spend([c for c in calls if c["step"] == "G3"]),
    }
    return result
