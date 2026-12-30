"""Offline audit of the sealed L11 study. No live providers or credentials.

The public CSV reproduces the metrics. With --receipts, first verify the
separate private per-release ledgers, HTTP snapshots and operator timelines.
"""

import argparse
import csv
import io
import math
import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from functools import partial
from hashlib import sha256
from pathlib import Path
from statistics import median

from . import vee_owner_audit as owner
from .vee_context import (
    owner_fields,
    owner_history,
    owner_location,
    owner_plan,
    owner_reading,
)
from .vee_context.latency.report import receipts
from .vee_context.owner_history import RELEASES as WINDOWS
from .vee_context.owner_plan import INITIAL as NEXT
from .vee_context.owner_series import PROTOCOL, require_complete
from .vee_context.pairs import digest, read, require

MANIFEST = "c751e320f905aa05d36210a8a814653511d426b864ab74e64dfcbff412fbb5da"
CLOSURE = "cda7933a134ee221be001f2d5e00db52a1e8dbcf03e75205e9fd786ddf7f06e4"
OUTPUT = Path("reports/vee-001-l11-latency.csv")
CSV_SHA = "788a6eec724a96e266f91db36d9ded8d8e7f6e92c97de58e8b138979767f836d"
PARTS = ("upload_ms", "open_ms", "worker_ms", "confirm_ms", "finish_ms")
FULL = "upload_to_finalize_ms"


@dataclass(frozen=True)
class Study:
    root: Path
    pin: str
    seal: str
    groups: tuple[str, ...]
    seed: int
    csv_file: Path
    checksum: str
    index_tokens: int
    comparison: str | None = None


COMPARISONS = {
    None: None,
    "filter_l11": owner_reading.checked,
    "filter_activity": owner_reading.current,
    "filter_containers": owner_location.checked,
    "filter_locations": owner_location.observed,
    "filter_compact": owner_location.verified,
    "filter_verified": owner_location.attested,
    "filter_attested": owner_fields.checked,
    "filter_timeline": owner_fields.current,
}


FIRST = Study(NEXT, MANIFEST, CLOSURE, WINDOWS, 30122611, OUTPUT, CSV_SHA, 6306)
CONFIRM = Study(
    owner_plan.CONFIRMED,
    "5b662db1552eb818bf56a8a0de40249453a92dbad279ecc19f416b78490c0dae",
    "1eefe8a4c01b66a6699856c3092ab89fa8b78677c5324da62aa50efa0c9fc35c",
    ("d", "e", "f"),
    30122612,
    Path("reports/vee-001-l11-confirm.csv"),
    "526e7c083f9269d9a64ca5edffb93c3bcc0aa00dc4641ce3998b9e703e220761",
    6640,
    "filter_l11",
)
VALIDATION = Study(
    owner_plan.VALIDATED,
    "1b237ce0dbe10dc2df00b0e3e5a248b1a901d77526d3c235169d498dc7e49d5b",
    "dd68f6d9284ac9a1e91066acd28304e5a726f7b721276697050b582765f80cb1",
    ("g", "h", "i"),
    30122613,
    Path("reports/vee-001-l11-validation.csv"),
    "7a5dce3bdf58630317c1f296ffca8b7344c7d47296d5f3326f109679bcb58721",
    6438,
    "filter_activity",
)
LOCATIONS = Study(
    owner_plan.LOCATIONS,
    "9e51c12928d1be6d99b11c2944709ae2c6b7abb51844c8f4adf57ecdb39a9515",
    "abc5a2e76356b8065f0749c417845e6f36cb78524e796d7fb95991edcd74493a",
    ("u", "v", "w"),
    30122614,
    Path("reports/vee-001-l11-locations.csv"),
    "c20c9e0dba41c1a3d9ce18ec79bc2ad68360dd611ad736611544fcb88829b85c",
    5878,
    "filter_containers",
)
COMPACT = Study(
    owner_plan.COMPACT,
    "3a92dd28766a13f8517a609ef597d39441b45349469db517e206c1fc7970349d",
    "14a7839f55da0cf03a9ce916306b46527c179dd97298800648d7bb7162e5b8ac",
    ("x", "y", "z"),
    30122615,
    Path("reports/vee-001-l11-compact.csv"),
    "682fd59ffa60a7c9287963df51b4e4fc3baa4b8a1e36a238bd5862d19118b029",
    5914,
    "filter_locations",
)
VERIFIED = Study(
    owner_plan.ATTESTED,
    "860ea2b4f13e76d42427a62cc31c157bc433601d0246e9d021f84378a24870fe",
    "4027f77ebc6f3af94490dfab3a9b604eebc164c207c1cc5e9e5905814e7eb00c",
    ("aa", "ab", "ac"),
    30122618,
    Path("reports/vee-001-l11-verified.csv"),
    "ad1cc27caa3fcc8cfc5af75d2e75a56bbdcc95f6008ae32901d8697ea911c4ac",
    5364,
    "filter_verified",
)


FIELDS = Study(
    owner_plan.INVITER,
    "007ba160193ee5a523baf1c16e21e3fb14f403de1a5cea503ef7afcc0c851b58",
    "b0d44d99baa612fa6ccef8a5f57118a1cb93a58d08f57a0398f78c4293b71cbb",
    ("ea", "eb", "ec"),
    30122628,
    Path("reports/vee-001-l11-inviter.csv"),
    "b2d617572509991db5e71a3067c11b9e1163333c94ed30205104bcc643d40747",
    5228,
    "filter_attested",
)


