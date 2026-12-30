"""New questions for the 60-guide release. Separate timed live probes and offline evaluation."""

import argparse
import os
import time
from dataclasses import asdict

from backend.app.vee.gemini import DIM, EMBEDDING, GENERATION, Gemini, ProviderError
from backend.app.vee.guide_match import EMBEDDED_MINIMUM, MINIMUM, IntentSearch, answer
from backend.app.vee.guide_policy import (
    HYBRID_CUT,
    LOCAL_CUT,
    FilteredSearch,
    filtered_hybrid,
)
from backend.app.vee.guide_search import decide, rank
from backend.app.vee.guide_v1 import ensure_vector, normalize
from scripts.vee_rag_index import digest, query_text, save
from scripts.vee_v1.data import CACHE, HERE, read_pinned, read_questions, run_dir
from scripts.vee_v1.embedding import BATCH, read_chunk
from scripts.vee_v1.evaluate import metrics
from scripts.vee_v1.generate import CUTOFF_MS, INSTRUCTION, SCHEMA, choose
from scripts.vee_v1.pipeline import cosines
from scripts.vee_v1.release import current_deny
from scripts.vee_v1.transfer import inputs, lock, read_transfer, require_current

AUDIT = "31c3aef68685ef2372e3eb80ab786de3547fad2aad4b2218ef6d8f817f5587f1"
MATCH = "b916d1ecdeab89855a621aeecb86d1797b6dd6a0e5e5b3baa48a603a2c051dc2"
METHODS = {
    "local_updated": LOCAL_CUT,
    "hybrid_updated": HYBRID_CUT,
    "local_intent": MINIMUM,
    "hybrid_intent": EMBEDDED_MINIMUM,
}


def fixed():
    if (
        digest(
            (HERE.parents[1] / "backend" / "app" / "vee" / "guide_match.py").read_text(
                encoding="utf8"
            )
        )
        != MATCH
    ):
        raise ValueError("MATCHER_CHANGED")
    return {
        "previous": lock(),
        "queries": AUDIT,
        "match": MATCH,
        "cuts": METHODS,
        "prompt": digest([INSTRUCTION, SCHEMA]),
        "runner": digest((HERE / "audit.py").read_text(encoding="utf8")),
    }


def questions():
    catalog = require_current()
    previous = {normalize(x["text"]) for x in read_questions() + read_transfer()}
    collection = read_pinned("audit.json", AUDIT)
    for q in collection:
        phrase = normalize(q["text"])
        if (
            not phrase
            or phrase in previous
            or len(q["gold"]) > 1
            or not set(q["gold"]) <= catalog.cards.keys()
        ):
            raise ValueError("INVALID_QUESTION")
        q.update(id="q_" + digest(q["text"])[:12], split="audit")
        previous.add(phrase)
    return collection


def batches():
    rows = questions()
    probes = [row for row in rows if row["variant"] == "contrast"]
    plain = [row for row in rows if row["variant"] != "contrast"]
    if len(probes) != 8 or len(rows) > 96:
        raise ValueError("INVALID_VOLUME")
    for start in range(0, len(plain), BATCH):
        yield plain[start : start + BATCH]
    for q in probes:
        yield [q]


def shard(batch):
    requests = [(q["id"], query_text(q)) for q in batch]
    pin = digest(["query", EMBEDDING, DIM, requests])
    return requests, pin, CACHE / "vectors" / (pin + ".json")


def elapsed(start):
    return round((time.perf_counter_ns() - start) / 1e6, 3)


def compare_live(index, sections, q, vector, provider, begin, local):
    """One real request per new probe. Total includes online query embedding.

    Return no model text. If a result is late, record all of its time and cost
    but skip delivery. This measures elapsed time, not a socket cancellation.
    """
    dense = cosines(vector, sections)
    scores = index.hybrid(q["text"], dense)
    best = decide(scores, *EMBEDDED_MINIMUM)
    # All 60 passages are authorized educational text. An alternative is
    # never eligible for display simply because the model preferred it.
    options = {best: 1.0} if best is not None else {}
    for k in rank(dense):
        if len(options) == 3:
            break
        if k not in options and best:
            options[k] = dense[k]
    require_current()
    if elapsed(begin) >= CUTOFF_MS:
        state = {
            "id": q["id"],
            "called": False,
            "selected": None,
            "reason": "EXPIRED_BEFORE_LLM",
        }
    else:
        state = choose(provider, index.catalog, q["id"], q["text"], options, (0.0, 0.0))
    require_current()
    state["total_ms"] = elapsed(begin)
    if state["selected"] and state["total_ms"] >= CUTOFF_MS:
        state.update(selected=None, reason="LATE_END")
    state["local"] = local.get("answer", {}).get("id")
    state["gold"] = q["gold"]
    state["hybrid"] = best
    return state


