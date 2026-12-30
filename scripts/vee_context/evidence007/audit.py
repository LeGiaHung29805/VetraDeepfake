"""Open the author labels only after checking complete immutable live receipts."""

import math

from ..latency.report import receipts
from ..paired007.audit import spend
from ..paired007.experiment import bundle
from ..pairs import digest, read, require
from ..retrieve import cosine, order
from .metrics import REFERENCE, score, summarize
from .study import COHORTS, HOME, TOP_K

MODEL_METADATA = {
    "gemini-3.5-flash-lite": "1c16fb8a8ac0f002aa3f4d9d567000ae490b3c791893cf65b1e974e00e81ebd5",
    "gemini-embedding-2": "c20266f4fb7bf83c8b47db31cdd446d6fb8f1821e5bd2585b90333dc7aaad30f",
}


PINS = {
    "quartz": "c1aa2423b75c762389a5821859ffb58e5fcf66efd6a620252a9e9d59b2d65d22",
    "proof": "f1e235cc31692e02f15b200b0c186ed352716b25335d01468038ca429a29ed23",
    "observation": "d21522e2be4de05c2c6e9cb1da2cc126f64b74a540e08250c221642cf446521d",
    "narration": "a99bd94673df77c15f81af6de2f568b746f453e1bf3b6fd2f2de4ee145d55a22",
    "mapping": "f6427fcbf1fc16b116fc3e00dbb4edc6ac7fbca59d9f5a5b11ea85f46d9491b3",
    "zenith": "cca3a06eaa1c33726dcaa45a594a5c281ec4bdb41562c946ff5a62a1fc21ecab",
    "yield": "fb55fc2ed1b0dffac781bed4c8077f4e60403bb14f7bb242923ded8699a1adcb",
    "xcheck": "e80487f343fa2b131c4ceb3ad825991384cc48b9afd268682bf0edfac83c05ea",
    "wording": "7111767474462aa4439e4eea8631d6fc364a0b1b95c4e062e19dda923d117b79",
    "usage": "a0b4d127ceec60bb7dc4ad402bad38447b43ff121d5aa4a302e83293090b29d5",
    "topic": "e2c354625ec2293691c108a15fbf8004923afb4582e1a377e0934b07e4107fda",
    "scope": "7811f5c0df5045ccea75961884fbf28533e5b1df9590dddb8d6feef7c98eab65",
    "review": "c3f001aba93148dc99af6176e00d4c6222375d7694a81c3aeb10ecf6a818d26b",
    "beta": "c6c2b969c6068b0a79062ddc2fcc3eed9b4e7bf0ba4bf3d91d5e70a201c9bfb8",
    "alpha": "ad26bb5312c34315949d02f9306270d980c52898ea429b38be16b67af08ac64e",
    "holdout": "b91f58527a76d58a4b71a40c78b48f09ce65888e09ce77a27a367eb093938d53",
    "final": "fd6ee5c10309c0331e846fe9263d3e2d42ee1d886ac16747c3879b53f335ff65",
    "judge": "b2dc6098677e523f552b6081ab36838c340be6ee84973820149934e347e12941",
    "verify": "f7196dc92ebe53b3253f50ae432d09b048ab4bcbd79d915e369103f8565fa92d",
    "confirm": "181522711f1111bfc1b904ae18672136a209983de5e20c93fd72756e77b13f6c",
    "dev": "4b96a8bda136be08d163c340919e2f815ebb677cd0dc40fb1af61bdbf49eb89d",
}


def verify_displays(row, lines, leads):
    """Ensure the same V2 lead and verbatim scoped excerpts reached the client."""
    possible = set(leads)
    for arm in ("v2", "accents", "guarded"):
        side = row[arm]
        suffix = [lines[k] for k in side["claims"]]
        if arm == "guarded" and not suffix and side["action"] == "VERIFY":
            suffix.append(
                "Mình chưa đủ căn cứ để chỉ đúng mục cho toàn bộ yêu cầu này."
            )
        possible = {
            lead for lead in possible if digest([lead, *suffix]) == side["display"]
        }
    require(len(possible) == 1, "DISPLAY_DRIFT")


def check_rows(rows, ledger, plan, catalog, folder, probes):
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
            and stage in ("EMB", "G3")
            and d["model"]
            == ("gemini-embedding-2" if stage == "EMB" else "gemini-3.5-flash-lite")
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
    lines = {c["topic"]: c["lines"][0] for c in catalog}
    leads = {t["text"] for t in bundle().templates.values()}
    for r in rows:
        ref = r["ref"]
        p = probes[ref]
        legal = {
            s["topic"]
            for s in catalog
            if (s["work"], s["stage"], s.get("view_id"))
            == (p["work"], p["stage"], p.get("view_id"))
        }
        require(
            len(legal) == 6
            and all(set(r[a]["claims"]) <= legal for a in ("v2", "accents", "guarded")),
            "BAD_SCOPE",
        )
        verify_displays(r, lines, leads)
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
            and (not gen or emb and emb["state"] == "SUCCEEDED")
            and (p["state"] == "ok") == d["lookup"]
            and (not d["lookup"] or len(legal) == 6)
            and (not d["lookup"] or d["action"] == "VERIFY"),
            "CALL_MISMATCH",
        )
        reference = REFERENCE.get(plan["run"].removeprefix("guard-"))
        if reference:
            require(
                (reference in d) == ("raw" in d)
                and not (set(REFERENCE.values()) - {reference}) & d.keys()
                and (
                    "raw" in d
                    or not d["lookup"]
                    or d["reason"] in {"TIMEOUT", "EMBED_ERROR", "MODEL_ERROR"}
                ),
                "UNPAIRED_FILTER",
            )
        if gen and gen["state"] != "SUCCEEDED":
            require(
                gen["state"] == "REJECTED"
                and gen["data"]["error"] == "INVALID_RANK"
                and d["reason"] == "MODEL_ERROR"
                and not d["claims"]
                and "raw" not in d,
                "UNSUPPORTED_FALLBACK",
            )
        if "ranked" in d:
            require(set(d["ranked"]) == legal, "MISSING_CANDIDATE")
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


