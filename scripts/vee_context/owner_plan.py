"""Compile the allow-list of original, screen-only exercises before any API access."""

import re
from itertools import combinations
from pathlib import Path

from backend.app.vee.api_models import VeeRagOffer
from backend.app.vee.bundle import load_bundle

from . import owner_fields, owner_history
from .corpus import eligible
from .evidence007 import gate, study
from .evidence007.views import Passage, Question
from .latency.report import receipts
from .latency.runtime import LITE, LITE_VERSION, charge, wire_key
from .paired007.experiment import Projection
from .pairs import (
    check_groups,
    digest,
    exact,
    exclusive,
    fingerprint,
    read,
    require,
    safe_text,
)
from .provider import EMBED, embedding, reserve, wire_id
from .retrieve import make_query, search_text

HOME = Path("artifacts/vee-bridge001")
# This directory is an archive, even if someone copies an earlier manifest.
RUN = "owner-screen-01"
INITIAL = HOME / "next"
CONFIRMED = HOME / "confirmation"
VALIDATED = HOME / "validation"
LOCATIONS = HOME / "locations"
COMPACT = HOME / "compact"
STOPPED = HOME / "verified"
PARTIAL = HOME / "measured"
ATTESTED = HOME / "attested"
LIMITED = HOME / "fields"
OUTAGE = HOME / "concise"
PREFLIGHT = HOME / "field-check"
TIMEOUT = HOME / "screen-fields"
INVITER = HOME / "inviter"
TIMELINE = HOME / "timeline"
NEXT = HOME / "lighthouse"
CLOSED_PIN = "e2a17117d3d73cbcfcb663197433020b523c47f9a54f0c8d62f8d133662530b0"
CLOSED_SHA = "0ef058fdd35daf74f7176de18181d6105d9cb29c9acf2dc6b207fa910a91080a"
CATALOG = "72e31e6d79188f79354388a86b20f67c2f2b1b8e85c97356b89d834d354d4ef0"
LABELS = "094cfcc60f38e9b4ff5349fca745d71363f92200b858f921423c80f0793f12e2"
STAGES = {"NOT_STARTED": "before", "PREPARING": "preparing", "DONE": "done"}
LIMITS = {"budget": 40000, "generation": 18, "embedding": 36}
ASPECTS = {"recipient", "indicator", "history", "origin", "selection", "sound"}


class Catalog:
    """This server-owned catalogue contains no labels or case-specific information."""

    def __init__(self, data, *, expected=None):
        self.release = digest(data)
        require(
            self.release == (CATALOG if expected is None else expected), "CATALOG_DRIFT"
        )
        exact(data, {"cards", "interfaces", "questions"})
        self.interfaces = {k: safe_text(v) for k, v in data["interfaces"].items()}
        for c in data["cards"]:
            exact(c, {"topic", "stage", "aspect", "title", "lines"})
            require(
                re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", c["topic"])
                and isinstance(c["lines"], list)
                and len(c["lines"]) == 2
                and len(c["lines"][0]) <= 400
                and len(c["title"]) <= 160,
                "INVALID_CARD",
            )
        for q in data["questions"]:
            exact(q, {"code", "stage", "text"})
        self.cards = tuple(
            Passage(
                c["topic"],
                "screen",
                frozenset({STAGES[c["stage"]]}),
                c["aspect"],
                safe_text(c["title"]),
                tuple(safe_text(s) for s in c["lines"]),
                1,
                grants=frozenset(study.POLICY["grants"]),
                view_id=c["stage"],
            )
            for c in data["cards"]
        )
        self.questions = tuple(
            Question(
                q["code"],
                "screen",
                STAGES[q["stage"]],
                "ok",
                safe_text(q["text"]),
                q["stage"],
            )
            for q in data["questions"]
        )
        require(
            set(self.interfaces) == set(STAGES)
            and len(self.questions)
            == len({q.ref for q in self.questions})
            == len({fingerprint(q.probe) for q in self.questions})
            == 18
            and len(self.cards)
            == len({c.topic for c in self.cards})
            == len({c.key for c in self.cards})
            == 18,
            "SCOPE_DRIFT",
        )
        for stage in STAGES:
            require(len(self.offer(stage).questions) == 6, "INVALID_COUNT")
            require(
                {c.aspect for c in self.cards if c.view_id == stage} == ASPECTS,
                "BAD_FIELDS",
            )

    def offer(self, stage):
        return VeeRagOffer(
            release=self.release,
            stage=stage,
            interface=self.interfaces[stage],
            questions=[
                {"code": q.ref, "text": q.probe}
                for q in self.questions
                if q.view_id == stage
            ],
        )

    def item(self, stage, code):
        # V2 already verified R08 and the live Q11 of the same SCREEN_REQUEST.
        # Never synthesize a new Session here, or import an expected answer.
        matches = [q for q in self.questions if q.view_id == stage and q.ref == code]
        require(len(matches) == 1, "UNREGISTERED")
        q = matches[0]
        pool = eligible(tuple(c for c in self.cards if c.view_id == stage), q.signals)
        require(
            len(pool) == 6
            and all(c.permit("index") and c.permit("display") for c in pool),
            "DENIED",
        )
        query = make_query({"signals": q.signals, "probe": q.probe})["Q1"]
        item = Projection(
            q, "VERIFY", "R08", "", digest([self.release, stage, code]), query, pool, ()
        )
        gate.authorized(item)
        return item


