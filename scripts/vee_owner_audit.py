"""Read-only reconciliation of a closed V2 + 008 exercise. Never calls Gemini."""

import argparse
import csv
import io
import math
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

from backend.app.monitoring.vee_rag import summarize as summarize_rag

from .vee_context.evidence007.audit import MODEL_METADATA
from .vee_context.latency.report import receipts
from .vee_context.latency.runtime import LITE
from .vee_context.owner_plan import (
    CATALOG,
    CLOSED_SHA,
    HOME,
    LABELS,
    RUN,
    STAGES,
    Catalog,
)
from .vee_context.owner_plan import CLOSED_PIN as PIN
from .vee_context.owner_provider import metered
from .vee_context.pairs import digest, read, require
from .vee_context.provider import EMBED

CSV_SHA = "33a64a384fd0aa24006072fc0b13e4d03b13ccbfe8165b2fd1fca685aa656c00"
OUTPUT = Path("reports/vee-001-rag-pipeline.csv")


def percentile(xs, q):
    return sorted(xs)[math.ceil(len(xs) * q) - 1] if xs else None


def times(values):
    values = [x for x in values if x is not None]
    return len(values), percentile(values, 0.5), percentile(values, 0.95)


@dataclass(frozen=True)
class Proof:
    """Address and immutable commitments for one completed window."""

    root: Path
    pin: str
    catalog: str
    labels: str
    run: str
    closed: str
    prefix: str


LEGACY = Proof(HOME, PIN, CATALOG, LABELS, RUN, CLOSED_SHA, "L")


def sealed(proof=LEGACY):
    return _sealed_snapshots(proof, expected_cases=18)


def _sealed_snapshots(proof, *, expected_cases):
    """The caller pins the count and digest. A partial set cannot pass reconcile."""
    plan = read(proof.root / "plan.json")
    require(
        digest(plan) == proof.pin
        and plan["catalog"] == proof.catalog
        and plan["gold"] == proof.labels
        and plan["run"] == proof.run,
        "PLAN_CHANGED",
    )
    require(
        read(proof.root / "started.json")
        == {"pin": proof.pin, "models": MODEL_METADATA},
        "MODEL_CHANGED",
    )
    closed = read(proof.root / "closed.json")
    require(digest(closed) == proof.closed, "CLOSURE_CHANGED")
    require(
        closed["cases"] == expected_cases and closed["adapter"] == "GEMINI",
        "INCOMPLETE",
    )
    overview = read(proof.root / "overview.json")
    require(closed["report"] == digest(overview), "OVERVIEW_CHANGED")
    files = sorted((proof.root / "cases").glob("*.json"))
    require(
        len(files) == expected_cases
        and digest([digest(p.read_text(encoding="utf-8")) for p in files])
        == closed["case_digest"],
        "TRACE_CHANGED",
    )
    rows = receipts(proof.root, proof.run)
    require(digest(rows) == closed["receipts"], "RECEIPTS_CHANGED")
    require(
        len(rows) == len({r["wire"] for r in rows}) == len({r["task"] for r in rows}),
        "DUPLICATE",
    )
    calls = {}
    for r in rows:
        d = r["data"]
        ref, step = d["id"], r["step"]
        require(
            (ref, step) not in calls
            and d["kind"] == "LIVE"
            and d["wire"] == r["wire"]
            and r["task"] == digest([proof.run, ref, step])
            and r["hold"] == plan["allow"][ref + "/" + step][r["wire"]]
            and d["model"] == {"EMB": EMBED, "G3": LITE}[step],
            "UNEXPECTED_CALL",
        )
        if r["state"] == "SUCCEEDED" and step == "EMB":
            values = read(proof.root / "vectors" / (r["wire"] + ".json"))
            require(
                digest(values) == d["vector"]
                and len(values) == 768
                and abs(math.hypot(*values) - 1) < 1e-9,
                "BAD_VECTOR",
            )
        usage = metered(step, d.get("usage"))
        if usage:
            require(
                math.ceil(usage["tenths_micro_usd"] / 10) == r["paid"] <= r["hold"],
                "BAD_FEE",
            )
        calls[ref, step] = r
    require(
        sum(r["hold"] for r in rows) <= plan["reserved_max"] <= plan["budget"],
        "BAD_RESERVATION",
    )
    catalog = Catalog(read(proof.root / "catalog.json"), expected=proof.catalog)
    index = [calls[c.key, "EMB"] for c in catalog.cards]
    require(
        len(index) == 18 and all(r["state"] == "SUCCEEDED" for r in index), "BAD_INDEX"
    )
    return catalog, calls, overview, closed


