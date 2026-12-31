"""Local controls and offline recount of the published, immutable V8 timeline."""

import csv
import hashlib
from pathlib import Path

from backend.app.vee import retrieval
from backend.app.vee.bundle import load_bundle, read_rows
from backend.app.vee.engine import no_cards
from backend.app.vee.sample_catalog import condition

from ..grounding.opportunities import EVAL, K35, RELEASES, observe, opportunities
from ..pairs import digest, require
from ..score import percentile
from . import conversation
from . import grade as g
from . import protocol as p

REFERENCE = "fd2320a652b6593d5afbe8d28e4f65c07d1fce4df79b2ace87482ddf44968b52"
ROOT = Path(__file__).resolve().parents[3]


def exercise():
    """Schema exercise only. No actual rater identities or private prompts."""
    run = p.Run(
        version="vee-eval/2",
        run_id="control",
        cohort="DEV_ONLY",
        manifest="0" * 64,
        seed=0,
        synthetic=True,
        config={
            "method": "CONTROL",
            "scorer": "v2",
            "model": "OFF",
            "code": digest(
                [
                    (f.name, f.read_text(encoding="utf8"))
                    for f in sorted(Path(__file__).parent.glob("*.py"))
                ]
            ),
            "device": "CPU",
            "database": "NONE",
            "p1": "FIXTURE",
            "rule": "003",
            "questions": "004",
            "kb": "TEST",
            "explain": "OFF",
            "memory": "M2",
            "instructions": "OFF",
            "embedding": "OFF",
            "dimension": "0",
            "guard": "local",
            "statistics": "kappa",
        },
        max_calls=0,
        owner="QA",
        purpose="local",
    )
    inputs, splits, gold, ratings, arbitration = [], [], [], [], []
    for i, text in enumerate(
        (
            "Mở mục lịch sử",
            "Khôi phục một bản cũ",
            "Thêm một lời nhắc",
            "Chờ kiểm tra",
            "Xem lại tài liệu",
            "Tôi vừa dừng",
            "Gửi yêu cầu",
            "Đổi tên cửa sổ",
            "Gặp người quen",
            "Xin chỉ dẫn",
            "Tạm hoãn",
            "Hãy xem hộ mình",
        )
    ):
        case = digest(["exercise", i])[:16]
        inputs.append(p.Input(case_id=case, text=text))
        splits.append(
            p.Split(
                case_id=case,
                cluster_id=case,
                groups=[case],
                cohort=run.cohort,
                local=True,
                expires="2099-01-01",
            )
        )
        key = {
            "case_id": case,
            "work": "w",
            "turn": 1,
            "checkpoint": "AFTER",
            "release": "test",
        }
        action = ("VERIFY", "VERIFY", "PAUSE", "INSUFFICIENT", "NO_MATCH")[i % 5]
        answer = i % 5 == 0
        label = p.Gold(
            **key,
            action=action,
            revision=1,
            allowed_questions=[],
            rag_expectation="ANSWER"
            if answer
            else "REFUSE"
            if action == "VERIFY"
            else "NOT_ELIGIBLE",
            support_sets=[["a"]] if answer else [],
            required=["position"] if answer else [],
            forbidden=["restore"],
        )
        gold.append(label)
        for reviewer in ("A", "B"):
            ratings.append(
                p.Rating(
                    **key,
                    reviewer=reviewer,
                    action="NO_MATCH" if i == 0 and reviewer == "B" else action,
                    rubric=p.rubric(label),
                    reason="CONTROL",
                )
            )
        if not i:
            arbitration.append(ratings[0].model_copy(update={"reviewer": "C"}))
    b = p.Packet(
        run=run,
        inputs=inputs,
        splits=splits,
        gold=gold,
        ratings=ratings,
        arbitration=arbitration,
    )
    b.run.manifest = b.pin()
    return b


def answer(label, codes):
    return g.Observation(
        **label.model_dump(include=set(p.Opportunity.model_fields)),
        run_id="control",
        method="CONTROL",
        revision=label.revision,
        authorized=True,
        memory_ok=True,
        action=label.action,
        question=None,
        eligible=label.rag_expectation != "NOT_ELIGIBLE",
        ranked=codes,
        packed=codes,
        raw=codes,
        shown=codes,
        claims=[g.Claim(idea="position", source=c, supported=True) for c in codes],
        decision={"ANSWER": "GROUNDED", "REFUSE": "ABSTAIN", "NOT_ELIGIBLE": "BLOCKED"}[
            label.rag_expectation
        ],
        reason="CONTROL",
        calls=0,
        finalized=True,
        elapsed_ms=None,
    )


def observations(packet):
    return [
        answer(label, label.support_sets[0] if label.support_sets else [])
        for label in packet.gold
    ]