def history_for(catalog):
    """Fail closed on missing history, not just an existing local start marker."""
    require(catalog.release != CATALOG, "CLOSED_COHORT")
    study.permit(HOME, "local")
    closed = read(HOME / "closed.json")
    require(digest(closed) == CLOSED_SHA, "CLOSURE_CHANGED")
    rows = receipts(HOME, RUN)
    require(digest(rows) == closed["receipts"] and len(rows) == 54, "RECEIPTS_CHANGED")
    archive = Catalog(read(HOME / "catalog.json"))
    require(
        not {q.ref for q in archive.questions}.intersection(
            q.ref for q in catalog.questions
        ),
        "REUSED_CODE",
    )
    check_groups(
        [
            {"family": split, "groups": [split], "text": q.probe, "split": split}
            for cohort, split in ((catalog, "dev"), (archive, "old"))
            for q in cohort.questions
        ]
    )
    previous, topics, history = study.old_wires(catalog.questions, tuple(study.COHORTS))
    require(
        not {c.topic for c in catalog.cards}.intersection(
            set(topics) | {c.topic for c in archive.cards}
        ),
        "SOURCE_REUSE",
    )
    require(history["count"] == 5956, "HISTORY_CHANGED")
    previous.update(r["wire"] for r in rows)
    require(len(previous) == 6010, "HISTORY_CHANGED")
    return previous, {
        "count": len(previous),
        "digest": digest(sorted(previous)),
        "previous_texts": history["previous_texts"] + len(archive.questions),
    }


def compile_plan(catalog, gold):
    require(re.fullmatch(r"[0-9a-f]{64}", gold) and gold != LABELS, "LABEL_DRIFT")
    previous, history = owner_history.extend(HOME, catalog, *history_for(catalog))
    allow = {}

    def add_vector(ref, text):
        body = embedding(text)
        allow[ref + "/EMB"] = {wire_id("EMB", body): reserve("EMB", body)}

    for card, text in zip(catalog.cards, study.passages(catalog.cards), strict=True):
        add_vector(card.key, text)
    for q in catalog.questions:
        item = catalog.item(q.view_id, q.ref)
        add_vector(q.ref, search_text(item.query))
        variants = {}
        for pool in combinations(item.pool, gate.TOP_K):
            body = owner_fields.lookup_message(item, study.refs(pool))
            variants[wire_key(LITE, body)] = charge(
                LITE, len(body) + 256, owner_fields.OUTPUT_LIMIT
            )
        require(len(variants) == 6, "BAD_POOL")
        allow[q.ref + "/G3"] = variants
    wires = [wire for group in allow.values() for wire in group]
    require(
        len(wires) == len(set(wires)) == 144 and previous.isdisjoint(wires), "REPLAY"
    )
    upper = sum(max(group.values()) for group in allow.values())
    require(upper <= LIMITS["budget"] and len(allow) == 54, "BAD_LIMIT")
    return {
        "run": "owner-screen-" + catalog.release[:16],
        "catalog": catalog.release,
        "gold": gold,
        "history": history,
        "models": {EMBED: "2", LITE: LITE_VERSION},
        "bundle": load_bundle().digest,
        "implementation": study.implementation(),
        "pipeline": digest(
            {
                str(p.as_posix()): digest(p.read_text(encoding="utf-8"))
                for p in (
                    Path("scripts/vee_owner_loopback.py"),
                    Path("scripts/vee_or24_loopback.py"),
                    Path("backend/app/main.py"),
                    Path("backend/app/analysis/runtime.py"),
                    Path("backend/app/analysis/service.py"),
                    Path("backend/app/jobs/runner.py"),
                    Path("backend/tests/test_analysis_lifecycle.py"),
                    *sorted(Path("backend/app/monitoring").glob("*.py")),
                )
            }
        ),
        "model_policy": study.POLICY,
        "gates": ["SYNTHETIC", "SCREEN_REQUEST", "Q15_YES", "Q11", "R08", "VERIFY"],
        "index": "K2/Q1/768/DENSE5",
        "reading": "SCREEN_LOCATION_V9_READ_ONLY",
        "pricing_tenths_per_million": [2, 3, 25],
        "max_output_tokens": owner_fields.OUTPUT_LIMIT,
        "timeout_ms": 2750,
        "max_ms": 3000,
        "clock": "before_retention_until_finalize_return",
        "percentile": "nearest_rank",
        "sample": "01-voice.mp4",
        "probe": "verify_each_hash_and_decode_reset_metadata_per_window",
        "refusal_precision": 0.95,
        "refusal_recall": 0.9,
        "reserved_max": upper,
        "allow": allow,
        **LIMITS,
    }


def batch_inputs(root):
    require(
        not any(
            (root / k).exists()
            for k in ("started.json", "outbox.sqlite3", "closed.json")
        ),
        "ALREADY_STARTED",
    )
    study.permit(root, "local")
    data = read(root / "catalog.json")
    catalog = Catalog(data, expected=digest(data))
    labels = read(root / "referee/gold.json")
    exact(labels, {q.ref for q in catalog.questions})
    for q in catalog.questions:
        targets = labels[q.ref]
        pool = {c.topic for c in catalog.cards if c.view_id == q.view_id}
        require(
            isinstance(targets, list)
            and len(targets) == len(set(targets)) <= 3
            and set(targets) <= pool,
            "BAD_LABELS",
        )
    return catalog, digest(labels)


def freeze():
    require(not (NEXT / "series.json").exists(), "SERIES_LOCKED")
    catalog, gold = batch_inputs(NEXT)
    plan = compile_plan(catalog, gold)
    exclusive(NEXT / "plan.json", plan)
    print(digest(plan), plan["reserved_max"])


if __name__ == "__main__":
    freeze()
