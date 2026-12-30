"""Local-only new questions for the 38 active catalog topics and the V1 additions."""

import argparse
import time

from backend.app.vee.guide_match import IntentSearch, answer
from backend.app.vee.guide_v1 import normalize
from scripts.vee_rag_index import digest, save
from scripts.vee_v1.data import HERE, read_pinned, run_dir
from scripts.vee_v1.evaluate import pct95
from scripts.vee_v1.library import SITUATIONS
from scripts.vee_v1.release import current_deny
from scripts.vee_v1.report import OUTPUT, all_queries, load_table, read, table, validate
from scripts.vee_v1.serve import Guides
from scripts.vee_v1.transfer import require_current

FRESH = "3d90a303cd28b22efe27a88611fd8df4258e1499cb2d543dc2723d4b6b2fc150"
LIBRARY = "856e80608736bdd137bd711b3013801c36354852f8ed6c24e78ee2692cba5f8b"
AFTER_SCOPE = "6384f3e81a004fa0c5fdfea0d08d856363b654380bac357a61a94ec02609e212"
AFTER_SHORT = "c4788fd02405ad96e8aa2f010515adcd3d2956ee83bbca506d55fe4caa90cf96"
AFTER_INVOICE = "654d120aa8a467b6b555b9a2c72349040e258f8e62c4f36c9f40e43d6beceed6"
HANDLER = "bf8fbecb9c7a4d60c97f948fb94d1bdff21409254dfaab1ce646e1fc07e5bd07"
WITH_READING = "793946ed7e2352a1630d3132f7f75bcee287b829f0fe8c9137394c81e8c1ae39"
RESULTS = OUTPUT / "vee-v1-coverage.csv"
PROOF = OUTPUT / "vee-v1-coverage.json"


def inventory(catalog):
    rows = read_pinned("coverage.json", FRESH)
    seen = {normalize(r["text"]) for r in all_queries().values()}
    topics = {f"K{n:02}" for n in range(1, 41)} - {"K04", "K05"}
    allowed = set(catalog.cards)
    for row in rows:
        value = normalize(row["text"])
        validate(value and value not in seen and len(row["gold"]) <= 1)
        seen.add(value)
        if row["topic"]:
            topics.remove(row["topic"])
        if row["gold"]:
            allowed.remove(row["gold"][0])
        row["id"] = "q_" + digest(row["text"])[:12]
    validate(not topics and not allowed)
    return rows


def summarize(rows):
    positives = [r for r in rows if r["gold"]]
    returns = [r for r in rows if r["selected"]]
    correct = sum(r["selected"] == r["gold"] for r in returns)
    fp = sum(not r["gold"] for r in returns)
    return {
        "cases": len(rows),
        "positive": len(positives),
        "n": len(returns),
        "correct": correct,
        "wrong": len(returns) - correct - fp,
        "false_returns": fp,
        "abstain_positive": sum(not r["selected"] for r in positives),
        "true_negative": len(rows) - len(positives) - fp,
        "precision": correct / len(returns) if returns else None,
        "recall": correct / len(positives) if positives else None,
        "p95_ms": pct95([float(r["ms"]) for r in rows]),
    }


def reports(records):
    return {
        name: {
            v: summarize(
                [
                    r
                    for r in records
                    if r["version"] == name and (v == "all" or r["variant"] == v)
                ]
            )
            for v in ("all", "catalog", "additional", "outside")
        }
        for name in ("vi-guide-1.1", "vi-guide-1.2")
    }


def run(label):
    app = Guides()
    validate(all(app.catalog.available(k, current_deny()) for k in app.catalog.cards))
    previous = IntentSearch(require_current())
    rows = inventory(app.catalog)
    revision = digest((HERE / "library.py").read_text(encoding="utf8"))
    validate(revision in {LIBRARY, AFTER_SCOPE, AFTER_SHORT, AFTER_INVOICE})
    handler = digest((HERE / "serve.py").read_text(encoding="utf8"))
    validate(handler in {HANDLER, WITH_READING})
    frozen = {
        "queries": FRESH,
        "supplement": SITUATIONS,
        "library": revision,
        "handler": handler,
        "catalog": digest(app.catalog.data),
        "runner": digest((HERE / "coverage.py").read_text(encoding="utf8")),
    }
    path = run_dir(label)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "frozen.json", frozen)
    result = []
    for i, row in enumerate(rows):
        for updated in (False, True) if i % 2 == 0 else (True, False):
            catalog = app.catalog if updated else previous.catalog
            start = time.perf_counter_ns()
            if updated:
                response = app.request("/ask", {"text": row["text"]})
            else:
                response = answer(previous, row["text"], current_deny)
            elapsed = round((time.perf_counter_ns() - start) / 1e6, 5)
            card = response.get("answer")
            choice = card["id"] if card else ""
            if card:
                validate(
                    card == catalog.render(choice, current_deny())
                    and len(card["steps"]) == 2
                )
            else:
                validate(response["status"] == "ABSTAIN")
            result.append(
                {
                    "query": row["id"],
                    "version": catalog.data["version"],
                    "variant": row["variant"],
                    "topic": row["topic"] or "",
                    "gold": " ".join(row["gold"]),
                    "selected": choice,
                    "status": response["status"],
                    "refs": " ".join(catalog.cards[choice]["refs"]) if choice else "",
                    "ms": elapsed,
                    "text": row["text"],
                }
            )
    result.sort(key=lambda r: (r["version"], r["variant"], r["topic"], r["query"]))
    table(path / "coverage.csv", list(result[0]), result)
    output = {
        "inputs": frozen,
        "metrics": reports(result),
        "table": digest(load_table(path / "coverage.csv")),
    }
    save(path / "coverage.json", output)
    for key, m in output["metrics"].items():
        print(key, m["all"], "catalog", m["catalog"]["correct"])


def verify():
    rows = load_table(RESULTS)
    proof = read(PROOF)
    # The published observation precedes the correction. Never replace the
    # evidence with the results of a run using the corrected reader.
    validate(proof["inputs"]["library"] == LIBRARY)
    validate(
        proof["inputs"]["queries"] == FRESH
        and proof["inputs"]["supplement"] == SITUATIONS
    )
    catalog = Guides().catalog
    items = {q["id"]: q for q in inventory(catalog)}
    remaining = {(key, v) for key in items for v in proof["metrics"]}
    for r in rows:
        remaining.remove((r["query"], r["version"]))
        q = items[r["query"]]
        validate(r["text"] == q["text"] and r["gold"] == " ".join(q["gold"]))
        validate(r["topic"] == (q["topic"] or "") and r["variant"] == q["variant"])
        if r["selected"]:
            validate(r["refs"] == " ".join(catalog.cards[r["selected"]]["refs"]))
    validate(
        not remaining
        and digest(rows) == proof["table"]
        and reports(rows) == proof["metrics"]
    )
    print(len(items), "new questions,", len(rows), "paired rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["score", "verify"])
    parser.add_argument("label", nargs="?")
    options = parser.parse_args()
    if options.action == "score":
        if not options.label:
            parser.error("A new run name is required.")
        run(options.label)
    else:
        verify()
