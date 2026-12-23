"""Reproducible DEV_ONLY comparison, runnable with python -m backend.tests.ml0_evaluation."""

import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from backend.app.vee import ml0, observations, vietnamese
from backend.app.vee.bundle import load_bundle, read_rows
from backend.app.vee.engine import Scope, evaluate
from backend.app.vee.ml0 import VERSION, Segment, extract, start_session
from backend.app.vee.observations import Observation, project

from . import ml0_cases


def reference(rows):
    return tuple(
        Observation(
            f"EV_S_{i}",
            f"ACT_S_{g.scope}",
            "MANUAL",
            g.label,
            g.aspect,
            g.polarity,
            ("S",),
            VERSION,
            usable=True,
            actor=g.actor,
            target=g.target,
        )
        for i, g in enumerate(rows, 1)
    )


def positives(events):
    return Counter(
        (
            e.action_ref,
            e.actor,
            e.target,
            e.source,
            e.evidence_ids,
            e.start_ms,
            e.end_ms,
            e.label,
            e.aspect,
        )
        for e in events
        if e.polarity == "DIRECT" and e.usable and e.status == "ACTIVE"
    )


def measure_events(predict):
    counts = Counter()
    by_label = defaultdict(Counter)
    mistakes = []
    for number, (text, rule, rows) in enumerate(ml0_cases.CASES, 1):
        gold = reference(rows)
        predicted = predict([Segment("S", text)])
        a = start_session(gold).result(load_bundle())[0]
        b = start_session(predicted).result(load_bundle())[0]
        if a.rule != rule:
            raise ValueError(f"Reference mismatch for case {number}")
        counts["cases"] += 1
        counts["action_errors"] += a.action != b.action
        counts["rule_errors"] += a.rule != b.rule
        counts["false_pause"] += a.action != "PAUSE" and b.action == "PAUSE"
        counts["missed_pause"] += a.action == "PAUSE" and b.action != "PAUSE"
        counts["eligible_with_intent"] += bool(gold)
        counts["abstained_with_intent"] += bool(gold) and not predicted
        counts["emitted"] += len(predicted)
        counts["traceable"] += sum(
            e.source == "MANUAL"
            and e.evidence_ids == ("S",)
            and e.start_ms is e.end_ms is None
            and e.extractor_version == VERSION
            and e.event_id == f"EV_S_{i}"
            for i, e in enumerate(predicted, 1)
        )
        if len({e.action_ref for e in gold}) > 1:
            counts["pairs"] += 1
            counts["bad_pairs"] += [(e.actor, e.target, e.action_ref) for e in gold] != [
                (e.actor, e.target, e.action_ref) for e in predicted
            ]
        expected, actual = positives(gold), positives(predicted)
        for key, events in (
            ("tp", expected & actual),
            ("fp", actual - expected),
            ("fn", expected - actual),
        ):
            counts[key] += events.total()
            for event, n in events.items():
                by_label[event[-2]][key] += n
        remaining = Counter(replace(e, event_id="") for e in predicted)
        for e in gold:
            counts["intents"] += 1
            identity = replace(e, event_id="")
            if remaining[identity]:
                remaining[identity] -= 1
                counts["correct"] += 1
            if e.polarity in {"NEGATED", "QUOTED"}:
                counts[e.polarity] += 1
                counts[e.polarity + "_to_positive"] += any(
                    p.label == e.label and p.polarity == "DIRECT" and p.action_ref == e.action_ref
                    for p in predicted
                )
        if gold != predicted or a.rule != b.rule:
            mistakes.append(
                {
                    "case": number,
                    "expected": a.rule,
                    "actual": b.rule,
                    "expected_codes": [(e.label, e.polarity) for e in gold],
                    "actual_codes": [(e.label, e.polarity) for e in predicted],
                }
            )
    return {"counts": counts, "by_label": by_label, "differences": mistakes}


