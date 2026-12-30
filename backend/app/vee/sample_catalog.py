"""Versioned synthetic card catalog and selection shared by HTTP and offline replay."""

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from functools import lru_cache

from .bundle import freeze, read_rows

MODULE = "005-agent-knowledge-base"
CURRENT = "TEST_R8"
SUPPORTED = ("TEST_R7", CURRENT)
PAIRS = {("K06", "K24"), ("K15", "K24"), ("K25", "K26")}
INSTALL_CARDS = {"K07", "K19", "K20", "K40"}
_PROGRESS = {"SCREEN_SHARED", "SECRET_SHARED", "APP_INSTALLED", "MONEY_SENT"}


def condition(row, facts, action):
    """Return the first unmet condition, or None when this card applies."""
    if action not in row["actions"]:
        return "ACTION"
    if row["id"] in INSTALL_CARDS and "INSTALL_REQUEST" not in facts:
        return "OPERATION"
    if row["id"] == "K08" and "EXPECTED_RECIPIENT_DIFF" not in facts:
        return "OPERATION"
    if missing := set(row["requires"]) - facts:
        return "PROGRESS" if missing <= _PROGRESS else "MISSING"
    if denied := facts.intersection(row["blocks"]):
        return "PROGRESS" if denied <= _PROGRESS else "EXCLUDED"
    return None


def block_key(row, revoked, withdrawn):
    card = ("CARD", row["id"])
    if row["id"] in withdrawn or card in revoked:
        return card
    return next((("SOURCE", s) for s in row["sources"] if ("SOURCE", s) in revoked), None)


def rank(usable):
    """Rows are already in immutable priority order."""
    ids = {row["id"] for row in usable}
    redundant = {
        generic for specific, generic in (("K23", "K01"), ("K34", "K16")) if specific in ids
    }
    matches = tuple(row for row in usable if row["id"] not in redundant)
    n = 2 if tuple(row["id"] for row in matches[:2]) in PAIRS else 1
    return matches[:n], bool(ids & redundant)


@dataclass(frozen=True)
class SampleKB:
    release: str
    digest: str
    cards: tuple
    withdrawn: frozenset
    references: Mapping[str, Mapping[str, str]]

    def select(self, scope, action, revoked=frozenset(), *, observation=None):
        facts = scope.guidance_signals
        usable = []
        for row in self.cards:
            if condition(row, facts, action):
                continue
            blocked = block_key(row, revoked, self.withdrawn)
            if blocked:
                if observation is not None:
                    observation.excluded = True
                    observation.lookup = ("REVOKED", blocked[0] + "_BLOCKED")
            else:
                usable.append(row)
        selected, specific = rank(usable)
        if observation is not None:
            observation.specific = specific
        return selected

    def knows(self, kind, target):
        if kind == "CARD":
            return target in self.withdrawn or any(row["id"] == target for row in self.cards)
        if kind == "SOURCE":
            return target in self.references
        return kind == "RELEASE" and target in SUPPORTED


@lru_cache(maxsize=2)
def load_sample_kb(release_id):
    if release_id not in SUPPORTED:
        raise ValueError("Only simulated releases are supported")
    release = next((row for row in read_rows(MODULE, "release") if row["id"] == release_id), None)
    cards = read_rows(MODULE, "cards")
    reviews = read_rows(MODULE, "review_register")
    sources = read_rows(MODULE, "sources")
    if not release or release["simulation"] is not True or release["provider_allowed"] is not False:
        raise ValueError("Expected a simulation-only release")
    by_id = {row["id"]: row for row in cards}
    by_card = {row["card"]: row for row in reviews}
    by_source = {row["id"]: row for row in sources}
    if (
        len(by_id) != 40
        or len(by_id) != len(cards)
        or set(by_card) != set(by_id)
        or len(by_card) != len(reviews)
        or len(by_source) != len(sources)
    ):
        raise ValueError("Invalid review register")
    for key, card in by_id.items():
        review = by_card[key]
        if (
            card["state"] != "DRAFT"
            or card["provider_allowed"] is not False
            or review["review_state"] not in {"PENDING", "WITHDRAWN"}
            or any(
                review[field] is not False
                for field in ("display_rights", "provider_rights", "publish")
            )
            or review["card_version"] != card["version"]
            or set(review["source_ids"]) != set(card["sources"])
            or not set(card["sources"]) <= by_source.keys()
        ):
            raise ValueError("Invalid simulation rights or version")
    if any(
        row["rights"] != "REFERENCE_ONLY"
        or row["approved"] is not False
        or row["provider_allowed"] is not False
        for row in sources
    ):
        raise ValueError("Unexpected source rights")
    active = set(release["active"])
    withdrawn = frozenset(release["withdrawn"]) | {
        key for key, row in by_card.items() if row["review_state"] == "WITHDRAWN"
    }
    if not (active | withdrawn) <= by_id.keys():
        raise ValueError("Unknown card in sample release")
    digest = hashlib.sha256(
        json.dumps([release, cards, reviews, sources], sort_keys=True).encode()
    ).hexdigest()
    return SampleKB(
        release_id,
        digest,
        freeze(
            sorted(
                (by_id[key] for key in active),
                key=lambda row: (row["priority"], row["id"]),
            )
        ),
        withdrawn,
        freeze(
            {
                key: {field: row[field] for field in ("id", "publisher", "title", "url")}
                for key, row in by_source.items()
            }
        ),
    )