def steps_for(case):
    t = case["trace"]
    v = t["vee"]
    require(
        t["synthetic"]
        and not t["truncated"]
        and v["finalizations"] == 1
        and v["state"] == "FINALIZED"
        and v["version"] == case["final_version"]
        and v["digest"]["latest_rule"] == "R08"
        and v["action"] == "VERIFY"
        and v["attachment"] == "ATTACHED"
        and v["shadow_records"] > 0
        and v["digest"]["cards"] == ["K39" if case["stage"] == "DONE" else "K35"],
        "WRONG_SESSION",
    )
    observed = {(e["stage"], e["kind"]) for e in t["events"]}
    require(
        {("ADMISSION", "ACCEPTED"), ("WORKER", "START"), ("WORKER", "COMPLETE")}
        <= observed,
        "MISSING_STAGE",
    )
    require(
        {(ev["kind"], ev.get("reason")) for ev in t["events"]}
        >= {
            ("TECHNICAL", "PENDING"),
            ("TECHNICAL", "ATTACHED"),
            ("SESSION", "FINALIZED"),
            ("SHADOW", "SAVED"),
        },
        "BAD_TIMELINE",
    )
    require(
        [
            view["question"]
            for view in case["views"]
            if view["question"] and view["question"] in {"Q15", "Q11"}
        ][-1]
        == "Q11",
        "WRONG_CONTEXT",
    )
    steps = [e for e in t["events"] if (e.get("context") or {}).get("rag")]
    require(len({e["context"]["rag"]["turn"] for e in steps}) == 1, "MULTIPLE_TURNS")
    require(
        all(
            e["context"]["rag"]["mode"] == "GEMINI"
            and e["context"]["rag"]["progress"] == case["stage"]
            and e["version"] == v["version"] - 1
            and e["revision"] == v["revision"]
            for e in steps
        ),
        "WRONG_REVISION",
    )
    verify_order(case, steps)
    return steps


def verify_order(case, steps):
    """A billed completion after timeout is observable, never a delivered answer."""
    phases = [e["context"]["rag"]["phase"] for e in steps]
    prefix = ["GATE", "EMBED", "EMBED", "EMBED", "DENSE", "SELECT", "SELECT"]
    if case["status"] == "FALLBACK" and case["reason"] == "UNAVAILABLE":
        require(
            not case["sources"]
            and phases == prefix + ["SELECT", "EVIDENCE", "RESPONSE"]
            and steps[-3]["reason"] in {"RAG_PROVIDER", "RAG_MALFORMED"}
            and [s["reason"] for s in steps[-2:]] == ["RAG_PROVIDER", "RAG_FALLBACK"]
            and all(s["context"]["rag"]["sources"] == 0 for s in steps[-2:]),
            "UNVERIFIED_FAILURE",
        )
        return
    if case["status"] == "FALLBACK" and phases == prefix[:3] + [
        "EVIDENCE",
        "RESPONSE",
        "EMBED",
    ]:
        require(
            case["reason"] == "TIMEOUT"
            and not case["sources"]
            and [s["reason"] for s in steps]
            == [
                "RAG_ALLOWED",
                "RESERVED",
                "DISPATCHED",
                "TIMEOUT",
                "TIMEOUT",
                "TIMEOUT",
            ]
            and steps[-1]["status"] == "ERROR"
            and all(s["context"]["rag"]["sources"] == 0 for s in steps[3:5])
            and all(
                steps[-1]["context"]["rag"].get(k) is None
                for k in ("input_tokens", "output_tokens", "tenths_micro_usd")
            ),
            "UNVERIFIED_EMBED_TIMEOUT",
        )
        return
    if case["status"] == "FALLBACK":
        require(
            case["reason"] == "TIMEOUT"
            and not case["sources"]
            and phases == prefix + ["EVIDENCE", "RESPONSE", "SELECT"]
            and [s["reason"] for s in steps[-3:]] == ["TIMEOUT", "TIMEOUT", "RAG_LATE"]
            and all(s["context"]["rag"]["sources"] == 0 for s in steps[-3:-1]),
            "UNVERIFIED_LATE",
        )
        return
    require(
        phases == prefix + ["SELECT", "EVIDENCE", "RESPONSE"]
        and steps[-3]["reason"] == "RECORDED",
        "INCOMPLETE_TURN",
    )


