"""D08. Exhaustive retrieval from pinned TEST_R8 fixtures only.

A Reader lives for one owner-authorized transaction. The immutable catalog may
outlive it. Rights, query scope, and the decision to reuse a receipt may not.
"""

import hashlib
import json
import unicodedata
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime
from functools import cached_property, lru_cache
from time import perf_counter_ns
from types import MappingProxyType

from sqlalchemy.exc import SQLAlchemyError

from ..storage.transactions import now
from . import sample_knowledge
from .bundle import freeze, read_rows
from .sample_catalog import CURRENT, MODULE, block_key, condition, rank
from .step_context import current

# Pin of 5 approved synthetic fixture files, normalized and sorted
# by id. Pinning never loads the KB on a latency-sensitive PAUSE path.
_MANIFEST = "fba36fa74b54563788923b6da2ffacab17d1f3435d29136afab485a95d1d41d0"
_OMIT = MappingProxyType(
    {
        CURRENT: (),
        "PAY_MISS_V1": ("K10", "K11"),
        "INSTALL_MISS_V1": ("K07",),
        "SCREEN_MISS_V1": ("K35",),
        "RECOVERY_MISS_V1": (),
        "QR_MISS_V1": (),  # STORE still needs K18, REMOTE has no eligible card.
        "FAMILY_MISS_V1": ("K17", "K22"),  # Contract only: Q16 gate must stay closed.
    }
)


def _digest(value):
    text = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(unicodedata.normalize("NFC", text).encode()).hexdigest()


def pin(profile=CURRENT):
    if profile not in _OMIT:
        raise ValueError("Unknown simulated catalog")
    return _digest(["D08_V1", "TEST", "vi", _MANIFEST, profile, _OMIT[profile]])


_PROFILES = {pin(name): name for name in _OMIT}


@dataclass(frozen=True)
class ReleaseProof:
    digest: str
    lineage: tuple
    entries: tuple
    references: Mapping
    withdrawn: frozenset


@lru_cache(maxsize=1)
def manifest():
    # The DRAFT_ONLY inputs are not publication rights. No real source bytes
    # or excerpts leave the reviewed fixture files.
    package = [
        sorted(read_rows(MODULE, key), key=lambda row: row["id"])
        for key in ("release", "cards", "review_register", "sources", "claims")
    ]
    digest = _digest(package)
    if digest != _MANIFEST:
        raise ValueError("Unreviewed sample release")
    releases, cards, reviews, sources, claims = package
    release = next(row for row in releases if row["id"] == CURRENT)
    by_source = {s["id"]: s for s in sources}
    by_card = {r["card"]: r for r in reviews}
    lineage = []
    for claim in claims:
        review = by_card[claim["card"]]
        if {r["family"] for r in claim["references"]} != set(review["families"]):
            raise ValueError("Inconsistent sample source families")
        for item in claim["references"]:
            source = by_source[item["source"]]
            lineage.append(
                (
                    claim["id"],
                    claim["version"],
                    source["id"],
                    item["family"],
                    source["checked_on"],
                    source["locator"],
                    _digest(source),
                    source["rights"],
                    review["review_state"],
                    review["expires_at"],
                )
            )
    ordered = sorted(
        (row for row in cards if row["id"] in release["active"]),
        key=lambda row: (row["priority"], row["id"]),
    )
    return ReleaseProof(
        digest,
        tuple(lineage),
        freeze(ordered),
        freeze({s["id"]: {k: s[k] for k in ("id", "publisher", "title", "url")} for s in sources}),
        frozenset(release["withdrawn"]),
    )


def _blocked(key, restrictions):
    # Three reasons accepted by the existing publisher's fixture-only command.
    status = {"INCORRECT_CONTENT": "QUARANTINE", "EXPIRED": "EXPIRED"}.get(
        restrictions.get(key), "REVOKED"
    )
    return status, key[0] + "_BLOCKED"


@dataclass(frozen=True)
class Source:
    release: str
    item: str
    claim: str
    revision: str
    locator: str
    digest: str
    family: str
    grants: frozenset[str]
    until: datetime | None


@dataclass(frozen=True)
class Support:
    """Ephemeral evidence only. Never persisted in an operator or provider payload."""

    kind: str
    claim: str
    facts: tuple[str, ...]
    sources: tuple[Source, ...]
    verdict: str
    errors: tuple[str, ...]
    scope: str