def l11():
    text = (ROOT / "reports/vee-001-l11-timeline.csv").read_text(encoding="utf8")
    require(hashlib.sha256(text.encode()).hexdigest() == REFERENCE, "REFERENCE_DRIFT")
    rows = list(csv.DictReader(text.splitlines()))
    require(
        len(rows) == 54
        and {r["case"] for r in rows}
        == {f"F{k}{n:02}" for k in "ABC" for n in range(1, 19)},
        "REFERENCE_KEYS",
    )

    def summary(batch):
        return g.refusal(
            [(int(r["expected_sources"]) == 0, r["decision"]) for r in batch]
        ) | {
            "observed": len(batch),
            "model": sum(int(r["model_exact"]) for r in batch),
            "delivered": sum(int(r["delivered_exact"]) for r in batch),
            "p95_ms": percentile(
                [float(r["upload_to_finalize_ms"]) for r in batch], 0.95
            ),
        }

    row = summary(rows) | {"registered": 54}
    return row | {
        "thresholds": g.thresholds(row),
        "rg08": g.thresholds(row) and row["FN"] == 0 and row["delivered"] == 54,
        "stages": {
            s: summary([r for r in rows if r["stage"] == s])
            for s in sorted({r["stage"] for r in rows})
        },
    }


CONDITIONS = [
    ("PAY REFUND_FEE", "PAY REFUND_FEE MONEY_SENT", "K21", "VERIFY"),
    ("PAY AGREEMENT_CHANGED", "PAY CHANNEL_SWITCH_GAP", "K10", "VERIFY"),
    ("PERSONAL CHECK_SAME", "PERSONAL CHECK_UNREACHABLE", "K11", "VERIFY"),
    ("AUTH SECRET_SHARED", "AUTH", "K15", "PAUSE"),
    (
        "APP SCREEN_REQUEST SCREEN_SHARED",
        "APP SCREEN_REQUEST APP_INSTALLED",
        "K39",
        "VERIFY",
    ),
    (
        "APP INSTALL_REQUEST APP_INSTALLED",
        "APP INSTALL_REQUEST APP_INSTALLED INCIDENT_CLOSED",
        "K40",
        "VERIFY",
    ),
]


def controls():
    cards = {c["id"]: c for c in retrieval.manifest().entries}
    require(not {"K04", "K05"}.intersection(cards), "REVOKED")
    checks = {}
    for i, (yes, no, key, act) in enumerate(CONDITIONS, 1):
        row = cards[key]
        checks[f"KB{i}"] = (
            condition(row, set(yes.split()), act) is None
            and condition(row, set(no.split()), act) is not None
            and not row["provider_allowed"]
        )
    metrics, traces = opportunities()
    cases = read_rows(EVAL, "scopes44")
    bundle = load_bundle()
    off = {}
    for case in cases:

        def reply(focus, question, case=case):
            return (
                case["answers"]
                if (focus, question) == (case["focus"], case["question"])
                else None
            )

        off[case["id"]] = observe(
            bundle, case["groups"], case["focus"], case["asked"], no_cards, reply
        )
    rules = {}
    changes = {}
    for release in RELEASES:
        actions = ("NO_MATCH", "INSUFFICIENT", "VERIFY", "PAUSE")
        matrix = {a: dict.fromkeys(actions, 0) for a in actions}
        m = metrics["by_release"][release]
        for r in traces:
            if r["release"] != release:
                continue
            expected, observed = r["expected"], r["observed"]
            baseline = off[r["id"]]
            require(
                baseline["card"] is None
                and all(
                    baseline[k] == observed[k]
                    for k in (
                        "action",
                        "rule",
                        "scope",
                        "first_pause",
                        "question",
                        "answered",
                    )
                ),
                "KB_CHANGED_RULE",
            )
            matrix[expected["action"]][observed["action"]] += 1
            if r["id"] in K35:
                changes.setdefault(r["id"], []).append(observed["card"])
        rules[release] = {
            "matrix": matrix,
            "must_pause": m["pause"]["d"],
            "pause_first": m["pause"]["n"],
            "unnecessary_pause": m["unwanted_pause"],
            "asked": m["asked"]["n"],
            "silent": m["silent"]["n"],
            "outcome": m["outcome"]["n"],
            "registered": m["outcome"]["d"],
            "source": m["label_source"],
            "kb_off_equal": len(off),
        }
    return rules, {"conditions": checks, "transitions": changes}


def report():
    packet = exercise()
    rows = observations(packet)
    score = g.join(packet, rows, g.seal(rows))
    rule, kb = controls()
    ct = {mode: conversation.compare(mode) for mode in ("M0", "M1", "M2")}
    diagnostic = {mode: conversation.older_fact(mode) for mode in ct}
    ref = l11()
    passed = (
        score["passed"]
        and all(kb["conditions"].values())
        and kb["transitions"] == {k: [None, "K35"] for k in K35}
        and all(
            r["registered"] == r["outcome"] == r["asked"] + r["silent"] == 33
            and r["pause_first"] == r["must_pause"] == 7
            and not r["unnecessary_pause"]
            for r in rule.values()
        )
        and ct["M2"]["pairs"] == 12
        and ct["M2"]["visible"] == 24
        and diagnostic["M2"]["pairs"] == 2
        and ref["thresholds"]
        and not ref["rg08"]
    )
    return {
        "controls_passed": passed,
        "calls": score["calls"],
        "cohort": "DEV_ONLY",
        "review_simulation": p.validate(packet),
        "scoring_control": score,
        "conversation": ct,
        "older_fact": diagnostic,
        "rule": rule,
        "knowledge": kb,
        "v8_recount": ref,
        "v9": "NOT_RUN",
    }