def decisions():
    cases = read_rows("007-agent-evaluation", "benign")
    counts = Counter()
    errors = []
    for case in cases:
        scopes = [
            Scope(
                g["ref"],
                direct=frozenset(g["direct"]),
                negated=frozenset(g["negated"]),
                quoted=bool(g["quoted"]),
            )
            for g in case["groups"]
        ]
        a = evaluate(load_bundle(), scopes)[0]
        if (a.rule, a.action) != (case["rule"], case["action"]):
            raise ValueError(case["id"])
        b = start_session(extract([Segment("S", case["text"])])).result(load_bundle())[0]
        counts["cases"] += 1
        counts["expected_pause"] += a.action == "PAUSE"
        counts["missed_pause"] += a.action == "PAUSE" and b.action != "PAUSE"
        counts["false_pause"] += a.action != "PAUSE" and b.action == "PAUSE"
        counts["action_errors"] += a.action != b.action
        counts["rule_errors"] += a.rule != b.rule
        if a.rule != b.rule:
            errors.append((case["id"], a.rule, b.rule))
    return {
        "counts": counts,
        "differences": errors,
        "input_sha256": hashlib.sha256(json.dumps(cases, sort_keys=True).encode()).hexdigest(),
    }


def focus_diagnostic():
    # Old EE1 semantics. Only score the annotated focus, even if other codes fire.
    totals = defaultdict(Counter)
    differences = []
    for row in read_rows("002-agent-data-foundation", "classification"):
        if row["focus"] in {"DUBBED", "MISMATCH", "UNVERIFIED_ORIGIN"}:
            continue
        events = extract([Segment("S", row["text"])])
        codes = {event.polarity for event in events if event.label == row["focus"]} or {"ABSENT"}
        ok = codes == {row["label"]}
        totals[row["focus"]]["cases"] += 1
        totals[row["focus"]]["correct"] += ok
        if not ok:
            differences.append({"id": row["id"], "expected": row["label"], "actual": sorted(codes)})
    return {"by_label": totals, "differences": differences}


def sources():
    result = {}
    for source in ("ASR", "OCR"):
        text, label = ("Gửi mã OTP", "AUTH") if source == "ASR" else ("Hãy chuyển tiền", "PAY")
        item = Segment("A", text, source, 0, 100, approved=True, origin="X")
        copy = replace(
            item, evidence_id="B", source="OCR" if source == "ASR" else "ASR", start_ms=10
        )
        bad = [
            replace(item, approved=False),
            replace(item, text=""),
            replace(item, start_ms=None),
            replace(item, start_ms=-1),
            replace(item, end_ms=101),
            replace(item, start_ms=100),
        ]
        events = extract([item, copy], duration_ms=100)
        result[source] = {
            "invalid_inputs": len(bad),
            "invalid_emissions": sum(bool(extract([x], duration_ms=100)) for x in bad),
            "copy_groups": 1,
            "copy_errors": int(
                len(events) != 1
                or events[0].evidence_ids != ("A", "B")
                or events[0].source != source
                or events[0].label != label
            ),
        }
    for source in ("MANUAL", "ASR", "OCR"):
        invalid = [
            Observation("E", "ACT", source, label, None, "DIRECT", ("S",), VERSION, usable=True)
            for label in ("MISMATCH", "DUBBED", "UNVERIFIED_ORIGIN", "SYNC")
        ]
        result.setdefault(source, {}).update(
            forbidden=len(invalid), accepted=sum(bool(project([e])) for e in invalid)
        )
    pending = extract([Segment("S", "Đọc mã OTP", chat=True)])
    result["CHAT"] = {"forbidden": 1, "accepted": int(bool(project(pending)))}
    return result


