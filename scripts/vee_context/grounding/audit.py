"""Paired post-hoc study. Inspect sealed LIVE receipts without dispatch or recovery."""

from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter_ns

from ..controller import grade_data, truth
from ..experiment import corpus_pin, dev_cutoffs, prepare
from ..followup.study import ANCHORS
from ..lesson import MODES, cited_call, vector
from ..lite import snapshot
from ..measure import accounting, value
from ..pairs import ROOT, digest, implementation, require, rights
from ..report import live_cost, times
from ..retrieve import choose, order, pack, requirements, scores, search_text, top
from ..run import resolve
from ..score import rate
from .consensus import consensus, prove

RUN = "ctx-c05-261228-a"
PIN = "c8797060511fb925139dba53bea36e59512a8aaf59a1030c034e68c26548fc5d"
BASE = "K0/Q1"
CANDIDATE = BASE + "/SET"


def available(manifest):
    rights(manifest["rights"], "local")
    folders = (
        ROOT / "runs" / RUN,
        ROOT / "lab-01",
        truth(manifest["release"]).parent,
        ROOT / "runs" / manifest["source"]["run"],
    )
    require(
        not (ROOT / "STOP").exists()
        and not any((f / "revoked").exists() for f in folders),
        "REVOKED",
    )


def archive():
    plan, manifest, rows = resolve(ROOT / "runs" / RUN)
    require(
        plan["path"] == "lab-01/manifest.json"
        and digest(manifest) == PIN
        and corpus_pin() == manifest["corpus"],
        "INVALID_PARENT",
    )
    available(manifest)
    _, _, source, views = prepare(rows, manifest["source"]["run"])
    require(source == manifest["source"], "SOURCE_CHANGED")
    meta, records = snapshot(RUN)
    require(meta[1] == PIN and digest(records) == ANCHORS[RUN], "BAD_RECEIPT")
    calls, vectors, _ = accounting(rows, views, records)
    return manifest, rows, views, calls, vectors


def legacy(view, raw, cuts):
    cards = {c.key: c for c in view["legal"]}
    priority = {k: c.priority for k, c in cards.items()}
    needs = requirements(view["query"]["Q0"], view["legal"])
    for method, dist in raw.items():
        ranked = [cards[k] for k in order(dist, priority)[:3]]
        bundle = pack(ranked, needs)
        selected = choose(top(dist, priority), cuts.get(method))
        yield method, bundle if selected in {c.key for c in bundle} else ()


def decision(view, raw, cuts, calls, denied):
    bundle = consensus(view, raw, cuts, denied)
    if not bundle:
        return (), None
    local = prove(view, bundle, view["signals"], denied)
    # Exact wire only. Do not transfer an accepted answer across bundles or questions.
    task = cited_call(view, bundle)
    rec = calls.get(task.wire) if task else None
    if not value(rec):
        return local["claims"], None
    verified = prove(view, bundle, view["signals"], denied, value(rec))
    return local["claims"], {
        "claims": verified["claims"],
        "ms": rec["data"]["validated_ms"],
    }


def predict(rows, views, calls, vectors):
    cuts = {mode: dev_cutoffs(mode, vectors) for mode in MODES}
    predictions = defaultdict(dict)
    generation = {}
    for row, view in zip(rows, views, strict=True):
        if view["route"] != "lookup":
            continue
        ref = row["ref"]
        for mode in MODES:
            for question in ("Q0", "Q1"):
                key = mode + "/" + question
                raw = scores(view["legal"], mode, view["query"][question], vectors)
                require("R4" in raw, "MISSING_VECTOR")
                for method, bundle in legacy(view, raw, cuts[mode]):
                    predictions[key + "/" + method][ref] = [c.topic for c in bundle]
                selected, receipt = decision(
                    view,
                    raw,
                    cuts[mode],
                    calls if key == BASE else {},
                    row["withdrawn"],
                )
                predictions[key + "/SET"][ref] = list(selected)
                if key == BASE and receipt:
                    entry = calls[vector(search_text(view["query"]["Q1"])).wire]
                    generation[ref] = receipt | {
                        "combined_ms": entry["data"]["validated_ms"] + receipt["ms"]
                    }
    return dict(predictions), generation, cuts


