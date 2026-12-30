"""Paired test on fresh questions. Reuse prior vectors, never send a free-form request."""

import argparse
import os
import time
from dataclasses import asdict

from backend.app.vee.gemini import DIM, EMBEDDING, Gemini, ProviderError
from backend.app.vee.guide_policy import (
    HYBRID_CUT,
    LOCAL_CUT,
    FilteredSearch,
    filtered_hybrid,
)
from backend.app.vee.guide_search import decide, rank, scope_reason
from backend.app.vee.guide_v1 import ensure_vector, normalize, split_documents
from scripts.vee_rag_index import digest, query_text, save
from scripts.vee_v1.data import (
    CACHE,
    GUIDE,
    HERE,
    load_catalog,
    read_pinned,
    read_questions,
    run_dir,
)
from scripts.vee_v1.embedding import BATCH, read_chunk, shards
from scripts.vee_v1.evaluate import implementation_pin, metrics
from scripts.vee_v1.pipeline import cosines
from scripts.vee_v1.release import SUPPLEMENT, current_catalog, current_deny

TRANSFER = "610910c8e043c1f6dcd93b626d879f1683836f7045a692388bf1996d7c54b310"
POLICY = "042eb0301d2fb38dea5ecb60bc177a056f9d796807663c5ddc1976b3ea8e502b"
ORIGINAL = "2428822f66fbb922fe6ee208a4eb64caa49b270036323fc585a6663b86ebefb6"
CUTS = {
    "dense": None,
    "local": LOCAL_CUT,
    "hybrid": HYBRID_CUT,
    "local_updated": LOCAL_CUT,
    "hybrid_updated": HYBRID_CUT,
}


def read_transfer():
    questions = read_pinned("transfer.json", TRANSFER)
    current = current_catalog()
    seen = {normalize(row["text"]) for row in read_questions()}
    for row in questions:
        text = normalize(row["text"])
        if (
            not text
            or text in seen
            or len(row["gold"]) > 1
            or not set(row["gold"]) <= current.cards.keys()
        ):
            raise ValueError("OVERLAP_OR_BAD_REFERENCE")
        seen.add(text)
        row.update(id="q_" + digest(row["text"])[:12], split="transfer")
    return questions


def lock():
    api = HERE.parents[1] / "backend" / "app" / "vee"
    policy = digest(
        [
            (api / "guide_policy.py").read_text(encoding="utf8"),
            (HERE / "release.py").read_text(encoding="utf8"),
        ]
    )
    if policy != POLICY or implementation_pin() != ORIGINAL:
        raise ValueError("FROZEN_POLICY_CHANGED")
    return {
        "guide": GUIDE,
        "supplement": SUPPLEMENT,
        "transfer": TRANSFER,
        "policy": POLICY,
        "original": ORIGINAL,
        "cuts": CUTS,
        "runner": digest((HERE / "transfer.py").read_text(encoding="utf8")),
    }


def require_current():
    catalog = current_catalog()
    denied = current_deny()
    if any(not catalog.available(k, denied) for k in catalog.cards):
        raise ValueError("RELEASE_UNAVAILABLE")
    return catalog


def delta():
    catalog = require_current()
    prior = load_catalog()
    new_passages = [
        (s.key, s.text)
        for s in split_documents(catalog, "section")
        if s.key not in prior.cards
    ]
    queries = [(q["id"], query_text(q)) for q in read_transfer()]
    if len(new_passages) + len(queries) > 96:
        raise ValueError("VOLUME_LIMIT")
    for method, inputs in [("section", new_passages), ("query", queries)]:
        for i in range(0, len(inputs), BATCH):
            batch = inputs[i : i + BATCH]
            pin = digest([method, EMBEDDING, DIM, batch])
            yield method, batch, pin, CACHE / "vectors" / (pin + ".json")


