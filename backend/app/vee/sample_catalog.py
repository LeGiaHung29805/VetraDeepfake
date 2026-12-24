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


@dataclass(frozen=True)
class SampleKB:
    release: str
    digest: str
    cards: tuple
    withdrawn: frozenset
    references: Mapping[str, Mapping[str, str]]

    def select(self, scope, action, revoked=frozenset(), *, observation=None):
        facts = scope.guidance_signals
        matches = [
            row
            for row in self.cards
            if action in row["actions"]
            and set(row["requires"]) <= facts
            and not facts.intersection(row["blocks"])
            and (row["id"] not in INSTALL_CARDS or "INSTALL_REQUEST" in facts)
            and (row["id"] != "K08" or "EXPECTED_RECIPIENT_DIFF" in facts)
        ]
        usable = []
        for row in matches:
            blocked = row["id"] in self.withdrawn or ("CARD", row["id"]) in revoked
            if blocked or any(("SOURCE", src) in revoked for src in row["sources"]):
                if observation is not None:
                    observation.excluded = True
                    observation.lookup = (
                        "REVOKED",
                        "CARD_BLOCKED" if blocked else "SOURCE_BLOCKED",
                    )
            else:
                usable.append(row)
        matches = usable
        ids = {row["id"] for row in matches}
        redundant = {
            generic for specific, generic in (("K23", "K01"), ("K34", "K16")) if specific in ids
        }
        if observation is not None:
            observation.specific = bool(ids & redundant)
        matches = tuple(row for row in matches if row["id"] not in redundant)
        if tuple(row["id"] for row in matches[:2]) in PAIRS:
            return matches[:2]
        return matches[:1]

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