TIMELINE = Study(
    owner_plan.TIMELINE,
    owner_history.TIMELINE_PIN,
    owner_history.TIMELINE_SEAL,
    owner_history.TIMELINE_GROUPS,
    30122629,
    Path("reports/vee-001-l11-timeline.csv"),
    "fd2320a652b6593d5afbe8d28e4f65c07d1fce4df79b2ace87482ddf44968b52",
    4311,
    "filter_attested",
)


def name_boundary(probe):
    """Registered single location of an inviter's name, independent of labels."""
    return bool(
        re.search(r"\b(?:đá|đa|dạ), xem (?:(?:họ|lại) )?tên (?:ở|tại|trong)\b", probe)
    )


def details(item, case, calls, previous, changed, *, original_l11):
    before = previous
    if original_l11:
        # L11 added just one branch after WRONG_STAGE. All other
        # proposals keep the decision of the frozen revision.
        before = previous if previous.reason == "WRONG_STAGE" else changed
        require(
            before.topics == changed.topics
            or (
                before.reason == "WRONG_STAGE"
                and not before.topics
                and len(changed.topics) == 1
            ),
            "UNEXPECTED_CHANGE",
        )
    if case["status"] != "FALLBACK":
        refs = {c.key: c.topic for c in item.pool}
        require(
            {refs[k] for k in case["sources"]} == set(changed.topics), "DECISION_DRIFT"
        )
    target = name_boundary(item.row.probe)
    parts = case["parts"]
    require(
        set(parts) == set(PARTS) and all(0 < t < 60000 for t in parts.values()),
        "BAD_CLOCK",
    )
    residual = round(
        case["through_finalize_ms"] - sum(parts.values()) - case["client_ms"], 3
    )
    require(residual >= -0.005, "OVERLAPPING_CLOCKS")
    code = case["code"]
    emb, gen = (calls[code, k]["data"] for k in ("EMB", "G3"))
    return {
        "boundary": int(target),
        "before_reason": before.reason,
        "before_sources": len(before.topics),
        **{k: parts[k] for k in PARTS},
        "other_ms": residual,
        "embed_reuse": int(emb["reuse"]),
        "select_reuse": int(gen["reuse"]),
        "embed_net_ms": emb["network_ms"],
        "select_net_ms": gen["network_ms"],
        "embed_tokens": emb["usage"]["input"],
        "select_tokens": gen["usage"]["input"],
    }


def verify_timeline_wires(proof):
    """A hint never overrides the model, including for a missing proposal."""
    import json

    from .vee_context.evidence007 import study
    from .vee_context.latency.runtime import LITE, wire_key

    catalog, calls, _, _ = owner.sealed(proof)
    for q in catalog.questions:
        item = catalog.item(q.view_id, q.ref)
        sent = calls[q.ref, "G3"]
        details = sent["data"]
        pool = {c.topic: c for c in item.pool}
        options = study.refs([pool[key] for key in details["candidates"]])
        body = owner_fields.lookup_message(item, options)
        parsed = json.loads(body)
        lines = parsed["contents"][0]["parts"][0]["text"].splitlines()
        response = parsed["generationConfig"]["responseJsonSchema"]["properties"]["ids"]
        require(
            wire_key(LITE, body) == sent["wire"]
            and lines[:2] == [owner_fields._TIMELINE[item.row.stage], q.probe]
            and [x.removeprefix("*") for x in lines[2:]]
            == [f"{k} {v.title}" for k, v in options.items()]
            and response["items"]["enum"] == sorted(options)
            and len(details["proposal"]) <= response["maxItems"]
            and not response.get("minItems", 0),
            "PROMPT_DRIFT",
        )