def create(label):
    """A new billed experiment, exclusively for missing approved inputs."""
    decision = fixed()
    path = run_dir(label)
    todo = list(batches())
    if any(
        shard(b)[2].exists() or shard(b)[2].with_suffix(".attempt").exists()
        for b in todo
    ):
        raise ValueError("NEW_PROBES_ALREADY_ATTEMPTED")
    sections = inputs()[0]["section"]
    index = IntentSearch(require_current())
    provider = Gemini(timeout=9)
    os.environ.pop("GEMINI_API_KEY", None)
    if provider.generation != GENERATION:
        raise ValueError("UNPRICED_MODEL")
    path.mkdir(parents=True, exist_ok=False)
    report = {
        "decision": decision,
        "probes": [],
        "complete": False,
        "model": GENERATION,
    }
    next_run = 0
    save(path / "probes.json", report)
    for batch in todo:
        requests, pin, file = shard(batch)
        if len(batch) == 1:
            time.sleep(max(0, next_run - time.monotonic()))
            next_run = time.monotonic() + 6.8
        require_current()
        with file.with_suffix(".attempt").open("x", encoding="utf8") as f:
            f.write(pin)
        start = time.perf_counter_ns()
        local = None
        if len(batch) == 1:
            local = answer(index, batch[0]["text"], current_deny)
        first_ms = elapsed(start)
        try:
            vectors, bill = provider.embed([v for _, v in requests])
        except ProviderError as exc:
            file.with_suffix(".attempt").write_text(str(exc), encoding="utf8")
            raise
        unit = [ensure_vector(v) for v in vectors]
        try:
            if local is not None:
                row = compare_live(
                    index, sections, batch[0], unit[0], provider, start, local
                )
                row["first_local_ms"] = first_ms
                row["embedding_ms"] = bill.latency_ms
                report["probes"].append(row)
                save(path / "probes.json", report)
                print("trial", row["id"], row["reason"], row["total_ms"], flush=True)
        finally:
            require_current()
            raw = {k: v for (k, _), v in zip(requests, vectors, strict=True)}
            save(
                file,
                {
                    "pin": pin,
                    "vectors": raw,
                    "checksum": digest(raw),
                    "usage": asdict(bill),
                },
            )
        print("query", len(batch), bill.input_tokens, bill.latency_ms, flush=True)
    report.update(complete=True)
    save(path / "probes.json", report)


def measure(index, previous, sections, query, text):
    times, scores = {}, {}

    def timed(method, fn, base=0):
        start = time.perf_counter_ns()
        scores[method] = fn()
        times[method] = round((time.perf_counter_ns() - start) / 1e6 + base, 6)

    start = time.perf_counter_ns()
    dense = cosines(query, sections)
    baseline = (time.perf_counter_ns() - start) / 1e6
    timed("local_updated", lambda: previous.score(text))
    timed(
        "hybrid_updated", lambda: filtered_hybrid(previous.index, text, dense), baseline
    )
    timed("local_intent", lambda: index.score(text))
    timed("hybrid_intent", lambda: index.hybrid(text, dense), baseline)
    return {"scores": scores, "times": times, "scope": "INTERNAL_GUARDS"}


def score(label):
    decision = fixed()
    sections = inputs()[0]["section"]
    arrays, bills = {}, []
    for batch in batches():
        args, pin, file = shard(batch)
        vectors, bill = read_chunk(file, pin, args)
        arrays.update(vectors)
        bills.append({"pin": pin, "kind": "query", "count": len(batch), **bill})
    decision["vectors"] = digest([digest(sections), digest(arrays)])
    path = run_dir(label)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "locked.json", decision)
    current = require_current()
    index, previous = IntentSearch(current), FilteredSearch(current)
    rows = []
    for q in questions():
        row = measure(index, previous, sections, arrays[q["id"]], q["text"])
        row.update({k: q[k] for k in ("id", "gold", "split", "variant")})
        rows.append(row)
    require_current()
    out = {m: metrics(rows, m, gate) for m, gate in METHODS.items()}
    save(path / "audit-rows.json", rows)
    save(
        path / "audit.json",
        {"decision": decision, "bills": bills, "metrics": out, "rows": digest(rows)},
    )
    for name, m in out.items():
        print(
            name,
            m["correct"],
            m["wrong"],
            m["false_returns"],
            m["precision"],
            m["recall"],
            m["p95_local_ms"],
        )


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    group = cmd.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--live", help="New label. Up to 90 new embeddings and 8 paid selection calls"
    )
    group.add_argument(
        "--score", help="New label for offline ranking from the vector archive"
    )
    args = cmd.parse_args()
    if args.live:
        create(args.live)
    else:
        score(args.score)