def evaluate_support(
    *,
    kind,
    claim,
    facts,
    active,
    scope,
    current,
    sources=(),
    purpose="local",
    stamp=None,
    forbidden=(),
    required_families=1,
):
    """Check both the occurrence and every cited source. No partial sentence acceptance."""
    stamp = stamp or now()
    errors = []
    if kind not in {"CASE", "TECHNICAL", "RULE", "KNOWLEDGE", "LIMIT"} or not claim:
        errors.append("UNVERIFIABLE")
    if not scope or current != scope or not set(facts) <= set(active):
        errors.append("STALE")
    if set(facts).intersection(forbidden):
        errors.append("CONTRADICTED")
    if not facts or len(set(facts)) != len(facts) or not all(facts):
        errors.append("MISSING")
    if kind == "KNOWLEDGE":
        if (
            not sources
            or required_families < 1
            or min(len({s.family for s in sources}), len({s.digest for s in sources}))
            < required_families
        ):
            errors.append("MISSING")
        if len({(s.release, s.item, s.revision, s.locator, s.digest) for s in sources}) != len(
            sources
        ) or len({s.digest for s in sources}) != len({(s.digest, s.family) for s in sources}):
            # Identical copied evidence cannot be attributed to distinct families.
            errors.append("UNVERIFIABLE")
    elif sources:
        errors.append("UNVERIFIABLE")
    for source in sources:
        if (
            purpose not in source.grants
            or (source.until is None and purpose != "fixture")
            or (source.until is not None and (source.until.tzinfo is None or source.until <= stamp))
        ):
            errors.append("DENIED")
        if (
            source.claim != claim
            or not all(
                (source.release, source.item, source.revision, source.family, source.locator)
            )
            or len(source.digest) != 64
            or any(c not in "0123456789abcdef" for c in source.digest)
        ):
            errors.append("UNVERIFIABLE")
    return Support(
        kind,
        claim,
        tuple(facts),
        tuple(sources),
        errors[0] if errors else "SUPPORTED",
        tuple(dict.fromkeys(errors)),
        scope,
    )


@lru_cache(maxsize=1)
def _fixture_sources():
    mapping = {}
    for claim, ver, ref, family, checked, locator, sha, _, status, until in manifest().lineage:
        card = claim.removeprefix("CLAIM_")
        # A non-public fixture may be rendered only in the already authorized test UI.
        grants = frozenset({"fixture"}) if status == "PENDING" else frozenset()
        item = Source(
            CURRENT,
            card,
            claim,
            str(ver) + "/" + str(checked),
            locator,
            sha,
            family,
            grants,
            datetime.fromisoformat(until) if until else None,
        )
        mapping[(card, ref)] = item
    return MappingProxyType(mapping)


@dataclass(frozen=True)
class LookupProof:
    status: str
    reason: str
    scope: str | None = None
    audit: dict | None = None
    cards: tuple = ()
    checked_at: datetime | None = None
    reused: bool = False

    @property
    def complete(self):
        a = self.audit
        if not a or not isinstance(a.get("reasons"), dict):
            return False
        counts = a["reasons"]
        return bool(
            self.scope
            and self.checked_at
            and a.get("finished") is True
            and a.get("same_keys") is True
            and a.get("duplicates") == 0
            and type(a.get("blocked")) is bool
            and all(type(n) is int and n >= 0 for n in counts.values())
            and a.get("expected") == a.get("examined") == sum(counts.values())
            and counts.get("SELECTED") == len(self.cards)
        )

    @property
    def no_card(self):
        return bool(
            self.status == "MISS"
            and self.reason == "NO_CARD"
            and self.complete
            and not self.cards
            and not self.audit["blocked"]
            and self.audit["reasons"].get("LOWER_PRIORITY") == 0
        )

    def snapshot(self):
        if not self.complete or self.status not in ("MATCH", "MISS", "HINT"):
            return None
        data = {
            "scope": self.scope,
            "status": self.status,
            "reason": self.reason,
            "ids": [c["id"] for c in self.cards],
            "audit": self.audit,
            "checked_at": self.checked_at.isoformat(),
        }
        return {**data, "digest": _digest(data)}


def _restore(previous, key, by_id, stamp):
    if not isinstance(previous, dict) or previous.get("scope") != key:
        return None
    data = previous.copy()
    if data.pop("digest", None) != _digest(data):
        return None
    # A legacy/malformed receipt is never a sufficient basis for NO_CARD.
    if not isinstance(data.get("audit"), dict) or not isinstance(data.get("ids"), list):
        return None
    if any(not isinstance(code, str) or code not in by_id for code in data["ids"]):
        return None
    proof = LookupProof(
        data.get("status"),
        data.get("reason"),
        key,
        data["audit"],
        tuple(by_id[code] for code in data["ids"]),
        stamp,
        True,
    )
    if not proof.complete or proof.audit["expected"] != len(by_id):
        return None
    if proof.cards and proof.status == "MATCH":
        return proof
    if not proof.cards and (
        proof.no_card
        or (proof.status, proof.reason) in (("MISS", "NEEDS_EVIDENCE"), ("HINT", "QUESTION_ONLY"))
    ):
        return proof
    return None