def project(cases, original):
    """Compare the live totals with today's read-only projection of the same events."""
    steps = [
        SimpleNamespace(request_id=case["trace"]["trace_id"], **step)
        for case in cases
        for step in steps_for(case)
    ]
    current = summarize_rag(steps)
    require(all(current[k] == v for k, v in original.items()), "TOTALS_CHANGED")
    require(
        sum(current["abstention_reasons"].values()) == original["abstained"]
        and sum(current["blocked_reasons"].values()) == original["blocked"],
        "CAUSE_GAP",
    )
    return current


def check_provider(code, case, calls, steps):
    durations = {}
    totals = Counter()
    for phase, step in (("EMBED", "EMB"), ("SELECT", "G3")):
        call = calls.get((code, step))
        events = [e for e in steps if e["context"]["rag"]["phase"] == phase]
        require((not events) == (not call), "MISSING_TRACE")
        if not call:
            continue
        require(
            [e["reason"] for e in events[:2]] == ["RESERVED", "DISPATCHED"]
            and len(events) == 3,
            "UNVERIFIED_SEND",
        )
        totals[phase] += 1
        e = events[2]
        bill = metered(step, call["data"].get("usage"))
        require(
            all(e["context"]["rag"].get(k) == v for k, v in bill.items()),
            "METER_MISMATCH",
        )
        if not bill:
            totals["unmetered"] += 1
        totals.update(bill)
    for e in steps:
        if e["duration_ms"] is not None:
            durations[e["context"]["rag"]["phase"]] = e["duration_ms"]
    require(steps[0]["reason"] == "RAG_ALLOWED", "NOT_ELIGIBLE")
    (response,) = [e for e in steps if e["context"]["rag"]["phase"] == "RESPONSE"]
    require(
        response["context"]["rag"]["sources"] == len(case["sources"]),
        "WRONG_CARD_COUNT",
    )
    expected = {"GROUNDED": "RAG_RETURNED", "ABSTAIN": "RAG_ABSTAIN"}
    require(
        case["status"] not in expected
        or response["reason"] == expected[case["status"]],
        "RESPONSE_MISMATCH",
    )
    return totals, durations


