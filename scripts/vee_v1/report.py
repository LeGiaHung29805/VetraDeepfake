"""Publish only synthetic IDs/text, decisions, costs and source metadata.

'verify' reads the public tables without cached vectors or Gemini credentials.
'export' is for the author of a measurement with the local raw evidence.
"""

import argparse
import csv
import json
import math
import statistics
from collections import Counter, defaultdict

from backend.app.vee.guide_search import decide, rank
from backend.app.vee.guide_v1 import normalize
from scripts.vee_rag_index import digest, save
from scripts.vee_v1.audit import AUDIT, METHODS, fixed
from scripts.vee_v1.data import HERE, read_pinned, read_questions, run_dir
from scripts.vee_v1.evaluate import pct95
from scripts.vee_v1.library import library
from scripts.vee_v1.pipeline import MODES
from scripts.vee_v1.references import Reading
from scripts.vee_v1.serve import PROBES, SELECTION
from scripts.vee_v1.transfer import CUTS, decision, lock, read_transfer

OUTPUT = HERE.parents[1] / "reports"
FIELDS = [
    "query",
    "split",
    "variant",
    "gold",
    "method",
    "top1",
    "top2",
    "top3",
    "score",
    "lead",
    "selected",
    "reason",
    "rank",
    "latency_ms",
]
TABLE = OUTPUT / "vee-v1-retrieval.csv"
MEASURES = OUTPUT / "vee-v1-metrics.json"
CALLS = OUTPUT / "vee-v1-generation.csv"
SOURCES = OUTPUT / "vee-v1-sources.csv"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def load_table(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def table(path, names, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=names, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            if any(
                isinstance(s, str) and s.startswith(("=", "+", "-", "@", "\r", "\t"))
                for s in row.values()
            ):
                raise ValueError("UNSAFE_CELL")
            writer.writerow(row)


def validate(condition):
    if not condition:
        raise ValueError("EVIDENCE_MISMATCH")


def all_queries():
    # A historical checksum can still be verified after expiry. Never use
    # this list for serving a guide or creating a new provider request.
    audit = read_pinned("audit.json", AUDIT)
    for row in audit:
        row.update(id="q_" + digest(row["text"])[:12], split="audit")
    rows = read_questions() + read_transfer() + audit
    mapping = {q["id"]: q for q in rows}
    validate(len(rows) == len(mapping) == len({normalize(q["text"]) for q in rows}))
    return mapping


def later_entry(row, method):
    scores = row["scores"][method]
    order = rank(scores)
    first = scores[order[0]] if order else 0
    second = scores[order[1]] if len(order) > 1 else 0
    if row["split"] == "transfer":
        selected, reason = decision(row, method)
    else:
        selected = decide(scores, *METHODS[method])
        if not order:
            reason = "FILTERED"
        elif not selected:
            reason = "BELOW_MIN" if first < METHODS[method][0] else "AMBIGUOUS"
        else:
            reason = (
                "HIT"
                if selected in row["gold"]
                else "WRONG"
                if row["gold"]
                else "FALSE_RETURN"
            )
    pos = next((i for i, k in enumerate(order, 1) if k in row["gold"]), None)
    return dict(
        zip(
            FIELDS,
            [
                row["id"],
                row["split"],
                row["variant"],
                " ".join(row["gold"]),
                method,
                *(order + ["", "", ""])[:3],
                round(first, 6),
                round(first - second, 6),
                selected,
                reason,
                pos,
                row["times"][method],
            ],
            strict=True,
        )
    )


def published_calls():
    first = read(OUTPUT / "vee-v1-selection.json")
    live = read(OUTPUT / "vee-v1-live.json")
    validate(
        digest(first) == SELECTION
        and digest(live) == PROBES
        and first["complete"]
        and live["complete"]
    )
    return first, live


def stats(calls, field):
    values = [r[field] for r in calls if r.get(field) is not None]
    return {
        "n": len(values),
        "p50": round(statistics.median(values), 4),
        "p95": pct95(values),
    }


def generation_summary(rows):
    calls = [r for r in rows if r["called"]]
    return {
        "planned": len(rows),
        "calls": len(calls),
        "statuses": dict(Counter(r["reason"] for r in rows)),
        "selected_correct": sum(r.get("selected") in r["gold"] for r in calls),
        "correct_including_late": sum(r.get("selection") in r["gold"] for r in calls),
        "retrieved_correct_on_calls": sum(r.get("best") in r["gold"] for r in calls),
        "first_local_correct": sum(r.get("local") in r["gold"] for r in calls)
        if "local" in calls[0]
        else None,
        "missing_usage": sum(r.get("cost_usd") is None for r in calls),
        "known_input": sum(r.get("paid_input") or 0 for r in calls),
        "known_output": sum(r.get("paid_output") or 0 for r in calls),
        "known_estimate_usd": round(sum(r.get("cost_usd") or 0 for r in calls), 9),
        "latency": {
            f: stats(calls, f)
            for f in ("elapsed_ms", "embedding_ms", "first_local_ms", "total_ms")
            if f in calls[0]
        },
    }


def call_table(queries, first, live):
    names = [
        "batch",
        "query",
        "method",
        "called",
        "reason",
        "gold",
        "best",
        "candidate1",
        "candidate2",
        "candidate3",
        "selection",
        "selected",
        "local",
        "first_local_ms",
        "embedding_ms",
        "provider_ms",
        "elapsed_ms",
        "total_ms",
        "paid_input",
        "paid_output",
        "cost_usd",
    ]
    records = []
    for batch, samples in (("choose01", first["answers"]), ("live01", live["probes"])):
        for r in samples:
            q = queries[r["id"]]
            validate(q["gold"] == r["gold"])
            record = {k: r.get(k) for k in names}
            record.update(
                batch=batch,
                query=r["id"],
                gold=" ".join(r["gold"]),
                method="hybrid" if batch == "choose01" else "hybrid_intent",
                text=q["text"],
            )
            for i, item in enumerate(r.get("candidates", []), 1):
                record[f"candidate{i}"] = item
            records.append(record)
    table(CALLS, [*names, "text"], records)


def source_rows(catalog):
    rows = []
    reading = Reading(catalog)
    for k, data in {**catalog.sources, **reading.extra}.items():
        sections = data.get("sections") or [
            name for name, item in catalog.cards.items() if k in item["refs"]
        ]
        validate(sections)
        rows.append(
            {
                "source": k,
                "kind": "required" if k in catalog.sources else "additional",
                "local_access": "UNCONFIRMED"
                if k in reading.unconfirmed
                else "BROWSER_GET_200",
                **{
                    name: data[name]
                    for name in ["publisher", "title", "locator", "url"]
                },
                "guides": " ".join(sections),
                **{
                    key: catalog.data[key]
                    for key in ["review", "checked_on", "expires_on"]
                },
            }
        )
    return rows


def export():
    queries = all_queries()
    first, live = published_calls()
    live_path = run_dir("live01")
    validate(first == read(run_dir("choose01") / "generation.json"))
    validate(live == read(live_path / "probes.json"))
    path = run_dir("pilot01")
    initial = read(path / "dev.json")
    final = read(path / "challenge.json")
    validate(
        initial["decision"] == final["decision"]
        and digest(initial["decision"]) == first["retrieval"]
    )
    split_reports = {}
    rows = []
    for split, report in (("dev", initial), ("challenge", final)):
        rows.extend(load_table(path / (split + ".csv")))
        split_reports[split] = report["report"]
    bills = initial["bills"].copy()
    decisions = {"pilot": initial["decision"]}
    for split, methods, expected in (
        ("transfer", CUTS, lock()),
        ("audit", METHODS, fixed()),
    ):
        folder = run_dir(split + "01")
        summary = read(folder / (split + ".json"))
        raw = read(folder / (split + "-rows.json"))
        decision_data = summary["decision"]
        validate(digest(raw) == summary["rows"])
        validate(
            {k: v for k, v in decision_data.items() if k != "vectors"}
            == json.loads(json.dumps(expected))
        )
        if split == "audit":
            validate(
                {k: v for k, v in decision_data.items() if k != "vectors"}
                == live["decision"]
            )
        split_reports[split] = {"metrics": summary["metrics"]}
        decisions[split] = decision_data
        bills.extend(summary["bills"])
        rows.extend(later_entry(row, name) for row in raw for name in methods)
    catalog = library()
    for row in rows:
        q = queries[row["query"]]
        validate(row["split"] == q["split"] and row["gold"] == " ".join(q["gold"]))
        row["text"] = q["text"]
        row["refs"] = (
            " ".join(catalog.cards[row["selected"]]["refs"]) if row["selected"] else ""
        )
    table(TABLE, [*FIELDS, "refs", "text"], rows)
    call_table(queries, first, live)
    sources = source_rows(catalog)
    table(SOURCES, list(sources[0]), sources)
    save(
        MEASURES,
        {
            "evidence": "AI_AUTHORED_DEV_ONLY",
            "inputs": decisions,
            "reports": split_reports,
            "generation": {
                "choose01": generation_summary(first["answers"]),
                "live01": generation_summary(live["probes"]),
            },
            "embedding": {
                "batches": bills,
                "count": sum(x["count"] for x in bills),
                "known_tokens": sum(x["input_tokens"] for x in bills),
                "known_estimate_usd": round(sum(x["cost_usd"] for x in bills), 9),
                "rejected_429": len(
                    list((path.parents[1] / "vectors").glob("*.rejected-429"))
                ),
            },
            "tables": {p.name: digest(load_table(p)) for p in (TABLE, CALLS, SOURCES)},
        },
    )


def verify():
    """Reconstruct precision, recall, hits, latency and billing from public files."""
    queries = all_queries()
    data = read(MEASURES)
    catalog = library()
    for name in (TABLE, CALLS, SOURCES):
        validate(digest(load_table(name)) == data["tables"][name.name])
    rows = load_table(TABLE)
    methods = {"dev": MODES, "challenge": MODES, "transfer": CUTS, "audit": METHODS}
    expected = {(k, m) for k, q in queries.items() for m in methods[q["split"]]}
    groups = defaultdict(list)
    for row in rows:
        key = row["query"]
        expected.remove((key, row["method"]))
        q = queries[key]
        validate(
            (row["gold"], row["text"], row["split"], row["variant"])
            == (" ".join(q["gold"]), q["text"], q["split"], q["variant"])
        )
        selected = row["selected"]
        validate(not selected or selected == row["top1"])
        validate(
            row["refs"]
            == (" ".join(catalog.cards[selected]["refs"]) if selected else "")
        )
        groups[(row["split"], row["method"])].append(row)
    validate(not expected)
    for (split, method), items in groups.items():
        m = data["reports"][split]["metrics"][method]
        positive = [x for x in items if x["gold"]]
        returned = [x for x in items if x["selected"]]
        good = sum(x["selected"] == x["gold"] for x in returned)
        fp = sum(not x["gold"] for x in returned)
        validate(
            len(items) == m["cases"]
            and len(positive) == m["positive"]
            and len(returned) == m["returned"]
        )
        validate(
            good == m["correct"]
            and fp == m["false_returns"]
            and len(returned) - good - fp == m["wrong"]
        )
        validate(
            math.isclose(good / len(returned), m["precision"])
            and math.isclose(good / len(positive), m["recall"])
        )
        validate(sum(x["top1"] == x["gold"] for x in positive) == m["top1"])
        validate(
            sum(x["gold"] in [x[f"top{n}"] for n in (1, 2, 3)] for x in positive)
            == m["top3"]
        )
        validate(
            math.isclose(
                pct95([float(x["latency_ms"]) for x in items]),
                m["p95_local_ms"],
                abs_tol=1e-6,
            )
        )
    first, live = published_calls()
    for name, samples in [("choose01", first["answers"]), ("live01", live["probes"])]:
        validate(generation_summary(samples) == data["generation"][name])
    vec = data["embedding"]
    validate(len({b["pin"] for b in vec["batches"]}) == len(vec["batches"]))
    validate(vec["count"] == sum(b["count"] for b in vec["batches"]))
    validate(vec["known_tokens"] == sum(b["input_tokens"] for b in vec["batches"]))
    validate(
        math.isclose(
            vec["known_estimate_usd"], sum(b["cost_usd"] for b in vec["batches"])
        )
    )
    sources = source_rows(catalog)
    validate(load_table(SOURCES) == sources)
    opened = {
        k
        for src in sources
        if src["local_access"] == "BROWSER_GET_200"
        for k in src["guides"].split()
    }
    validate(opened == set(catalog.cards))
    print(
        len(queries),
        "unique questions",
        len(rows),
        "retrieval rows",
        len(groups),
        "groups",
        len(load_table(CALLS)),
        "recorded cases",
        len(sources),
        "references",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["export", "verify"])
    if parser.parse_args().action == "export":
        export()
    verify()
