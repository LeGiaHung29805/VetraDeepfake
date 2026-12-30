"""Unseen short questions over real loopback HTTP. No external API. Immutable run names."""

import argparse
import http.client
import json
import statistics
import threading
from time import perf_counter_ns

from backend.app.vee.guide_v1 import normalize
from scripts.vee_rag_index import digest, save
from scripts.vee_v1.coverage import inventory, summarize
from scripts.vee_v1.data import HERE, read_pinned, run_dir
from scripts.vee_v1.library import library
from scripts.vee_v1.references import PIN
from scripts.vee_v1.report import all_queries, load_table, read, table, validate
from scripts.vee_v1.serve import Server

SHORT = "3e08fcdd85cad9477d2f7e7556990afaddc3f288ad6cc64d6d7197b56629587c"
ORIGINAL = "95053f4bf1e624f9a9e5fe4305dd4da75897d41251b8bfb435b34f5c655194ac"


def implementation():
    api = HERE.parents[1] / "backend" / "app" / "vee"
    files = [
        HERE / k for k in ("serve.py", "library.py", "references.py", "release.py")
    ]
    files.extend(
        api / k
        for k in ("guide_match.py", "guide_policy.py", "guide_v1.py", "guide_search.py")
    )
    return digest([p.read_text(encoding="utf8") for p in files])


def fresh():
    catalog = library()
    existing = {
        normalize(r["text"]) for r in [*all_queries().values(), *inventory(catalog)]
    }
    collection = read_pinned("short.json", SHORT)
    expected = set(catalog.cards)
    for q in collection:
        key = normalize(q["text"])
        validate(
            key not in existing
            and 1 <= len(q["text"].split()) <= 8
            and len(q["gold"]) <= 1
        )
        if q["gold"]:
            expected.remove(q["gold"][0])
        q["id"] = "q_" + digest(q["text"])[:12]
        existing.add(key)
    validate(not expected)
    return collection


def post(port, text):
    body = json.dumps({"text": text}, ensure_ascii=False).encode("utf8")
    start = perf_counter_ns()
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=4)
    try:
        conn.request("POST", "/ask", body, {"Content-Type": "application/json"})
        response = conn.getresponse()
        payload = json.loads(response.read())
        elapsed = round((perf_counter_ns() - start) / 1e6, 5)
        validate(response.status == 200)
        return payload, elapsed
    finally:
        conn.close()


def run(label):
    catalog = library()
    questions = fresh()
    path = run_dir(label)
    path.mkdir(parents=True, exist_ok=False)
    meta = {
        "code": implementation(),
        "catalog": digest(catalog.data),
        "queries": SHORT,
        "links": PIN,
    }
    save(path / "locked.json", meta)
    records = []
    with Server(0) as server:
        validate(len(server.guides.listing().get("cards", [])) == len(catalog.cards))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for q in questions:
                payload, ms = post(server.server_port, q["text"])
                status = payload["status"]
                validate(status in {"LOCAL", "ABSTAIN"})
                reply = payload.get("answer", {})
                key = reply.get("id", "")
                if key:
                    item = catalog.cards[key]
                    validate(
                        reply["steps"] == item["steps"]
                        and reply["sources"][0]["accessible"]
                    )
                records.append(
                    {
                        "query": q["id"],
                        "gold": " ".join(q["gold"]),
                        "selected": key,
                        "status": status,
                        "ms": ms,
                        "text": q["text"],
                    }
                )
        finally:
            server.shutdown()
            thread.join(timeout=2)
    table(path / "short.csv", list(records[0]), records)
    measure = summarize(records)
    save(
        path / "short.json",
        {
            "inputs": meta,
            "metrics": measure,
            "table": digest(load_table(path / "short.csv")),
        },
    )
    print(
        measure,
        "median_words",
        statistics.median(len(q["text"].split()) for q in questions),
    )


def verify(path):
    rows = load_table(path.with_suffix(".csv"))
    result = read(path.with_suffix(".json"))
    validate(result["inputs"]["code"] == ORIGINAL)
    validate(result["inputs"]["catalog"] == digest(library().data))
    validate(result["inputs"]["links"] == PIN)
    validate(digest(rows) == result["table"] and result["metrics"] == summarize(rows))
    collection = {q["id"]: q for q in fresh()}
    for r in rows:
        q = collection.pop(r["query"])
        validate(r["text"] == q["text"] and r["gold"] == " ".join(q["gold"]))
        validate(bool(r["selected"]) == (r["status"] == "LOCAL"))
    validate(not collection and result["inputs"]["queries"] == SHORT)
    print(result["metrics"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["score", "verify"])
    parser.add_argument("label", nargs="?")
    opt = parser.parse_args()
    if opt.action == "score":
        if not opt.label:
            parser.error("New label required")
        run(opt.label)
    else:
        verify(HERE.parents[1] / "reports" / "vee-v1-short")