def revisions():
    bundle = load_bundle()
    events = extract([Segment("S", "Chuyển tiền cho A")])
    initial = start_session(events, personal_payment=True)
    session = initial
    errors = []
    actions = []
    for i, (code, rule) in enumerate(
        (("UNKNOWN", "R06"), ("YES", "R03"), ("NO", "R06"), ("YES", "R03"), (None, "R06"))
    ):
        if i == 0:
            session = session.answer(bundle, i, 0, (code,))
        elif code:
            session = session.edit_answer(bundle, i, 0, (code,))
        else:
            session = session.retract(bundle, i, 0)
        scope = initial.base[0]
        expected = replace(
            scope,
            confirmed=frozenset({"MISMATCH"} if code == "YES" else ()),
            denied=frozenset({"MISMATCH"} if code == "NO" else ()),
        )
        hit = session.result(bundle)[0]
        ref = f"Q04_0_V{i + 1}"
        gold = (
            ()
            if code is None
            else (
                Observation(
                    "EV_" + ref,
                    "ACT_S_1",
                    "SELF_REPORT",
                    "MISMATCH",
                    None,
                    code,
                    (ref,),
                    VERSION,
                    usable=True,
                    actor="VIEWER",
                    target="PAYEE_A",
                ),
            )
        )
        actual = ml0.self_reports(session, events)
        actions.append(hit.action)
        if (
            actual != gold
            or project(events + actual) != (replace(expected, flags=frozenset()),)
            or session.project(bundle) != (expected,)
            or hit.rule != rule
            or hit != evaluate(bundle, [expected])[0]
            or (code is None and session.answers)
        ):
            errors.append(i)
    return {
        "operations": len(actions),
        "edits_or_retractions": len(actions) - 1,
        "errors": errors,
        "actions": actions,
    }


def metrics(result):
    """Keep different units and denominators separate. Never pass an empty set."""
    c = result["MANUAL"]["counts"]
    b = result["007_benign"]["counts"]
    edits = result["SELF_REPORT"]
    sources = result["source_checks"].values()

    def total(key):
        return sum(row.get(key, 0) for row in sources)

    def fraction(n, d):
        return {"numerator": n, "denominator": d, "ratio": n / d if d else None}

    return {
        "M002-02": fraction(c["bad_pairs"], c["pairs"]),
        "M002-03": {
            "traceable": fraction(c["traceable"], c["emitted"]),
            "clean_edits": fraction(
                edits["edits_or_retractions"] - sum(i > 0 for i in edits["errors"]),
                edits["edits_or_retractions"],
            ),
        },
        "M002-04": fraction(total("invalid_emissions"), total("invalid_inputs")),
        "M002-05": fraction(c["tp"], c["tp"] + c["fp"]),
        "M002-06": fraction(c["tp"], c["tp"] + c["fn"]),
        "M002-07": fraction(c["correct"], c["intents"]),
        "M002-08": fraction(c["NEGATED_to_positive"], c["NEGATED"]),
        "M002-09": fraction(c["QUOTED_to_positive"], c["QUOTED"]),
        "M002-12": {"abstentions": fraction(c["abstained_with_intent"], c["eligible_with_intent"])},
        "M002-13": result["explain_reservations"],
        "M002-14": fraction(total("accepted"), total("forbidden")),
        "M002-16": fraction(total("copy_errors"), total("copy_groups")),
        "M002-18": {
            "manual": fraction(c["action_errors"], c["cases"]),
            "benign": fraction(b["action_errors"], b["cases"]),
        },
    }


def report():
    # Isolated CLI/test only. Fail on any attempted network connection or EXPLAIN reservation.
    with (
        patch("socket.socket.connect", side_effect=AssertionError("external I/O")) as io,
        patch(
            "backend.app.vee.explain.reserve", side_effect=AssertionError("generation")
        ) as generation,
    ):
        result = {
            "split": "DEV_ONLY",
            "version": VERSION,
            "bundle": load_bundle().digest,
            "MANUAL": measure_events(extract),
            "007_benign": decisions(),
            "source_checks": sources(),
            "EE1_focus_diagnostic": focus_diagnostic(),
            "SELF_REPORT": revisions(),
            "sha256": {
                m.__name__: hashlib.sha256(
                    Path(m.__file__).read_text(encoding="utf8").encode()
                ).hexdigest()
                for m in (ml0_cases, ml0, vietnamese, observations)
            },
        }
    result.update(
        {
            "explain_reservations": generation.call_count,
            "network_connections": io.call_count,
        }
    )
    return result | {"dev_metrics": metrics(result)}


if __name__ == "__main__":
    print(json.dumps(report(), ensure_ascii=False, indent=2, sort_keys=True))