def _scope_rights(scope, action, restrictions):
    if not restrictions:
        return []
    # Check revocation metadata on every read. An unrelated withdrawal does
    # not invalidate this action's reasoning or consume a second lookup.
    facts = scope.guidance_signals
    relevant = {
        key
        for row in manifest().entries
        if (key := block_key(row, restrictions, ())) and not condition(row, facts, action)
    }
    return sorted((key, restrictions[key]) for key in relevant)


def _outcome(scope, action, rule, cards, blocked, specific):
    if cards:
        return "MATCH", (
            "ALLOWED_PAIR"
            if len(cards) == 2
            else "SPECIFIC_OVER_GENERIC"
            if specific
            else "PRIMARY_ELIGIBLE"
        )
    if blocked:
        return blocked
    if "CONFLICT" in scope.signals or scope.quoted:
        return "MISS", "NEEDS_EVIDENCE"
    if rule == "R11" and "UNVERIFIED_ORIGIN" in scope.signals and "CONTACT" not in scope.known:
        return "HINT", "QUESTION_ONLY"
    if (
        action != "VERIFY"
        or rule not in {"R06", "R07", "R08"}
        or not (scope.signals & {"PAY", "FIRST", "APP"})
    ):
        return "MISS", "NEEDS_EVIDENCE"
    return "MISS", "NO_CARD"


def _scan(scope, action, rule, key, stamp, kb, omitted, restrictions):
    # Both hypothetical choices and real lookup use the same condition and
    # priority rules. Count each examined candidate once, even when suppressed.
    facts = scope.guidance_signals
    blocked = None
    reasons = Counter()
    usable = []
    for row in kb.cards:
        unmet = condition(row, facts, action)
        if unmet:
            reasons[unmet] += 1
        elif target := block_key(row, restrictions, kb.withdrawn):
            restriction = _blocked(target, restrictions)
            status = restriction[0]
            blocked = blocked or restriction
            reasons[status] += 1
        else:
            usable.append(row)
    # A deliberately missing fixture card cannot mask a withdrawal of the
    # same underlying evidence. K35 and K39 still share sources.
    if not blocked:
        for row in omitted:
            if condition(row, facts, action) is None and (
                target := block_key(row, restrictions, kb.withdrawn)
            ):
                blocked = _blocked(target, restrictions)
                break
    cards, specific = rank(usable)
    reasons["SELECTED"] = len(cards)
    reasons["LOWER_PRIORITY"] = len(usable) - len(cards)
    status, reason = _outcome(scope, action, rule, cards, blocked, specific)
    audit = {
        "expected": len(manifest().entries) - len(omitted),
        "examined": len(kb.cards),
        "duplicates": 0,
        "finished": True,
        "same_keys": True,  # Exact tuple equality before filtering in Reader._catalog.
        "reasons": dict(reasons),
        "blocked": bool(blocked),
    }
    return LookupProof(status, reason, key, audit, cards, stamp)


