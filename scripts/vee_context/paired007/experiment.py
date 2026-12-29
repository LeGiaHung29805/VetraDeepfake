"""Fixed V2 inputs, a lab-only KB adapter and a separate retrieval intervention."""

from dataclasses import dataclass, replace
from functools import lru_cache
from types import SimpleNamespace

from backend.app.vee.bundle import load_bundle
from backend.app.vee.engine import Scope
from backend.app.vee.guide_search import Search
from backend.app.vee.session import Session

from ..corpus import STAGE, WORK, Card, eligible
from ..generation import aliases, grounded
from ..grounding.consensus import UNSAFE_FOCUS
from ..latency.cases import Case
from ..pairs import digest, fold, require, safe_text
from ..retrieve import make_query, order, pack, requirements, scores

OPERATIONS = {"pay": "PAY", "screen": "SCREEN_REQUEST", "install": "INSTALL_REQUEST"}
GATES = {"ok", "pause", "empty", "ambiguous", "revoked", "error", "no_card"}
SEED = 7291226
RUN = "seven-rag-01"
WAVES = 3


class Document(Card):
    @property
    def key(self):
        return digest([RUN, self.topic])[:12]

    @property
    def family(self):
        return RUN + "-" + self.topic

    def source(self):
        return replace(super().source(), release=RUN)


@dataclass(frozen=True)
class Input:
    ref: str
    work: str
    stage: str
    state: str
    probe: str

    @property
    def group(self):
        return self.work + "-" + self.stage

    @property
    def signals(self):
        return frozenset((self.work, self.stage))


@dataclass(frozen=True)
class Projection:
    row: Input
    action: str
    rule: str
    lead: str
    policy: str
    query: str
    pool: tuple[Card, ...]
    cards: tuple[Card, ...]

    def case(self, wave):
        require(self.cards and self.action == "VERIFY", "INELIGIBLE")
        return Case(
            self.row.ref,
            wave,
            self.row.probe,
            self.row.work,
            self.row.stage,
            self.cards,
        )

    def answer(self):
        if not self.cards:
            return []
        value = [
            {"refs": [k], "text": c.lines[0]} for k, c in aliases(self.cards).items()
        ]
        grounded(
            {"sentences": value},
            aliases(self.cards),
            [c.topic for c in self.cards],
            (),
            signals=self.row.signals,
        )
        return value

    def display(self, sentences):
        registry = aliases(self.cards)
        return {
            "sentences": [self.lead, *[s["text"] for s in sentences]],
            "claims": [registry[s["refs"][0]].topic for s in sentences],
        }


@lru_cache(maxsize=1)
def bundle():
    return load_bundle()


def project(row, kb, denied=()):
    """Views have no access to labels or telemetry. Only the synthetic KB replaces 005."""
    require(
        row.state in GATES and row.stage in STAGE and row.work in WORK, "BAD_CONTEXT"
    )
    safe_text(row.probe)
    direct = set() if row.state == "empty" else {OPERATIONS[row.work]}
    if row.state == "pause":
        direct.add("PRESS")
    scope = Scope(row.ref, direct=frozenset(direct))
    rules = bundle()
    session = Session.start(rules, [scope])
    final = session.finalize(rules, session.version)
    original = final.result(rules)[0]
    pool = ()
    cards = ()
    text = ""
    if original.action == "VERIFY" and row.state == "ok":
        pool = eligible(kb, row.signals, denied)
        if pool:
            text = make_query({"signals": row.signals, "probe": row.probe})["Q1"]
            needs = requirements(row.probe, pool)
            if needs and not UNSAFE_FOCUS.search(fold(row.probe)):
                cards = pack(pool, needs)
    # The selector is scoped to one pinned synthetic view. No retrieval score can change Rule.
    ids = tuple(c.key for c in cards)

    def selector(current, action):
        require(current == scope and action == original.action, "SCOPE_CHANGED")
        return ids

    hit = final.result(rules, select_cards=selector)[0]
    require(
        hit.action == original.action
        and hit.rule == original.rule
        and hit.card_ids == ids,
        "DECISION_DRIFT",
    )
    policy = digest(
        [
            RUN,
            rules.digest,
            row.ref,
            sorted(scope.direct),
            row.work,
            row.stage,
            row.state,
            "P1_ABSENT",
            hit.action,
            hit.rule,
            hit.template,
            hit.text,
            sorted(denied),
            [c.key for c in pool],
            ids,
        ]
    )
    return Projection(row, hit.action, hit.rule, hit.text, policy, text, pool, cards)


def rankings(item, vectors):
    raw = scores(item.pool, "K2", item.query, vectors)
    catalog = SimpleNamespace(
        cards={
            c.key: {"title": c.title, "aliases": [], "steps": [c.context, *c.sections]}
            for c in item.pool
        },
        available=lambda key, denied: (
            key not in denied and any(c.key == key for c in item.pool)
        ),
    )
    search = Search(catalog)
    raw["R1"] = search.local(item.query)
    if "R3" in raw:
        raw["R5"] = search.hybrid(item.query, raw["R3"])
    cards = {c.key: c for c in item.pool}
    priority = {k: c.priority for k, c in cards.items()}
    return {
        m: [cards[k].topic for k in order(s, priority)] for m, s in raw.items()
    }, raw


def retrieved(item, ranked):
    # This is only candidate recall. RRF never overrides the pinned local set.
    return bool(item.cards) and {c.topic for c in item.cards} <= set(ranked[:3])


def authorize(wires, old):
    require(len(set(wires)) == len(wires) and set(wires).isdisjoint(old), "REPLAY")
