"""VT06. Single-use index and offline paired comparison. No live defaults."""

import getpass
import json
import os
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter_ns, sleep
from types import SimpleNamespace

from .vee_context import owner_history, owner_plan, owner_series
from .vee_context.corpus import chunks, eligible
from .vee_context.evidence007 import study
from .vee_context.latency.runtime import Transport
from .vee_context.ledger import Journal
from .vee_context.owner_provider import ContextGemini, SourceIndex, check_models
from .vee_context.paired007.experiment import Document, Input, project
from .vee_context.pairs import check_groups, digest, exclusive, read, require
from .vee_context.provider import embedding, reserve, wire_id
from .vee_context.retrieve import (
    document,
    make_query,
    order,
    pack,
    requirements,
    scores,
    search_text,
)
from .vee_context.score import percentile

HOME = Path("artifacts/lagoon007")
RUN = "lagoon-vt06-311226"
MODES = ("K0", "K1", "K2")
VT05 = "df8d3d64c761debe477faa5b7bdf4ab60dc4322aa52100af98da3abb439fb7da"


class Parent(Document):
    @property
    def sections(self):
        return self.lines


def inputs():
    raw = read(HOME / "input.json")
    cards = [
        Parent(
            c["id"],
            c["work"],
            frozenset({c["stage"]}),
            c["aspect"],
            c["title"],
            tuple(c["lines"]),
            c["priority"],
        )
        for c in raw["cards"]
    ]
    questions = [Input(**r) for r in raw["questions"]]
    require(
        len(cards) == len({c.topic for c in cards}) == 14
        and len({q.ref for q in questions}) == len(questions) == 16,
        "INPUT_COUNT",
    )
    return cards, questions


def prepare(cards, questions):
    texts = {}
    for mode in MODES:
        for _, title, part in chunks(cards, mode):
            texts[document(title, part)] = None
    for q in questions:
        require(len(eligible(cards, q.signals)) == 7, "SCOPE")
        texts[
            search_text(make_query({"probe": q.probe, "signals": q.signals})["Q1"])
        ] = None
    return list(texts)


def plan():
    cards, questions = inputs()
    raw = read(HOME / "input.json")
    catalog = SimpleNamespace(
        questions=questions, cards=cards, release=digest(raw), interfaces={}
    )
    previous, history = owner_history.extend(
        owner_plan.HOME, catalog, *owner_plan.history_for(catalog)
    )
    vt05 = owner_series.verified_after_close(VT05)
    prior = []
    for wave in owner_series.WINDOWS:
        root = owner_plan.NEXT / wave
        data = read(root / "catalog.json")
        prior.extend(q["text"] for q in data["questions"])
        for group in read(root / "plan.json")["allow"].values():
            previous.update(group)
    check_groups(
        [
            {"text": s, "groups": [name], "family": name, "split": name}
            for name, rows in (("old", prior), ("test", [q.probe for q in questions]))
            for s in rows
        ]
    )
    allow = {}
    for i, text in enumerate(prepare(cards, questions)):
        body = embedding(text)
        wire = wire_id("EMB", body)
        require(wire not in previous, "REPLAY")
        previous.add(wire)
        allow[f"d{i}/EMB"] = {wire: reserve("EMB", body)}
    total = sum(sum(x.values()) for x in allow.values())
    require(
        len(allow) <= 72 and total <= 10000 and total + vt05["reserved_max"] <= 120000,
        "BUDGET",
    )
    return {
        "run": RUN,
        "allow": allow,
        "history": history,
        "release": digest(raw),
        "reserved_max": total,
        "gold": digest(read(HOME / "gold.json")),
        "version": "gemini-embedding-2/2/768",
        "policy": study.POLICY,
        "code": digest(
            [study.implementation(), Path(__file__).read_text(encoding="utf8")]
        ),
    }


def live(pin):
    require(
        sys.stdin.isatty()
        and not os.getenv("CI")
        and os.getenv("VETRA_CONTEXT_APPROVED_MANIFEST") == pin,
        "NOT_LOCAL",
    )
    p = read(HOME / "plan.json")
    require(
        pin == digest(p) == digest(plan()) and not (HOME / "outbox.sqlite3").exists(),
        "PLAN_DRIFT",
    )
    study.permit(HOME, "embed")
    exclusive(HOME / "started.json", {"pin": pin})
    key = getpass.getpass("Credential (hidden) ")
    os.environ["GEMINI_API_KEY"] = key
    api = Transport(key)
    del key
    try:
        check_models(ContextGemini(), api)
        with (
            Journal(
                HOME, run=RUN, pin=pin, budget=10000, generation=1, embedding=72
            ) as book,
            ThreadPoolExecutor(1) as io,
        ):
            runner = SourceIndex(HOME, p, book, None, api)
            for i, text in enumerate(prepare(*inputs())):
                value = runner.request(f"d{i}", "EMB", embedding(text), io=io)
                require(
                    value
                    and not book.settings()["halt"]
                    and book.rows()[-1]["paid"] is not None,
                    "HALTED",
                )
                print(i + 1, "recorded", flush=True)
                sleep(2.1)
            exclusive(
                HOME / "closed.json",
                {"receipts": digest(owner_series.receipts(HOME, RUN))},
            )
    finally:
        api.close()


