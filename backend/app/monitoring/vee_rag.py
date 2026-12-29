"""Redacted measurements for the opt-in V2 lookup. No model code on the read path."""

from collections import Counter, defaultdict
from datetime import UTC, datetime
from threading import Lock
from time import perf_counter
from uuid import uuid4

from ..vee.step_context import Batch
from . import vee_steps
from .metrics import distribution


class Trail:
    """Each observation is consumed once. A late receipt can follow a timeout."""

    def __init__(self, db, request_id, version, mode, progress, revision):
        self.db = db
        self.request_id = request_id
        self.version = version
        self.revision = revision
        self.fixed = {"turn": uuid4(), "mode": mode, "progress": progress}
        self.lock = Lock()
        self.pending = []
        self.active = vee_steps.enabled()

    def record(self, phase, reason, status="OK", *, start=None, **fields):
        if not self.active:
            return
        with self.lock:
            self.pending.append(
                {
                    "kind": "KNOWLEDGE",
                    "reason": reason,
                    "status": status,
                    "at": datetime.now(UTC),
                    "duration_ms": None
                    if start is None
                    else round((perf_counter() - start) * 1000),
                    "context": {"purpose": "RAG", "rag": dict(self.fixed, phase=phase, **fields)},
                }
            )

    def flush(self):
        with self.lock:
            steps, self.pending = self.pending, []
        if steps:
            vee_steps.persist(
                self.db, self.request_id, self.version, Batch(steps=steps, revision=self.revision)
            )


def summarize(steps):
    """Count submitted requests and receipts independently, including late usage."""
    cases, calls, billed, reserved, tests = set(), set(), {}, set(), set()
    decisions = {}
    rejected, evidence = {}, {}
    durations = defaultdict(dict)
    for step in steps:
        item = step.context.get("rag")
        if not item or step.kind != "KNOWLEDGE" or step.context.get("purpose") != "RAG":
            continue
        turn = (step.request_id, item["turn"])
        phase = item["phase"]
        key = (*turn, phase)
        code = step.reason
        cases.add(step.request_id)
        if code == "RESERVED":
            reserved.add(key)
        elif code == "DISPATCHED":
            (calls if item["mode"] == "GEMINI" else tests).add(key)
        elif phase == "GATE" and step.status != "OK":
            rejected[turn] = code
        elif phase == "EVIDENCE":
            evidence[turn] = code
        elif phase == "RESPONSE":
            decisions[turn] = (code, item.get("sources") or 0)
        if item.get("input_tokens") is not None:
            billed[key] = item
        # A reservation is not a measured request. An actual send without
        # its final observation counts as missing until the receipt arrives.
        if code == "DISPATCHED":
            durations[phase].setdefault(turn, None)
        elif code != "RESERVED" and phase != "GATE":
            if step.duration_ms is None:
                durations[phase].setdefault(turn, None)
            else:
                durations[phase][turn] = step.duration_ms
    reasons = Counter(reason for reason, _ in decisions.values())
    refusals = Counter(
        evidence.get(turn, "NOT_MEASURED")
        for turn, (reason, _) in decisions.items()
        if reason == "RAG_ABSTAIN"
    )
    usage = [billed[k] for k in calls & billed.keys()]
    return {
        "cases": len(cases),
        "attempts": len(decisions),
        "grounded": reasons["RAG_RETURNED"],
        "abstained": reasons["RAG_ABSTAIN"],
        "fallback": len(decisions) - reasons["RAG_RETURNED"] - reasons["RAG_ABSTAIN"],
        "blocked": len(rejected),
        "citations": sum(n for _, n in decisions.values()),
        "provider_calls": len(calls),
        "reserved": len(reserved),
        "embed_calls": sum(k[-1] == "EMBED" for k in calls),
        "select_calls": sum(k[-1] == "SELECT" for k in calls),
        "test_calls": len(tests),
        "unmetered": len(calls - billed.keys()),
        **{
            k: sum(r[k] for r in usage)
            for k in ("input_tokens", "output_tokens", "tenths_micro_usd")
        },
        "latency": {
            name: distribution(durations[name].values())
            for name in ("EMBED", "DENSE", "SELECT", "EVIDENCE", "RESPONSE")
        },
        "reasons": dict(reasons),
        "abstention_reasons": dict(refusals),
        "blocked_reasons": dict(Counter(rejected.values())),
    }