def challenge(rows, views, vectors, cuts):
    """Fail a controlled change after retrieval without altering the logged responses."""
    checks = Counter()
    for row, view in zip(rows, views, strict=True):
        if view["route"] != "lookup":
            continue
        raw = scores(view["legal"], "K0", view["query"]["Q1"], vectors)
        bundle = consensus(view, raw, cuts["K0"], row["withdrawn"])
        if not bundle:
            continue
        # One independent local control per family. A jointly required source
        # disappearing must invalidate the entire bundle, including a saved reply.
        current = view["signals"]
        local = prove(view, bundle, current)
        probes = [("revision", bundle, [], ())]
        for card in bundle:
            probes.append(("withdraw", bundle, current, (card.family,)))
            probes.append(("omit", tuple(c for c in bundle if c != card), current, ()))
        for fault, material, signals, denied in probes:
            try:
                prove(view, material, signals, denied, local)
            except ValueError as exc:
                require(
                    str(exc) == ("STALE" if fault == "revision" else "MISSING_SUPPORT"),
                    "WRONG_FAILURE",
                )
                checks[fault] += 1
            else:
                raise ValueError("UNSUPPORTED_ANSWER")
    return dict(checks)


def compare(results, labels):
    require(results.keys() <= labels.keys(), "FOREIGN_ID")
    correct = hits = returned = positives = controls = blocked = 0
    for ref, row in labels.items():
        needs = set(row["needs"])
        got = results.get(ref, [])
        hits += len(set(got) & needs)
        returned += len(got)
        if needs:
            positives += 1
            correct += sorted(got) == sorted(needs)
        else:
            controls += 1
            blocked += not got
    return {
        "all_required": rate(correct, positives),
        "source_precision": rate(hits, returned),
        "controls": rate(blocked, controls),
    }


def timing(rows, views, calls, vectors, cuts, repetitions=10):
    observations = []
    for _ in range(repetitions):
        for r, v in zip(rows, views, strict=True):
            if v["route"] != "lookup":
                continue
            start = perf_counter_ns()
            raw = scores(v["legal"], "K0", v["query"]["Q1"], vectors)
            decision(v, raw, cuts["K0"], calls, r["withdrawn"])
            observations.append((perf_counter_ns() - start) / 1e6)
    return times(observations)


def study():
    manifest, rows, views, calls, vectors = archive()
    predictions, gen, cuts = predict(rows, views, calls, vectors)
    blocked = challenge(rows, views, vectors, cuts)
    latency = timing(rows, views, calls, vectors, cuts)
    available(manifest)
    gold = grade_data(manifest)
    require(set(gold) == {r["ref"] for r in rows}, "INVALID_LABELS")
    accepted = {
        ref: d
        for ref, d in gen.items()
        if sorted(d["claims"]) == sorted(gold[ref]["needs"])
    }
    code = {
        p.name: p.read_text(encoding="utf8") for p in Path(__file__).parent.glob("*.py")
    }
    pin = digest([PIN, ANCHORS[RUN], implementation(), digest(code), cuts])
    usage = live_cost([r for r in calls.values() if r["step"] in ("EMB", "G4a", "G4b")])
    return {
        "cohort": "DEV_ONLY",
        "manifest": pin,
        "parent": PIN,
        "new_calls": 0,
        "predictions": digest(predictions),
        "routes": dict(Counter(v["route"] for v in views)),
        "rank": {key: compare(group, gold) for key, group in predictions.items()},
        "blocked_local_changes": blocked,
        "cached_local_ms": latency,
        "historical_usage": usage,
        "g4a": {
            "verified": len(accepted),
            "planned": sum(bool(g["needs"]) for g in gold.values()),
            "claims": sum(len(r["claims"]) for r in accepted.values()),
            "old_gate": sum(bool(predictions[BASE + "/R4"].get(k)) for k in accepted),
            "within_ms": {
                str(t): sum(r["combined_ms"] <= t for r in accepted.values())
                for t in (1000, 3000, 10000)
            },
        },
    }
