"""Compile the allow-list of original, screen-only exercises before any API access."""

from itertools import combinations
from pathlib import Path

from backend.app.vee.api_models import VeeRagOffer
from backend.app.vee.bundle import load_bundle

from .corpus import eligible
from .evidence007 import gate, study
from .evidence007.views import Passage, Question
from .latency.runtime import LITE, LITE_VERSION, charge, wire_key
from .paired007.experiment import Projection
from .pairs import digest, exclusive, fingerprint, read, require, safe_text
from .provider import EMBED, embedding, reserve, wire_id
from .retrieve import make_query, search_text

HOME = Path("artifacts/vee-bridge001")
RUN = "owner-screen-01"
CATALOG = "72e31e6d79188f79354388a86b20f67c2f2b1b8e85c97356b89d834d354d4ef0"
LABELS = "094cfcc60f38e9b4ff5349fca745d71363f92200b858f921423c80f0793f12e2"
STAGES = {"NOT_STARTED": "before", "PREPARING": "preparing", "DONE": "done"}
LIMITS = {"budget": 40000, "generation": 18, "embedding": 36}
ASPECTS = {"recipient", "indicator", "history", "origin", "selection", "sound"}


class Catalog:
    """This server-owned catalogue contains no labels or case-specific information."""

    def __init__(self, data):
        require(digest(data) == CATALOG, "CATALOG_DRIFT")
        self.interfaces = data["interfaces"]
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
            and len(self.cards) == len({c.topic for c in self.cards}) == 18,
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
            release=CATALOG,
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
            q, "VERIFY", "R08", "", digest([CATALOG, stage, code]), query, pool, ()
        )
        gate.authorized(item)
        return item


def compile_plan(catalog):
    previous, topics, history = study.old_wires(catalog.questions, tuple(study.COHORTS))
    require(not {c.topic for c in catalog.cards}.intersection(topics), "SOURCE_REUSE")
    require(history["count"] == 5956, "HISTORY_CHANGED")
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
            body = study.message(item, study.refs(pool))
            variants[wire_key(LITE, body)] = charge(LITE, len(body) + 256, 64)
        require(len(variants) == 6, "BAD_POOL")
        allow[q.ref + "/G3"] = variants
    wires = [wire for group in allow.values() for wire in group]
    require(
        len(wires) == len(set(wires)) == 144 and previous.isdisjoint(wires), "REPLAY"
    )
    upper = sum(max(group.values()) for group in allow.values())
    require(upper <= LIMITS["budget"] and len(allow) == 54, "BAD_LIMIT")
    return {
        "run": RUN,
        "seed": 29122638,
        "catalog": CATALOG,
        "gold": LABELS,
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
                    *sorted(Path("backend/app/monitoring").glob("*.py")),
                )
            }
        ),
        "model_policy": study.POLICY,
        "gates": ["SYNTHETIC", "SCREEN_REQUEST", "Q15_YES", "Q11", "R08", "VERIFY"],
        "index": "K2/Q1/768/DENSE5",
        "pricing_tenths_per_million": [2, 3, 25],
        "timeout_ms": 2750,
        "max_ms": 3000,
        "refusal_precision": 0.95,
        "refusal_recall": 0.9,
        "reserved_max": upper,
        "allow": allow,
        **LIMITS,
    }


def freeze():
    require(
        not any(
            (HOME / k).exists()
            for k in ("started.json", "outbox.sqlite3", "closed.json")
        ),
        "ALREADY_STARTED",
    )
    require(digest(read(HOME / "referee/gold.json")) == LABELS, "LABEL_DRIFT")
    plan = compile_plan(Catalog(read(HOME / "catalog.json")))
    exclusive(HOME / "plan.json", plan)
    print(digest(plan), plan["reserved_max"])


if __name__ == "__main__":
    freeze()