def inputs(create=False):
    lock()
    result = {"section": {}, "query": {}}
    bills = []
    for kind, records, pin, path in shards():
        if kind == "section":
            values, _ = read_chunk(path, pin, records)
            result["section"].update(values)
    provider = None
    for kind, records, pin, path in delta():
        require_current()
        if not path.is_file():
            if not create:
                raise ValueError("MISSING_DELTA_VECTOR")
            if provider is None:
                provider = Gemini()
                os.environ.pop("GEMINI_API_KEY", None)
            attempt = path.with_suffix(".attempt")
            # Exclusive claim also prevents duplicate concurrent requests.
            with attempt.open("x", encoding="utf8") as f:
                f.write(pin)
            try:
                vectors, measurement = provider.embed([v for _, v in records])
                for v in vectors:
                    ensure_vector(v)
                mapped = {k: v for (k, _), v in zip(records, vectors, strict=True)}
                require_current()
                save(
                    path,
                    {
                        "pin": pin,
                        "vectors": mapped,
                        "checksum": digest(mapped),
                        "usage": asdict(measurement),
                    },
                )
            except ProviderError as exc:
                attempt.write_text(str(exc), encoding="utf8")
                raise
            print(
                kind,
                len(records),
                "NEW",
                measurement.input_tokens,
                measurement.latency_ms,
                flush=True,
            )
        part, bill = read_chunk(path, pin, records)
        result[kind].update(part)
        bills.append({"kind": kind, "count": len(records), "pin": pin, **bill})
    if result["section"].keys() != require_current().cards.keys():
        raise ValueError("SECTION_MISMATCH")
    return result, bills


def measure(index, arrays, key, text):
    scores, times = {}, {}

    def timed(method, func, prior=0):
        start = time.perf_counter_ns()
        scores[method] = func()
        times[method] = round((time.perf_counter_ns() - start) / 1e6 + prior, 6)

    timed("dense", lambda: cosines(arrays["query"][key], arrays["section"]))
    timed("local", lambda: index.index.local(text))
    timed("hybrid", lambda: index.index.hybrid(text, scores["dense"]), times["dense"])
    timed("local_updated", lambda: index.score(text))
    timed(
        "hybrid_updated",
        lambda: filtered_hybrid(index.index, text, scores["dense"]),
        times["dense"],
    )
    # 'scope' is used only for the original local/hybrid by evaluate.chosen.
    # Updated arms apply their scope and orientation filters in the timed call.
    return {"id": key, "scores": scores, "times": times, "scope": scope_reason(text)}


def decision(row, method):
    scores = row["scores"][method]
    cut = CUTS[method]
    if method in {"local", "hybrid"} and row["scope"] != "OK":
        return None, row["scope"]
    order = rank(scores)
    if not order:
        return None, "FILTERED"
    selected = decide(scores, *cut) if cut else order[0]
    if selected is None:
        return None, ("BELOW_MIN" if scores[order[0]] < cut[0] else "AMBIGUOUS")
    if not row["gold"]:
        return selected, "FALSE_RETURN"
    return selected, ("HIT" if selected in row["gold"] else "WRONG")


def benchmark(label):
    path = run_dir(label)
    if path.exists():
        raise ValueError("ALREADY_SCORED")
    frozen = lock()
    arrays, bills = inputs()
    frozen["vectors"] = digest({k: digest(v) for k, v in arrays.items()})
    path.mkdir(parents=True, exist_ok=False)
    save(path / "locked.json", frozen)
    index = FilteredSearch(require_current())
    rows = []
    for item in read_transfer():
        row = measure(index, arrays, item["id"], item["text"])
        row.update({k: item[k] for k in ("gold", "split", "variant")})
        rows.append(row)
    require_current()
    out = {method: metrics(rows, method, cut) for method, cut in CUTS.items()}
    for method, m in out.items():
        assert m["correct"] == sum(decision(r, method)[1] == "HIT" for r in rows)
        assert m["returned"] == sum(decision(r, method)[0] is not None for r in rows)
        print(
            method,
            m["correct"],
            m["wrong"],
            m["false_returns"],
            m["precision"],
            m["recall"],
            m["p95_local_ms"],
        )
    save(path / "transfer-rows.json", rows)
    save(
        path / "transfer.json",
        {"decision": frozen, "bills": bills, "metrics": out, "rows": digest(rows)},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--create",
        action="store_true",
        help="Allow billed calls only for missing delta vectors",
    )
    group.add_argument(
        "--score", help="New local run label, never overwrite a previous run"
    )
    options = parser.parse_args()
    if options.create:
        inputs(create=True)
    else:
        benchmark(options.score)