def check_interruption(root, pin, rows, calls):
    """Pin both sides of the single authorized continuation, including the rejection."""
    snap = read(root / "halted.json")
    require(
        digest(snap)
        == "cbff9dc086117153c4670a33e68b612a09a96261571d9e97cd1044a838a53f16"
        and snap["pin"] == pin
        and snap["halt"] == "HTTP_429"
        and snap["receipts"] == digest(calls[: snap["calls"]])
        and snap["results"] == digest(rows[: snap["count"]]),
        "CHECKPOINT_DRIFT",
    )
    remaining = {r["ref"] for r in rows[snap["count"] :] if r["guarded"]["lookup"]}
    suffix = [(c["data"]["id"], c["step"]) for c in calls[snap["calls"] :]]
    rejected = calls[snap["calls"] - 1]
    stopped = rows[snap["count"] - 1]
    require(
        rejected["state"] == "REJECTED"
        and rejected["step"] == "EMB"
        and rejected["data"]["error"] == snap["halt"]
        and rejected["data"]["id"] == stopped["ref"]
        and rejected["paid"] is None
        and stopped["guarded"]["reason"] == "EMBED_ERROR"
        and not stopped["guarded"]["claims"]
        and len(rows) - snap["count"] == 54
        and len(remaining) == 48
        and len(set(suffix)) == len(suffix)
        and all(ref in remaining and step in {"EMB", "G3"} for ref, step in suffix)
        and not any(
            c["data"]["id"] == stopped["ref"] and c["step"] == "G3" for c in calls
        ),
        "SUFFIX_DRIFT",
    )


def sealed(name):
    root = HOME / name
    closing = read(root / "closed.json")
    plan = read(root / "plan.json")
    started = read(root / "started.json")
    require(
        started["metadata"] == MODEL_METADATA
        and set(plan["models"]) == set(MODEL_METADATA),
        "MODEL_CHANGED",
    )
    n, cap, qs, kb, targets = COHORTS[name]
    require(
        (plan["inputs"], plan["cards"], plan["gold"], plan["budget"])
        == (qs, kb, targets, cap)
        and plan["reserved_max"] <= cap
        and plan["generation"] == 13 * n
        and plan["embedding"] == 19 * n,
        "PLAN_MISMATCH",
    )
    require(
        digest(closing) == PINS[name]
        and digest(plan) == closing["pin"] == started["pin"],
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
    probes = {q["ref"]: q for w in inputs for q in w}
    require(
        len(probes) == 15 * n
        and len(docs) == 6 * n
        and [(i, q["ref"]) for i, w in enumerate(inputs, 1) for q in w]
        == [(r["wave"], r["ref"]) for r in rows],
        "WRONG_WAVE",
    )
    journal = check_rows(rows, calls, plan, docs, root, probes)
    if name == "proof":
        check_interruption(root, started["pin"], rows, calls)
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
    if name in {"narration", "observation", "proof", "quartz"}:
        pairs = {(probes[ref].get("view_id"), g["cluster"]) for ref, g in gold.items()}
        require(
            len(pairs) == len(codes) == len({v for v, _ in pairs}) == n
            and all(v for v, _ in pairs)
            and all(p["work"] == "screen" for p in probes.values()),
            "VIEW_DRIFT",
        )
    table = []
    for i, r in enumerate(rows, 1):
        label = gold[r["ref"]]
        require(
            set(label["topics"]) <= set(r["guarded"].get("ranked", []))
            or r["guarded"]["reason"] in {"EMBED_ERROR", "TIMEOUT"},
            "ILLEGAL_LABEL",
        )
        probe = probes[r["ref"]]
        count = sum((r["ref"], step) in journal for step in ("EMB", "G3"))
        table.append(
            score(name[0].upper() + f"{i:03}", codes[label["cluster"]], r, label, count)
            | {
                "prior_gate": REFERENCE.get(name, "") if r["guarded"]["lookup"] else "",
                "prior_reason": (
                    r["guarded"].get(REFERENCE[name], r["guarded"]["reason"])
                    if name in REFERENCE and r["guarded"]["lookup"]
                    else ""
                ),
                "work": probe["work"],
                "stage": probe["stage"],
                "orthography": "ascii" if probe["probe"].isascii() else "marked",
            }
        )
    return table, rows, gold, calls


def report(name, frames=None):
    table, _, _, calls = frames or sealed(name)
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
