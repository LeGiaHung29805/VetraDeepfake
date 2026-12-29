"""Pin disjoint Vietnamese data, old one-shot receipts, tariffs and potential wires."""

from pathlib import Path
from types import SimpleNamespace

from ..corpus import chunks
from ..latency import extension, plan, report
from ..latency.cases import exercises
from ..latency.runtime import LITE, LITE_VERSION, Call
from ..pairs import (
    ROOT,
    check_groups,
    digest,
    fingerprint,
    read,
    require,
    rights,
    safe_text,
)
from ..provider import EMBED, VERSIONS, embedding, reserve, wire_id
from ..retrieve import document, search_text
from .experiment import RUN, SEED, WAVES, Document, Input, authorize, bundle, project

SOURCE = Path("artifacts/vee-eval007")
HOME = SOURCE / "k2"
K0_RECEIPTS = "a6a1a632ff9999e57b0d43d9856e30cf831a6b747fa82cb53b6fa1fa8c2d7130"
BUDGET = 150_000 - 353
POLICY = {
    "revision": RUN,
    "origin": "ORIGINAL_SYNTHETIC",
    "provider": "gemini",
    "synthetic": True,
    "expires": "2026-12-31T23:59:59+00:00",
    "grants": ["local", "index", "embed", "generate", "display"],
}
INPUT = "2c9e0ebbf0759e7392ac19af4642d976d080c232b17d1187f86978305457eb23"
CATALOG = "c237bf2c27b1347edfe24646654c31dff8d970015440c5353fa926438dbe9b5d"
GOLD = "f28d5e5574524ef84fa8c86eab680248300774c98396adf342527a91cebecd8c"
PREVIOUS = "c78e37c93ffc2f786c0aa4bdb83c0d7081e2f3a6461cb3292c2973aec37624ac"


def permitted(purpose):
    require(
        not (ROOT / "STOP").exists()
        and not (HOME / "STOP").exists()
        and not (SOURCE / "STOP").exists()
        and not (SOURCE / "revoked").exists()
        and not (HOME / "revoked").exists(),
        "DENIED",
    )
    rights(POLICY, purpose)


def data():
    permitted("local")
    cases, docs = read(SOURCE / "inputs.json"), read(SOURCE / "source.json")
    require(digest(cases) == INPUT and digest(docs) == CATALOG, "DATA_CHANGED")
    kb = tuple(
        Document(
            d["topic"],
            d["work"],
            frozenset({d["stage"]}),
            d["aspect"],
            safe_text(d["title"]),
            tuple(safe_text(t) for t in d["lines"]),
            1,
        )
        for d in docs
    )
    waves = [[Input(**row) for row in rows] for rows in cases]
    require(
        len(waves) == WAVES
        and all(len(w) == 24 for w in waves)
        and len({d.key for d in kb}) == len(kb) == 24,
        "BAD_SIZE",
    )
    return kb, waves


def history(items):
    past, info = plan.previous(
        [SimpleNamespace(group=r.group, query=r.probe) for r in items]
    )
    for work, expected in (
        (plan, plan.G4A_RECEIPTS),
        (extension, "e6a8f1d475b5863be29183d17757b65b32862de519cad092eee4fafd5bd26bd1"),
    ):
        receipt = report.receipts(work.HOME, work.RUN)
        require(digest(receipt) == expected, "HISTORY_CHANGED")
        past.update(r["wire"] for r in receipt)
    require(len(past) == 310 and digest(sorted(past)) == PREVIOUS, "HISTORY_CHANGED")
    more = exercises()
    check_groups(
        [
            {"text": r.probe, "split": "dev", "groups": [r.group], "family": r.group}
            for r in items
        ]
        + [
            {"text": r.query, "split": "old", "groups": ["old"], "family": "old"}
            for r in more
        ]
    )
    k0 = report.receipts(SOURCE, RUN)
    require(
        digest(k0) == K0_RECEIPTS and sum(r["paid"] for r in k0) == 353, "K0_CHANGED"
    )
    past.update(r["wire"] for r in k0)
    require(len(past) == 334, "HISTORY_CHANGED")
    return past, info | {
        "more_queries": len(more),
        "wires": len(past),
        "all": digest(sorted(past)),
        "k0": K0_RECEIPTS,
    }


def documents(kb):
    permitted("index")
    require(all(c.permit("embed") for c in kb), "DENIED")
    return [document(t, s) for _, t, s in chunks(kb, "K2")]


def manifest():
    kb, waves = data()
    items = [r for wave in waves for r in wave]
    require(
        len({r.ref for r in items}) == len({fingerprint(r.probe) for r in items}) == 72,
        "DUPLICATE",
    )
    past, prior = history(items)
    allowed = []

    def vector(ref, text):
        body = embedding(text)
        allowed.append([ref, "EMB", wire_id("EMB", body), reserve("EMB", body)])

    for card, text in zip(kb, documents(kb), strict=True):
        vector(card.key, text)
    for i, wave in enumerate(waves, 1):
        for row in wave:
            item = project(row, kb)
            if item.query:
                vector(row.ref, search_text(item.query))
            if item.cards:
                call = Call.prepare(item.case(i), "lite")
                allowed.append([row.ref, "G4a", call.wire, call.hold])
    authorize([a[2] for a in allowed], past)
    require(sum(a[-1] for a in allowed) <= BUDGET, "BUDGET")
    here = Path(__file__).parent
    code = {
        p.as_posix(): digest(p.read_text(encoding="utf8"))
        for path in (here.parent, Path("backend/app/vee"))
        for p in path.rglob("*.py")
        if not p.name.startswith("test_")
    }
    return {
        "run": RUN,
        "cohort": "DEV_ONLY",
        "rights": POLICY,
        "input": INPUT,
        "kb": CATALOG,
        "gold": GOLD,
        "history": prior,
        "bundle": bundle().digest,
        "code": digest(code),
        "budget_micro_usd": BUDGET,
        "seed": SEED,
        "deadline_ms": 3000,
        "models": {EMBED: VERSIONS[EMBED], LITE: LITE_VERSION},
        "usd_per_million": {EMBED: [0.2, 0], LITE: [0.3, 2.5]},
        "arms": ["V2_R0", "V2_R0_RRF3_LITE"],
        "ranking": "R1 K0; R2-R4 K2/Q1/768/RRF60; R5 K0+K2",
        "primary": "paired exact topic sets including abstentions; all-source positives and negatives separate",
        "bootstrap": "source x stage, 5000 paired draws",
        "waves": WAVES,
        "allow": allowed,
    }