def reconcile(
    proof=LEGACY, *, details=None, selection=None, comparison_key="filter_l11"
):
    from .vee_context.evidence007 import gate, screen_context, study
    from .vee_context.owner_provider import checked_sources
    from .vee_context.retrieve import cosine

    catalog, calls, overview, closed = sealed(proof)
    v = overview["vee"]
    rag = v["rag"]
    index = {
        card.topic: read(
            proof.root / "vectors" / (calls[card.key, "EMB"]["wire"] + ".json")
        )
        for card in catalog.cards
    }
    cost_index = sum(
        metered("EMB", calls[c.key, "EMB"]["data"]["usage"])["tenths_micro_usd"]
        for c in catalog.cards
    )
    require(
        len(calls) == len(index) + rag["provider_calls"] == 54
        and closed["outbox"]["held"] == 0
        and closed["outbox"]["states"] == {"SUCCEEDED": 54},
        "INCOMPLETE",
    )
    require(
        v["sessions"]
        == v["finalized_now"]
        == v["finalizations"]
        == rag["attempts"]
        == rag["cases"]
        == 18
        and not v["missing_sources"]
        and v["runtime"]["rag"] == "GEMINI"
        and rag["test_calls"] == rag["blocked"] == v["explain"]["provider_calls"] == 0,
        "DASHBOARD_GAP",
    )
    require(
        v["questions"]["answered"] == v["questions"]["context_answered"] == 18
        and v["shadow"]["saved_cases"] == 18,
        "MISSING_SIGNALS",
    )
    trace_ids = set()
    totals = Counter()
    output = []
    snapshots = []
    for n, q in enumerate(catalog.questions, 1):
        code = q.ref
        case = read(proof.root / "cases" / (code + ".json"))
        http = read(proof.root / "http" / (code + ".json"))
        require(
            all(case[k] == val for k, val in http.items())
            and case["code"] == code
            and case["stage"] == q.view_id,
            "HTTP_CHANGED",
        )
        trace_ids.add(case["trace"]["trace_id"])
        snapshots.append(case)
        steps = steps_for(case)
        bill, timing = check_provider(code, case, calls, steps)
        totals.update(bill)
        record = read(proof.root / "results" / (code + ".json"))
        generated = calls[code, "G3"]["data"]
        late = case["status"] == "FALLBACK"
        if late:
            require(
                not record["claims"]
                and record["reason"] == "TIMEOUT"
                and "raw" not in record
                and record["display"] is True,
                "LATE_DISPLAY",
            )
        # Only the settled ledger contains a selection that completed too late.
        raw = generated["proposal"] if late else record["raw"]
        item = catalog.item(q.view_id, code)
        vector = read(proof.root / "vectors" / (calls[code, "EMB"]["wire"] + ".json"))
        dense = {c.topic: cosine(vector, index[c.topic]) for c in item.pool}
        ranked = gate.order(item, dense)
        shortlist = gate.shortlist(item, ranked)
        require(
            dense == record["dense"]
            and [c.topic for c in ranked] == record["ranked"]
            and [c.topic for c in shortlist] == record["shortlist"]
            and [c.topic for c in study.refs(shortlist).values()]
            == generated["candidates"]
            and raw == generated["proposal"]
            and set(raw) <= set(generated["candidates"]),
            "RANK_CHANGED",
        )
        by_topic = {c.topic: c for c in item.pool}
        topics = {card.key: card.topic for card in item.pool}
        shown = {topics[k] for k in case["sources"]}
        require(
            shown == set(record["claims"]) and shown <= set(generated["proposal"]),
            "BAD_EVIDENCE",
        )
        require(all(len(x["context"]["rag"]) > 0 for x in steps), "INCOMPLETE_TRACE")
        proposal = tuple(by_topic[k] for k in raw)
        compare = selection or screen_context.checked
        previous, changed = compare(item, dense, proposal)
        if selection and not late:
            require(
                record[comparison_key] == previous.reason
                and record["reason"] == changed.reason,
                "BAD_COMPARISON",
            )
        offline = set(changed.topics)
        if offline:
            lines = gate.render(item, changed, item.policy)
            visible = checked_sources(tuple(by_topic[x] for x in changed.topics), lines)
            require(
                offline == {topics[s.reference] for s in visible}, "BAD_OFFLINE_PROOF"
            )
        # A new experiment may add timings or an offline comparator, never labels.
        more = (
            details(item, case, calls, previous, changed) if details is not None else {}
        )
        # Freeze predictions before looking at the author labels.
        output.append(
            (
                code,
                {
                    "case": f"{proof.prefix}{n:02}",
                    "stage": q.view_id,
                    **more,
                    "decision": case["status"],
                    "reason": record["reason"],
                    "sources": len(shown),
                    "offline_reason": changed.reason,
                    "client_ms": case["client_ms"],
                    "upload_to_finalize_ms": case["through_finalize_ms"],
                    **{
                        k.lower() + "_ms": timing.get(k)
                        for k in ("EMBED", "DENSE", "SELECT", "EVIDENCE", "RESPONSE")
                    },
                    "input_tokens": bill["input_tokens"],
                    "output_tokens": bill["output_tokens"],
                    "tenths_micro_usd": bill["tenths_micro_usd"],
                },
                (record, raw),
                shown,
                offline,
            )
        )
    require(
        len(trace_ids) == 18
        and trace_ids == {c["trace_id"] for c in overview["case_traces"]},
        "TRACE_LINKS",
    )
    require(
        all(
            rag[key] == totals[key]
            for key in (
                "unmetered",
                "input_tokens",
                "output_tokens",
                "tenths_micro_usd",
            )
        )
        and totals["EMBED"] == rag["embed_calls"]
        and totals["SELECT"] == rag["select_calls"]
        and rag["reserved"] == rag["provider_calls"] == 36,
        "COUNTERS",
    )
    require(sum(x[1]["sources"] for x in output) == rag["citations"], "CITATIONS")
    for phase, values in rag["latency"].items():
        require(
            times([x[1][phase.lower() + "_ms"] for x in output])
            == (values["n"], values["p50_ms"], values["p95_ms"]),
            "PERCENTILES",
        )
    recorded = Counter(x[1]["decision"] for x in output)
    require(
        (recorded["GROUNDED"], recorded["ABSTAIN"], recorded["FALLBACK"])
        == (rag["grounded"], rag["abstained"], rag["fallback"]),
        "DECISIONS",
    )
    measured = project(snapshots, rag)
    print(
        "traces and events", len(snapshots), sum(len(steps_for(c)) for c in snapshots)
    )
    print("abstention_reasons", measured["abstention_reasons"])
    labels = read(proof.root / "referee" / "gold.json")
    require(
        digest(labels) == proof.labels and set(labels) == {x[0] for x in output},
        "LABEL_DRIFT",
    )
    data = []
    for code, row, (record, raw), shown, offline in output:
        expected = set(labels[code])
        data.append(
            row
            | {
                "expected_sources": len(expected),
                "dense5_all": int(expected <= set(record["ranked"][:5]))
                if expected
                else "",
                "shortlist_all": int(expected <= set(record["shortlist"]))
                if expected
                else "",
                "model_exact": int(set(raw) == expected),
                "delivered_exact": int(
                    shown == expected and row["decision"] != "FALLBACK"
                ),
                "offline_exact": int(offline == expected),
                "offline_sources": len(offline),
            }
        )
    return data, cost_index