def vectors(pin):
    p = read(HOME / "plan.json")
    require(
        pin == digest(p)
        and digest(read(HOME / "input.json")) == p["release"]
        and digest(read(HOME / "gold.json")) == p["gold"],
        "DRIFT",
    )
    rows = owner_series.receipts(HOME, RUN)
    require(
        len(rows) == len(p["allow"])
        and read(HOME / "closed.json")["receipts"] == digest(rows),
        "PARTIAL",
    )
    result = {}
    for i, (r, text) in enumerate(zip(rows, prepare(*inputs()), strict=True)):
        wire = wire_id("EMB", embedding(text))
        require(
            wire in p["allow"][f"d{i}/EMB"]
            and r["wire"] == wire
            and r["state"] == "SUCCEEDED"
            and r["data"]["kind"] == "LIVE",
            "BAD_VECTOR",
        )
        v = read(HOME / "vectors" / (wire + ".json"))
        require(digest(v) == r["data"]["vector"], "VECTOR_DRIFT")
        result[text] = v
    return result


def predict(v):
    cards, questions = inputs()
    outputs = defaultdict(dict)
    for q in questions:
        item = project(q, cards)
        require(item.action == "VERIFY" and len(item.pool) == 7, "NOT_ELIGIBLE")
        pool = {c.key: c for c in item.pool}
        priorities = {k: c.priority for k, c in pool.items()}
        baseline = [c.topic for c in item.cards]
        outputs["R0/Q1/K0"][q.ref] = (baseline, baseline, None)
        for mode, variant in [("K0", "Q0"), ("K0", "Q1"), ("K1", "Q1"), ("K2", "Q1")]:
            text = q.probe if variant == "Q0" else item.query
            times = {}
            for method, values in scores(
                item.pool, mode, text, v, timings=times
            ).items():
                if variant == "Q0" and method != "R2":
                    continue
                t = perf_counter_ns()
                ranked = [pool[k] for k in order(values, priorities)]
                # The evidence filter uses only the current request and authorized top five.
                need = requirements(q.probe, item.pool)
                packed = pack(ranked[:5], need)
                outputs[f"{method}/{variant}/{mode}"][q.ref] = (
                    [c.topic for c in ranked],
                    [c.topic for c in packed],
                    times[method] + (perf_counter_ns() - t) / 1e6,
                )
    return outputs


def evaluate(predictions, labels):
    summary = {}
    for variant, by_id in predictions.items():
        require(set(by_id) == set(labels), "COVERAGE")
        rows = []
        for key, wanted in labels.items():
            ranked, packed, elapsed = by_id[key]
            target = set(wanted)
            hits = [i for i, k in enumerate(ranked, 1) if k in target]
            rows.append(
                (
                    bool(target),
                    min(hits, default=999),
                    target <= set(ranked[:5]),
                    target == set(packed),
                    len(target & set(packed)),
                    len(packed),
                    elapsed,
                )
            )
        pos = [r for r in rows if r[0]]
        neg = [r for r in rows if not r[0]]
        returned = sum(r[5] for r in rows)
        summary[variant] = {
            "n": len(pos),
            "hit1": sum(r[1] == 1 for r in pos),
            "hit3": sum(r[1] <= 3 for r in pos),
            "mrr": round(sum(1 / r[1] for r in pos if r[1] != 999) / len(pos), 4),
            "all5": sum(r[2] for r in pos),
            "packed": sum(r[3] for r in pos),
            "card_precision": sum(r[4] for r in rows) / returned if returned else None,
            "false_returns": sum(not r[3] for r in neg),
            "negatives": len(neg),
            "rank_p95_ms": percentile([r[6] for r in rows if r[6] is not None], 0.95),
        }
    return summary


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "freeze":
        data = plan()
        exclusive(HOME / "plan.json", data)
        print(digest(data), len(data["allow"]), data["reserved_max"])
    elif action == "live":
        live(sys.argv[2])
    elif action in {"offline", "review"}:
        pred = predict({} if action == "offline" else vectors(sys.argv[2]))
        print(json.dumps(evaluate(pred, read(HOME / "gold.json")), indent=2))
    else:
        raise SystemExit("Use freeze, live PIN, offline or review PIN")