def windows(study=FIRST):
    top = read(study.root / "series.json")
    require(digest(top) == study.pin, "PLAN_CHANGED")
    sealed = read(study.root / "closed.json")
    require(
        digest(sealed) == study.seal
        and sealed["pin"] == study.pin
        and read(study.root / "started.json") == {"pin": study.pin},
        "BAD_CLOSURE",
    )
    rows = []
    billed = 0
    trace_ids = set()
    for name, seal in zip(study.groups, sealed["windows"], strict=True):
        root = study.root / name
        plan = read(root / "plan.json")
        require_complete(root, plan)
        proof = owner.Proof(
            root,
            top["pins"][name],
            plan["catalog"],
            plan["gold"],
            plan["run"],
            seal,
            name.upper(),
        )
        part, index_fee = owner.reconcile(
            proof,
            details=partial(details, original_l11=study.comparison is None),
            selection=COMPARISONS[study.comparison],
            comparison_key=study.comparison,
        )
        report = read(root / "overview.json")
        trace_ids.update(r["trace_id"] for r in report["case_traces"])
        require(index_fee % 2 == 0, "INDEX_COST")
        totals = read(root / "closed.json")
        if study in (FIELDS, TIMELINE):
            require(
                plan["max_output_tokens"] == owner_fields.OUTPUT_LIMIT == 64
                and plan["reading"]
                == (
                    "SCREEN_LOCATION_V7_INVITER"
                    if study is FIELDS
                    else "SCREEN_LOCATION_V8_TIMELINE"
                )
                and all(int(r["output_tokens"]) <= 64 for r in part),
                "BAD_OUTPUT_LIMIT",
            )
        if study is TIMELINE:
            verify_timeline_wires(proof)
        if study in (VERIFIED, FIELDS, TIMELINE):
            probes = totals["fixture_metadata"]
            require(
                probes["misses"] >= 1
                and probes["misses"] + probes["hits"] == len(part),
                "MISSING_PROBE",
            )
            print("fixture metadata", probes)
        print(name, "index tokens", index_fee // 2, "HTTP requests", totals["requests"])
        billed += index_fee
        rows.extend(part)
    require(len(trace_ids) == len(rows) == PROTOCOL["case_count"], "DUPLICATE_TRACE")
    require(billed == study.index_tokens * 2, "INDEX_COST")
    print("index tenths of micro-USD", billed)
    return owner.table(rows)


def ratio(a, b):
    return round(100 * a / b, 4) if b else None


def score(rows, *, prior=False):
    """The positive class is a refusal. Fallback is never scored as a correct answer."""
    tp = fp = fn = tn = errors = 0
    for r in rows:
        wanted = int(r["expected_sources"]) == 0
        if r["decision"] == "FALLBACK" and not prior:
            errors += 1
            fn += int(wanted)
            continue
        refused = int(r["before_sources"]) == 0 if prior else r["decision"] == "ABSTAIN"
        if wanted and refused:
            tp += 1
        elif wanted:
            fn += 1
        elif refused:
            fp += 1
        else:
            tn += 1
    return {
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "TN": tn,
        "errors": errors,
        "precision": ratio(tp, tp + fp),
        "recall": ratio(tp, tp + fn),
    }


def p95(rows):
    return owner.percentile([float(r[FULL]) for r in rows], 0.95)


def intervals(rows, study=FIRST):
    clusters = defaultdict(list)
    for r in rows:
        clusters[r["case"][:-2], r["stage"]].append(r)
    groups = list(clusters.values())
    require(len(groups) == 9 and all(len(g) == 6 for g in groups), "BAD_CLUSTERS")
    rng = random.Random(study.seed)
    samples = defaultdict(list)
    for _ in range(10000):
        subset = [r for g in rng.choices(groups, k=len(groups)) for r in g]
        result = score(subset)
        for key in ("precision", "recall"):
            if result[key] is not None:
                samples[key].append(result[key])
        samples["p95_ms"].append(p95(subset))
    return {
        key: [owner.percentile(items, q) for q in (0.025, 0.975)]
        for key, items in samples.items()
    }


def validate(rows, study=FIRST):
    expected = [w.upper() + f"{i:02}" for w in study.groups for i in range(1, 19)]
    require([r["case"] for r in rows] == expected, "SAMPLE_CHANGED")
    for r in rows:
        require(
            r["stage"] in owner.STAGES
            and r["decision"] in {"ABSTAIN", "GROUNDED", "FALLBACK"}
            and (r["decision"] == "GROUNDED") == (int(r["sources"]) > 0)
            and math.isfinite(float(r[FULL]))
            and 0 < float(r["client_ms"]) < float(r[FULL])
            and abs(
                sum(float(r[k]) for k in (*PARTS, "other_ms", "client_ms"))
                - float(r[FULL])
            )
            < 0.005,
            "BAD_MEASUREMENT",
        )
        require(
            int(r["input_tokens"]) == int(r["embed_tokens"]) + int(r["select_tokens"])
            and int(r["tenths_micro_usd"])
            == 2 * int(r["embed_tokens"])
            + 3 * int(r["select_tokens"])
            + 25 * int(r["output_tokens"]),
            "COST_CHANGED",
        )
    for w in study.groups:
        for stage in owner.STAGES:
            group = [
                r
                for r in rows
                if r["case"].startswith(w.upper()) and r["stage"] == stage
            ]
            require(
                len(group) == 6
                and sum(int(r["expected_sources"]) == 0 for r in group) == 3
                and sum(int(r["boundary"]) for r in group) == 1,
                "GROUP_DRIFT",
            )


def summary(rows, study=FIRST):
    validate(rows, study)
    for w in [*(g.upper() for g in study.groups), ""]:
        batch = [r for r in rows if r["case"].startswith(w)]
        result = score(batch)
        full = [float(r[FULL]) for r in batch]
        print(
            w or "all",
            len(batch),
            result,
            "P50/P95/max",
            owner.percentile(full, 0.5),
            p95(batch),
            max(full),
            "under 3s",
            sum(x < 3000 for x in full),
            "exact",
            sum(int(r["delivered_exact"]) for r in batch),
        )
    print(
        study.comparison or "pre-L11 offline",
        score(rows, prior=True),
    )
    print(
        "paired changes",
        [r["case"] for r in rows if r["before_sources"] != r["offline_sources"]],
    )
    print("cluster 95%", intervals(rows, study))
    print("reasons", dict(Counter(r["reason"] for r in rows)))
    for field in (
        *PARTS,
        "other_ms",
        "embed_net_ms",
        "select_net_ms",
        "client_ms",
        FULL,
    ):
        print(field, owner.times([float(r[field]) for r in rows]))
    for field in (
        "embed_reuse",
        "select_reuse",
        "expected_sources",
        "sources",
        "dense5_all",
        "shortlist_all",
        "model_exact",
        "delivered_exact",
        "embed_tokens",
        "select_tokens",
        "output_tokens",
        "tenths_micro_usd",
    ):
        values = [int(r[field]) for r in rows if r[field] != ""]
        print(field, sum(values), "n", len(values))
    total = sum(int(r["tenths_micro_usd"]) for r in rows) + 2 * study.index_tokens
    print(
        "index tokens",
        study.index_tokens,
        "estimated USD including index",
        total / 10000000,
    )
    print("three requested targets", "PASS" if meets_targets(rows) else "FAIL")
    print("RG08 exploratory gates", "PASS" if passes(rows) else "FAIL")


def meets_targets(rows):
    """Report the three requested metrics independently of the full RG08 gate."""
    limits = PROTOCOL["thresholds"]
    result = score(rows)
    return (
        len(rows) == PROTOCOL["case_count"]
        and (result["precision"] or 0) >= limits["precision_min"] * 100
        and (result["recall"] or 0) >= limits["recall_min"] * 100
        and p95(rows) < limits["pipeline_p95_ms_lt"]
    )


def passes(rows):
    """All registered cases, strict latency boundary, no unsupported answers."""
    return (
        meets_targets(rows)
        and not score(rows)["errors"]
        and all(int(r["delivered_exact"]) for r in rows if r["decision"] == "GROUNDED")
    )


def diagnostic_table(name, expected):
    path = OUTPUT.with_name("vee-001-l11-" + name + ".csv")
    raw = path.read_text(encoding="utf8")
    require(sha256(raw.encode()).hexdigest() == expected, "DIAGNOSTIC_CHANGED")
    return list(csv.DictReader(io.StringIO(raw)))


def partial_rows(stopped=owner_history.PARTIAL):
    """Only observed cases count. An interrupted prefix never passes RG08."""
    name, pin, seal, groups = stopped
    root = owner_plan.HOME / name
    archives = list(owner_history._stopped(root, pin, seal, groups))
    observed = {
        owner_history.PARTIAL_PIN: [(18, 6, 774, seal)],
        owner_history.LIMIT_PIN: [(18, 2, 0, seal)],
        owner_history.TIMEOUT_PIN: [
            (18, 1, 0, owner_history.TIMEOUT_SEALS[0]),
            (5, 1, 106, owner_history.TIMEOUT_SEALS[1]),
        ],
    }[pin]
    all_rows = []
    for i, (size, errors, held, checkpoint) in enumerate(observed):
        _, plan, ledger = archives[i]
        proof = owner.Proof(
            root / groups[i],
            digest(plan),
            plan["catalog"],
            plan["gold"],
            plan["run"],
            checkpoint,
            groups[i].upper(),
        )
        all_rows.extend(_partial_window(proof, size, errors, held, ledger))
    return all_rows


def _partial_window(proof, size, errors, held, ledger):
    catalog, calls, overview, closed = owner._sealed_snapshots(
        proof, expected_cases=size
    )
    rag = overview["vee"]["rag"]
    prefix = proof.root.name.upper()
    embedded_only = prefix == "DB"
    unmetered = int(held > 0)
    count = 2 * size - int(embedded_only)
    require(
        closed["outbox"]["held"] == held and len(ledger) == 18 + count,
        "PARTIAL_CHANGED",
    )
    snapshots = []
    rows = []
    for i, q in enumerate(catalog.questions[:size], 1):
        case = read(proof.root / "cases" / (q.ref + ".json"))
        raw = read(proof.root / "http" / (q.ref + ".json"))
        require(
            case["code"] == q.ref
            and case["stage"] == q.view_id
            and all(case[k] == v for k, v in raw.items()),
            "HTTP_CHANGED",
        )
        steps = owner.steps_for(case)
        bill, _ = owner.check_provider(q.ref, case, calls, steps)
        embedding = calls[q.ref, "EMB"]
        generation = calls.get((q.ref, "G3"))
        if embedded_only and i == size:
            require(
                generation is None
                and embedding["state"] == "UNKNOWN_SENT"
                and case["status"] == "FALLBACK"
                and case["reason"] == "TIMEOUT"
                and steps[-1]["reason"] == "TIMEOUT"
                and bill["unmetered"] == 1,
                "UNVERIFIED_EMBED_TIMEOUT",
            )
        elif generation and generation["state"] == "REJECTED":
            require(
                case["reason"] == "UNAVAILABLE"
                and bill["unmetered"] == unmetered
                and steps[-3]["reason"]
                == ("RAG_MALFORMED" if prefix == "BA" else "RAG_PROVIDER"),
                "MISSING_REJECTION",
            )
        else:
            require(
                generation is not None
                and generation["state"] == "SUCCEEDED"
                and case["reason"] != "UNAVAILABLE"
                and bill["unmetered"] == 0,
                "UNEXPECTED_FAILURE",
            )
        item = catalog.item(q.view_id, q.ref)
        topics = {card.key: card.topic for card in item.pool}
        shown = {topics[k] for k in case["sources"]}
        generated = generation["data"] if generation else {}
        require(shown <= set(generated.get("proposal", [])), "INVENTED_SOURCE")
        index = {
            "case": f"{prefix}{i:02}",
            "stage": q.view_id,
            "boundary": int(name_boundary(q.probe)),
            "decision": case["status"],
            "reason": generated.get("error", case["reason"]),
            "sources": len(shown),
            **case["parts"],
            "client_ms": case["client_ms"],
            FULL: case["through_finalize_ms"],
            "embed_ms": embedding["data"]["elapsed_ms"],
            "select_ms": generated.get("elapsed_ms", ""),
            "unmetered": bill["unmetered"],
            "tenths_micro_usd": bill["tenths_micro_usd"] if generation else "",
        }
        rows.append((index, q.ref, shown))
        snapshots.append(case)
    owner.project(snapshots, rag)
    require(
        rag["attempts"] == rag["cases"] == overview["vee"]["finalizations"] == size
        and rag["test_calls"] == 0
        and rag["unmetered"] == unmetered
        and rag["provider_calls"] == count
        and rag["fallback"] == errors
        and rag["tenths_micro_usd"]
        == sum(r["tenths_micro_usd"] or 0 for r, _, _ in rows)
        and len({c["trace"]["trace_id"] for c in snapshots}) == size
        and {c["trace"]["trace_id"] for c in snapshots}
        == {c["trace_id"] for c in overview["case_traces"]},
        "PARTIAL_GAP",
    )
    labels = read(proof.root / "referee" / "gold.json")
    require(digest(labels) == proof.labels, "LABEL_DRIFT")
    return [
        row
        | {
            "expected_sources": len(labels[code]),
            "delivered_exact": int(
                row["decision"] != "FALLBACK" and shown == set(labels[code])
            ),
        }
        for row, code, shown in rows
    ]


def check_partial(private):
    rows = diagnostic_table(
        "interrupted",
        "f6fa494497441cb248be1268e1ada55e2d58a852f09f0af90d1655e11de8aca2",
    )
    require(
        [r["case"] for r in rows] == [f"J{i:02}" for i in range(1, 19)]
        and sum(int(r["unmetered"]) for r in rows) == 1
        and sum(r["reason"] == "TIMEOUT" for r in rows) == 5
        and sum(r["reason"] == "HTTP_503" for r in rows) == 1,
        "PARTIAL_CASES",
    )
    if private:
        require(owner.table(partial_rows()) == owner.table(rows), "PARTIAL_CHANGED")
    print("J only, incomplete study:", score(rows), "P95 ms", p95(rows))
    limited = diagnostic_table(
        "limited", "73cc2bcfc04a30509500cb1828f750647ab96115f84f737cda7551019936aee0"
    )
    require(
        [r["case"] for r in limited] == [f"BA{i:02}" for i in range(1, 19)]
        and sum(int(r["unmetered"]) for r in limited) == 0
        and sum(r["reason"] == "INCOMPLETE" for r in limited) == 2,
        "PARTIAL_CASES",
    )
    if private:
        require(
            owner.table(partial_rows(owner_history.LIMITED)) == owner.table(limited),
            "PARTIAL_CHANGED",
        )
    print("BA only, incomplete study:", score(limited), "P95 ms", p95(limited))

    timeout = diagnostic_table(
        "timeout", "ae38a201810768e87c51a0cfcf96a1e556af5ac94e60c9748a5c1053b4156788"
    )
    require(
        [r["case"] for r in timeout]
        == [f"DA{i:02}" for i in range(1, 19)] + [f"DB{i:02}" for i in range(1, 6)]
        and sum(int(r["unmetered"]) for r in timeout) == 1
        and timeout[-1]["select_ms"] == timeout[-1]["tenths_micro_usd"] == ""
        and [r["case"] for r in timeout if r["decision"] == "FALLBACK"]
        == ["DA01", "DB05"]
        and not meets_targets(timeout),
        "INCOMPLETE_STUDY",
    )
    if private:
        require(
            owner.table(partial_rows(owner_history.TIMEOUT)) == owner.table(timeout),
            "TIMEOUT_CHANGED",
        )
    print("DA and prefix DB, incomplete study:", score(timeout), "P95 ms", p95(timeout))
    return rows + limited + timeout


def verify_history():
    """Reconstruct all reservations and spent totals without opening a provider."""
    from .vee_context.evidence007 import study

    first = TIMELINE.root / TIMELINE.groups[0]
    for name, _, _, groups in owner_history.STUDIES:
        root = owner_plan.HOME / name
        study.permit(root, "local")
        for key in groups:
            study.permit(root / key, "local")
    catalog = owner_plan.Catalog(
        read(first / "catalog.json"), expected=read(first / "plan.json")["catalog"]
    )
    sent, history = owner_plan.history_for(catalog)
    reserved = set()
    codes = set()
    spent = 0
    for name, pin, seal, groups in owner_history.STUDIES:
        root = owner_plan.HOME / name
        top = read(root / "series.json")
        fetch = (
            owner_history._archive
            if (root / "closed.json").exists()
            else owner_history._stopped
        )
        planned = 0
        for key, (snapshot, plan, ledger) in zip(
            groups, fetch(root, pin, seal, groups), strict=True
        ):
            ids = {q.ref for q in snapshot.questions}
            allowed = {wire for options in plan["allow"].values() for wire in options}
            ceiling = sum(max(options.values()) for options in plan["allow"].values())
            issued = {r["wire"] for r in ledger}
            require(
                digest(plan) == top["pins"][key]
                and plan["history"] == history
                and ceiling == plan["reserved_max"]
                and len(ids) == 18
                and ids.isdisjoint(codes)
                and len(allowed) == 144
                and allowed.isdisjoint(sent)
                and allowed.isdisjoint(reserved)
                and len(issued) == len(ledger)
                and issued <= allowed,
                "REPLAY_OR_RESERVATION_DRIFT",
            )
            reserved.update(allowed)
            sent.update(issued)
            codes.update(ids)
            planned += ceiling
            spent += sum(
                r["paid"] if r["paid"] is not None else r["hold"] for r in ledger
            )
        require(
            planned
            == top["reserved_max"]
            <= top["budget"]
            == 120000 - history.get("spent", 0)
            and spent - history.get("spent", 0) <= planned,
            "LEDGER_DRIFT",
        )
        history = {
            "count": len(sent),
            "digest": digest(sorted(sent)),
            "previous_texts": history["previous_texts"] + 54,
            "excluded_variants": len(reserved - sent),
            "parent": seal,
            "spent": spent,
        }
    require(
        len(sent) == 7500
        and len(reserved - sent) == 4126
        and spent == owner_history.SPENT,
        "CLOSED_ARCHIVE_DRIFT",
    )
    print(
        "Distinct dispatches incl. previous studies",
        len(sent),
        "reserved but unsent",
        len(reserved - sent),
    )


def index_rows():
    """Include the rejected index and unused windows in the accounting."""
    ordered = []
    for study in (
        FIRST,
        CONFIRM,
        VALIDATION,
        LOCATIONS,
        COMPACT,
        owner_history.STOPPED,
        owner_history.PARTIAL,
        VERIFIED,
        owner_history.LIMITED,
        owner_history.OUTAGE,
        owner_history.TIMEOUT,
        FIELDS,
        TIMELINE,
    ):
        if not isinstance(study, Study):
            stopped = study
            groups = stopped[3]
            ledgers = [
                log
                for _, _, log in owner_history._stopped(
                    owner_plan.HOME / stopped[0], *stopped[1:]
                )
            ]
        else:
            groups = study.groups
            ledgers = []
            for key in groups:
                root = study.root / key
                entries = receipts(root, read(root / "plan.json")["run"])
                require(len(entries) == 54, "INCOMPLETE_LEDGER")
                ledgers.append(entries)
        tokens = 0
        for key, entries in zip(groups, ledgers, strict=True):
            index = entries[:18]
            successful = [r for r in index if r["state"] == "SUCCEEDED"]
            require(all(r["step"] == "EMB" for r in index), "INDEX_PHASE")
            inputs = sum(r["data"]["usage"]["input"] for r in successful)
            tokens += inputs
            ordered.append(
                {
                    "group": key.upper(),
                    "status": (
                        "NOT_STARTED"
                        if not index
                        else "COMPLETE"
                        if len(successful) == 18
                        else index[-1]["data"]["error"]
                    ),
                    "sent": len(index),
                    "succeeded": len(successful),
                    "index_tokens": inputs,
                    "index_network_ms": round(
                        sum(r["data"]["elapsed_ms"] for r in index), 3
                    ),
                    "index_span_s": int(
                        (
                            datetime.fromisoformat(index[-1]["done"])
                            - datetime.fromisoformat(index[0]["sent"])
                        ).total_seconds()
                    )
                    if index
                    else "",
                    "window_ledger_micro_usd": sum(
                        r["paid"] for r in entries if r["paid"] is not None
                    ),
                    "window_unresolved_micro_usd": sum(
                        r["hold"] for r in entries if r["paid"] is None
                    ),
                }
            )
        expected = (
            study.index_tokens
            if isinstance(study, Study)
            else {
                owner_history.STOPPED_PIN: 309,
                owner_history.PARTIAL_PIN: 1912,
                owner_history.LIMIT_PIN: 1850,
                owner_history.OUTAGE_PIN: 0,
                owner_history.TIMEOUT_PIN: 3516,
            }[study[1]]
        )
        require(tokens == expected, "INDEX_COST")
    return ordered


def check_indexes(private):
    rows = diagnostic_table(
        "index", "fdb77e12a1c6cf73bf3c8c0d6fc7d6b66d46883a988bee9f46c45cb596d67d2d"
    )
    require(
        [r["group"] for r in rows]
        == [
            *"ABCDEFGHIUVWXYZRSTJKN",
            "AA",
            "AB",
            "AC",
            "BA",
            "BB",
            "BC",
            "CA",
            "CB",
            "CC",
            "DA",
            "DB",
            "DC",
            "EA",
            "EB",
            "EC",
            "FA",
            "FB",
            "FC",
        ],
        "INDEX_ORDER",
    )
    require(
        Counter(r["status"] for r in rows)
        == {"COMPLETE": 28, "HTTP_503": 2, "NOT_STARTED": 9},
        "INDEX_WINDOWS",
    )
    require(
        sum(int(r["sent"]) for r in rows) == 509
        and sum(int(r["succeeded"]) for r in rows) == 507
        and sum(int(r["window_unresolved_micro_usd"]) for r in rows) == 1215,
        "INDEX_LEDGER",
    )
    upper = sum(
        int(r["window_ledger_micro_usd"]) + int(r["window_unresolved_micro_usd"])
        for r in rows
    )
    require(upper == owner_history.SPENT <= 120000, "INDEX_BUDGET")
    if private:
        require(owner.table(index_rows()) == owner.table(rows), "INDEX_CHANGED")
    print(
        "Indexing: 507/509, R and CA HTTP 503, S/T/K/N/BB/BC/CB/CC/DC not started. Total rounded incl. hold, micro-USD:",
        upper,
    )


def compare_guards(private, observations):
    """Post-hoc local comparison, never a timing or model-quality estimate."""
    rows = diagnostic_table(
        "guards", "61acb975765e85ec5a87521957e6d94331f44d37bb0027fa55f4bf779b0f2557"
    )
    stored = {r["case"]: r for r in observations}
    require(
        len({r["case"] for r in rows}) == len(rows) == 383
        and {r["case"] for r in rows} == set(stored)
        and all(
            r["observed"] == stored[r["case"]]["decision"]
            and r["expected_sources"] == stored[r["case"]]["expected_sources"]
            and (r["decision"] == "FALLBACK") == (r["observed"] == "FALLBACK")
            and (r["decision"] != "FALLBACK" or r["delivered_exact"] == "0")
            for r in rows
        ),
        "REVIEW_DRIFT",
    )
    if private:
        from . import vee_l11_review

        require(
            owner.table(list(vee_l11_review.rows())) == owner.table(rows),
            "LOCAL_GUARD_DRIFT",
        )
    captured = [r for r in rows if r["proposal_size"]]
    bounded = [r for r in captured if r["schema_max_items"] == "1"]
    require(
        len(captured) == 379
        and len(bounded) == 64
        and all(
            r["expected_sources"] == "1" and stored[r["case"]]["boundary"] == "1"
            for r in bounded
        )
        and [r["case"] for r in bounded if int(r["proposal_size"]) > 1]
        == ["A01", "DB03"],
        "INVITER_DRIFT",
    )
    for label, group in (("observed", list(stored.values())), ("local only", rows)):
        print(
            label,
            len(group),
            score(group),
            "exact",
            sum(int(r["delivered_exact"]) for r in group),
        )
    print(
        "Changed decisions", [r["case"] for r in rows if r["observed"] != r["decision"]]
    )

    return rows


def local_changes(baseline):
    """Compare only the final source decision. Omit raw queries, IDs and timings."""
    from . import vee_l11_review

    revised = list(vee_l11_review.rows(read_only=True))
    require(len(revised) == len(baseline) == 491, "REVIEW_COVERAGE")
    changes = []
    for old, new in zip(baseline, revised, strict=True):
        require(
            old["case"] == new["case"]
            and int(old["expected_sources"]) == new["expected_sources"]
            and (old["decision"] == "FALLBACK") == (new["decision"] == "FALLBACK"),
            "REVIEW_MISMATCH",
        )
        if old["decision"] == new["decision"]:
            require(
                int(old["delivered_exact"]) == new["delivered_exact"],
                "SUBSTITUTED_SOURCE",
            )
            continue
        changes.append(
            {
                "case": new["case"],
                "proposal_size": new["proposal_size"],
                "expected_sources": new["expected_sources"],
                "v8_decision": old["decision"],
                "v8_exact": int(old["delivered_exact"]),
                "v9_decision": new["decision"],
                "v9_exact": new["delivered_exact"],
            }
        )
    return changes


def compare_read_only(private, baseline):
    """Only the V8/V9 difference, never a new service response or latency sample."""
    changes = diagnostic_table(
        "read-only", "1e15c02295cd5be51f81a18bfef016845885d51280568a9243fcdcce82007f56"
    )
    if private:
        require(
            owner.table(local_changes(baseline)) == owner.table(changes),
            "READ_ONLY_DRIFT",
        )
    revised = {row["case"]: row for row in baseline}
    require(len(revised) == len(baseline) == 491, "BAD_BASELINE")
    for change in changes:
        row = revised[change["case"]]
        require(
            change["expected_sources"] == row["expected_sources"]
            and change["v8_decision"] == row["decision"]
            and change["v8_exact"] == row["delivered_exact"]
            and change["proposal_size"] == "1"
            and {change["v8_decision"], change["v9_decision"]}
            == {"GROUNDED", "ABSTAIN"}
            and change["v9_exact"] == "1"
            and (change["v9_decision"] == "ABSTAIN")
            == (row["expected_sources"] == "0"),
            "INVALID_LOCAL_CHANGE",
        )
        revised[row["case"]] = dict(
            row, decision=change["v9_decision"], delivered_exact=change["v9_exact"]
        )
    print("Offline changes", [r["case"] for r in changes])
    for version, rows in (("V8", baseline), ("V9", list(revised.values()))):
        for subset in (rows, rows[-54:]):
            print(
                "Offline only",
                version,
                len(subset),
                score(subset),
                "exact",
                sum(int(r["delivered_exact"]) for r in subset),
            )


def probe_diagnostics():
    rows = diagnostic_table(
        "probes", "1745295129972da7c57de6734d019325bfe2bf49a5328991a7ef2c43da3616eb"
    )
    require(len(rows) == 576, "MISSING_PROBE")
    for seed in range(30122622, 30122628):
        modes = (
            {"separate", "generate", "combined"}
            if seed < 30122625
            else {"separate", "batch", "quiet"}
        )
        sample = [r for r in rows if int(r["seed"]) == seed]
        for block in range(1, 33):
            trio = [r for r in sample if int(r["block"]) == block]
            require(
                {r["mode"] for r in trio} == modes
                and sorted(int(r["position"]) for r in trio) == [1, 2, 3]
                and all(
                    0 < float(r["ms"]) < 60000 and 0 <= float(r["cpu_pct"]) <= 100
                    for r in trio
                ),
                "MISSING_PROBE",
            )
        print(
            "Cold readiness",
            seed,
            {
                name: owner.times([float(r["ms"]) for r in sample if r["mode"] == name])
                for name in sorted(modes)
            },
        )
    times = defaultdict(dict)
    for r in rows:
        if int(r["seed"]) >= 30122625:
            times[r["mode"]][r["seed"], r["block"]] = float(r["ms"])
    for key, points in sorted(times.items()):
        print(
            "Cold readiness",
            key,
            owner.times(list(points.values())),
            "faster pairs",
            sum(value < times["separate"][block] for block, value in points.items()),
        )


def diagnostics():
    """Local component measurements only, excluded from live AI results."""

    rows = diagnostic_table(
        "local", "71d84551252b525ea9ee8816c715d7856341a854041603454f8358660f8f1975"
    )
    require(len(rows) == 72, "INCOMPLETE_LOCAL")
    for config in ("before", "after", "bounded"):
        run = [r for r in rows if r["config"] == config]
        require(
            {(int(r["run"]), int(r["position"])) for r in run}
            == {(n, i) for n in range(1, 5) for i in range(1, 7)}
            and all(
                abs(
                    float(r["local_ms"])
                    + float(r["test_lookup_ms"])
                    - float(r["through_ms"])
                )
                < 0.002
                and bool(r["readiness_ms"]) == (r["position"] == "1")
                for r in run
            ),
            "LOCAL_CLOCK_CHANGED",
        )
        for key in ("readiness_ms", "decode_ms", "local_ms"):
            ms = [float(r[key]) for r in run if r[key]]
            print(
                "local only",
                config,
                key,
                len(ms),
                round(median(ms), 3),
                owner.percentile(ms, 0.95),
            )
    trials = diagnostic_table(
        "decode", "ad88376b18a659d589adfc4a807f1e00ed438a7d18d6e0b392cd0b0a185d73dc"
    )
    require(len(trials) == 64, "INCOMPLETE_DECODE")
    for threads in range(1, 5):
        run = [r for r in trials if int(r["threads"]) == threads]
        require(
            {int(r["repetition"]) for r in run} == set(range(1, 17)), "INCOMPLETE_ARM"
        )
        ms = [float(r["decode_ms"]) for r in run]
        print(
            "decode", threads, len(ms), round(median(ms), 3), owner.percentile(ms, 0.95)
        )

    filters = diagnostic_table(
        "filters", "28a45f788ef0d6adc4d4321aafbf5f5bb0dec29b15fb88c1dd1cf74362e95014"
    )
    modes = ("default", "one_filter", "one_filter_and_output")
    require(
        len(filters) == 72
        and {(int(r["round"]), r["mode"]) for r in filters}
        == {(i, mode) for i in range(1, 25) for mode in modes}
        and {(int(r["round"]), int(r["order"])) for r in filters}
        == {(i, j) for i in range(1, 25) for j in range(1, 4)},
        "INCOMPLETE_FILTERS",
    )
    for mode in modes:
        ms = [float(r["elapsed_ms"]) for r in filters if r["mode"] == mode]
        print("filter only", mode, len(ms), owner.percentile(ms, 0.95))

    checks = diagnostic_table(
        "metadata", "ccb8847191d332a15bc840415e8b4d629f723b71be6fdd635f85ff3a45422352"
    )
    require(
        len(checks) == 72
        and {(int(r["batch"]), int(r["position"]), r["mode"]) for r in checks}
        == {
            (b, p, m)
            for b in range(1, 7)
            for p in range(1, 7)
            for m in ("fresh", "verified")
        },
        "INCOMPLETE_METADATA",
    )
    for mode in ("fresh", "verified"):
        ms = [float(r["ms"]) for r in checks if r["mode"] == mode]
        warm = [
            float(r["ms"]) for r in checks if r["mode"] == mode and r["position"] != "1"
        ]
        print(
            "fixture admission",
            mode,
            "n",
            len(ms),
            "p50/p95",
            owner.times(ms)[1:],
            "warm",
            owner.times(warm),
        )


def utilization(measured):
    """Check the CPU diagnostic independently of the acceptance gate."""
    load = diagnostic_table(
        "load", "03731e3108b51a08702fabe0cd1a7a67361a29798d91ec14d63de1834477c482"
    )
    require(
        len(measured) == len(load) == len({r["case"] for r in load}),
        "CPU_COVERAGE",
    )
    for live, observed in zip(measured, load, strict=True):
        require(
            observed["case"] == live["case"]
            and int(observed["samples"]) > 0
            and 0 <= float(observed["cpu_pct"]) <= 100
            and float(observed[FULL]) == float(live[FULL])
            and float(observed["lookup_ms"]) == float(live["client_ms"])
            and float(observed["worker_ms"]) == float(live["worker_ms"])
            and abs(
                float(observed["local_excluding_lookup_ms"])
                + float(live["client_ms"])
                - float(live[FULL])
            )
            < 0.002,
            "LOAD_MISMATCH",
        )
    for start in range(0, len(load), 54):
        group = load[start : start + 54]
        print(
            "CPU",
            group[0]["case"],
            "median",
            median(float(r["cpu_pct"]) for r in group),
            ">=90%",
            sum(float(r["cpu_pct"]) >= 90 for r in group),
        )
    for heavy in (False, True):
        group = [r for r in load if (float(r["cpu_pct"]) >= 90) == heavy]
        print(
            "CPU>=90%",
            heavy,
            "n",
            len(group),
            "P95",
            p95(group),
            "P95 local",
            owner.percentile(
                [float(r["local_excluding_lookup_ms"]) for r in group], 0.95
            ),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--receipts",
        action="store_true",
        help="Also require original private snapshots",
    )
    args = parser.parse_args()
    if args.receipts:
        verify_history()
    diagnostics()
    interrupted = check_partial(args.receipts)
    probe_diagnostics()
    check_indexes(args.receipts)
    observed = []
    for study in (
        FIRST,
        CONFIRM,
        VALIDATION,
        LOCATIONS,
        COMPACT,
        VERIFIED,
        FIELDS,
        TIMELINE,
    ):
        text = study.csv_file.read_text(encoding="utf8")
        require(
            sha256(text.encode("utf8")).hexdigest() == study.checksum,
            "PUBLIC_REPORT_CHANGED",
        )
        if args.receipts:
            require(text == windows(study), "SNAPSHOTS_CHANGED")
        data = list(csv.DictReader(io.StringIO(text)))
        summary(data, study)
        observed.extend(data)
    development = [
        r
        for r in observed
        if r["case"][:-2].lower() not in (FIELDS.groups + TIMELINE.groups)
    ]
    dev_guards = compare_guards(args.receipts, development + interrupted)
    later = [
        r
        for r in observed
        if r["case"][:-2].lower() in (FIELDS.groups + TIMELINE.groups)
    ]
    compare_read_only(args.receipts, dev_guards + later)
    utilization(observed)


if __name__ == "__main__":
    main()