def table(data):
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, fieldnames=data[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    return text.getvalue()


def summarize(rows):
    require(
        len(rows) == 18
        and {r["case"] for r in rows} == {f"L{i:02}" for i in range(1, 19)}
        and Counter(r["stage"] for r in rows) == {s: 6 for s in STAGES},
        "WRONG_ROWS",
    )
    for k in (
        "delivered_exact",
        "model_exact",
        "offline_exact",
        "dense5_all",
        "shortlist_all",
    ):
        values = [int(r[k]) for r in rows if r[k] != ""]
        require(all(x in {0, 1} for x in values), "INVALID_BIT")
        print(k, sum(values), "/", len(values))
    supported = [r for r in rows if int(r["expected_sources"])]
    for label, field in (("live", "delivered_exact"), ("offline", "offline_exact")):
        accepted = [
            r
            for r in rows
            if (
                r["decision"] == "GROUNDED"
                if label == "live"
                else int(r["offline_sources"]) > 0
            )
        ]
        refused = [
            r
            for r in rows
            if (
                r["decision"] == "ABSTAIN"
                if label == "live"
                else r["offline_reason"] != "SUPPORTED"
            )
        ]
        for action, data, expected in (
            ("source", accepted, len(supported)),
            ("refusal", refused, len(rows) - len(supported)),
        ):
            n = sum(int(r[field]) for r in data)
            print(
                label,
                action,
                "correct",
                n,
                "predicted",
                len(data),
                "expected",
                expected,
            )
    for k in (
        "embed_ms",
        "dense_ms",
        "select_ms",
        "evidence_ms",
        "response_ms",
        "client_ms",
        "upload_to_finalize_ms",
    ):
        print(k, "n, P50, P95", times([float(r[k]) for r in rows if r[k] != ""]))
    print(
        "input, output, cost (tenths of micro-USD)",
        *(
            sum(int(r[k]) for r in rows)
            for k in ("input_tokens", "output_tokens", "tenths_micro_usd")
        ),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--receipts",
        action="store_true",
        help="Check the sealed local outbox and operator snapshots",
    )
    args = parser.parse_args()
    public = OUTPUT.read_text(encoding="utf8")
    require(
        sha256(public.encode("utf8")).hexdigest() == CSV_SHA, "PUBLIC_REPORT_CHANGED"
    )
    if args.receipts:
        rows, index = reconcile()
        print("index only, tenths of micro-USD", index)
        require(public == table(rows), "PUBLIC_REPORT_CHANGED")
    summarize(list(csv.DictReader(io.StringIO(public))))


if __name__ == "__main__":
    main()