class Reader:
    def __init__(self, c, case, enabled, pin):
        self.c, self.case, self.enabled, self.pin = c, case, enabled, pin
        self.checked_at = None
        self.restrictions = {}
        self.omitted = ()
        self.failure = None
        self._last = None
        self.lookup_ms = None

    @cached_property
    def _catalog(self):
        if not self.enabled:
            self.failure = LookupProof("UNAVAILABLE", "DISABLED")
            return None
        if not isinstance(self.pin, str) or self.pin not in _PROFILES:
            self.failure = LookupProof("UNAVAILABLE", "PIN_MISMATCH" if self.pin else "PIN_MISSING")
            return None
        try:
            with self.c.begin_nested():
                if not sample_knowledge.allowed(self.c, self.case, self.enabled):
                    self.failure = LookupProof("UNAVAILABLE", "RIGHTS_DENIED")
                    return None
                kb = sample_knowledge.load_sample_kb(CURRENT)
                expected = manifest()
                if (
                    kb.release != CURRENT
                    or kb.digest != sample_knowledge.SAMPLE_DIGEST
                    or kb.references != expected.references
                    or kb.withdrawn != expected.withdrawn
                    or kb.cards != expected.entries
                ):
                    expected_keys = {(r["id"], r["version"]) for r in expected.entries}
                    actual = [(r["id"], r["version"]) for r in kb.cards]
                    audit = {
                        "expected": len(expected_keys),
                        "examined": len(set(actual)),
                        "missing": len(expected_keys - set(actual)),
                        "duplicates": len(actual) - len(set(actual)),
                        "same_keys": expected_keys == set(actual),
                        "finished": False,
                    }
                    self.failure = LookupProof("ERROR", "VALIDATION_FAILED", audit=audit)
                    return None
                self.restrictions = sample_knowledge.restrictions(self.c, self.case.org_id, kb)
                self.checked_at = now()
                release = ("RELEASE", kb.release)
                if release in self.restrictions:
                    self.failure = LookupProof(*_blocked(release, self.restrictions))
                    return None
                omit = _OMIT[_PROFILES[self.pin]]
                self.omitted = tuple(row for row in kb.cards if row["id"] in omit)
                return replace(kb, cards=tuple(row for row in kb.cards if row["id"] not in omit))
        except (SQLAlchemyError, OSError):
            self.failure = LookupProof("ERROR", "READ_FAILED")
        except (ValueError, KeyError, TypeError, StopIteration):
            self.failure = LookupProof("ERROR", "VALIDATION_FAILED")
        return None

    def __call__(self):
        return self._catalog, frozenset(self.restrictions)

    def lookup(self, scope, action, rule, previous=None, *, revision=None):
        started = perf_counter_ns()
        kb = self._catalog
        if kb is None:
            proof = self.failure
        else:
            key = _digest(
                [
                    str(self.case.org_id),
                    str(self.case.request_id),
                    self.pin,
                    action,
                    rule,
                    scope.action_ref,
                    sorted(scope.direct),
                    sorted(scope.negated),
                    sorted(scope.confirmed),
                    sorted(scope.denied),
                    sorted(scope.flags),
                    sorted(scope.contexts),
                    scope.quoted,
                    scope.same_payment,
                    revision,
                    _scope_rights(scope, action, self.restrictions),
                ]
            )
            proof = _restore(previous, key, {r["id"]: r for r in kb.cards}, self.checked_at)
            if proof is None:
                proof = _scan(
                    scope, action, rule, key, self.checked_at, kb, self.omitted, self.restrictions
                )
        if batch := current.get():
            batch.lookup = (proof.status, proof.reason)
            batch.specific = proof.reason == "SPECIFIC_OVER_GENERIC"
            batch.excluded = bool(proof.audit and proof.audit.get("blocked"))
        self.lookup_ms = (perf_counter_ns() - started) // 1_000_000
        self._last = proof
        self._basis = (scope.guidance_signals, action)
        return proof

    def support(self, proof, *, purpose="fixture"):
        if (
            not proof
            or proof is not self._last
            or not proof.complete
            or proof.status != "MATCH"
            or proof.checked_at != self.checked_at
            or not proof.cards
        ):
            return ()
        kb = self._catalog
        if not kb:
            return ()
        try:
            with self.c.begin_nested():
                if not sample_knowledge.allowed(self.c, self.case, self.enabled):
                    return ()
                blocked = sample_knowledge.restrictions(self.c, self.case.org_id, kb)
            if ("RELEASE", kb.release) in blocked:
                return ()
            flags, action = self._basis
            lineage = _fixture_sources()
            records = []
            for card in proof.cards:
                if condition(card, flags, action) or block_key(card, blocked, kb.withdrawn):
                    return ()
                refs = tuple(lineage[(card["id"], sid)] for sid in card["sources"])
                records.append(
                    evaluate_support(
                        kind="KNOWLEDGE",
                        claim="CLAIM_" + card["id"],
                        scope=proof.scope,
                        current=self._last.scope,
                        facts=tuple(card["requires"]),
                        active=flags,
                        forbidden=card["blocks"],
                        sources=refs,
                        purpose=purpose,
                    )
                )
            return tuple(records)
        except (SQLAlchemyError, OSError, ValueError, KeyError, TypeError):
            return ()

    def render(self, proof):
        if not proof or proof is not self._last or proof.status != "MATCH" or not proof.complete:
            return None
        kb = self._catalog
        bindings = self.support(proof)
        if (
            kb is None
            or len(bindings) != len(proof.cards)
            or not bindings
            or any(item.verdict != "SUPPORTED" for item in bindings)
        ):
            return None
        return {
            "release": kb.release,
            "cards": [
                {k: card[k] for k in ("id", "version", "title", "guidance")}
                | {"references": [dict(kb.references[sid]) for sid in card["sources"]]}
                for card in proof.cards
            ],
        }
