"""Trusted local labels, separate from client topic, choices and evaluation keys."""

import os
from dataclasses import dataclass, replace

from ..content_events.fixtures import scenario
from ..storage.db import one
from ..storage.transactions import Problem
from . import flex, retrieval, sample_knowledge
from .engine import Scope

MODE = "AUTO_MISS"


@dataclass(frozen=True)
class Fixture:
    facts: str = ""
    context: str = ""
    observation: str | None = None
    release: str = "TEST_R8"
    quoted: bool = False

    def scope(self):
        return Scope(
            "ACT_CONTEXT",
            direct=frozenset(self.facts.split()),
            flags=frozenset(self.context.split()),
            quoted=self.quoted,
        )


# Server configuration only. The same inputs can be paired with different releases
# and choices. No rule, answer, decision or model-output label is part of a fixture.
FIXTURES = {
    "OTP": Fixture("AUTH"),
    "RUSH": Fixture("PAY PRESS"),
    "RECIPIENT": Fixture("PAY", "PERSONAL RECIPIENT_PRESENT", "PAY"),
    "INSTALL_RUSH": Fixture("PRESS", "PERSONAL DEVICE_GAP"),
    "AGREEMENT": Fixture("PAY", "PERSONAL AGREEMENT_GAP", "PAY"),
    "QR": Fixture("PAY", "PERSONAL QR_PAYMENT_GAP", "TRANSFER_REQUEST", "QR_MISS_V1"),
    "INSTALL": Fixture("", "PERSONAL DEVICE_GAP", "SUPPORT_INTRO"),
    "SCREEN": Fixture("", "PERSONAL SUPPORT_UNVERIFIED ACCESS_GAP", "SUPPORT_INTRO"),
    "CHECK": Fixture("PAY", "PERSONAL CHECK_GAP", "PAY", "PAY_MISS_V1"),
    "FAMILY": Fixture("PAY", "PERSONAL FAMILY_GAP NAME_ONLY", "TRANSFER_REQUEST", "FAMILY_MISS_V1"),
    "RECOVERY": Fixture("RECOVER", "PERSONAL", "RECOVERY_TOPIC", "RECOVERY_MISS_V1"),
    "FORWARD": Fixture("PAY", "ORIGIN_GAP", "PAY", "PAY_MISS_V1"),
    "PRESSURE": Fixture("PRESS", "AUDIENCE_GAP DELIVERY_PRESENT"),
    "ORIGIN": Fixture("UNVERIFIED_ORIGIN", "ORIGIN_GAP"),
    "EMPTY": Fixture(),
    "QUOTE": Fixture(quoted=True),
    "ADVANCE": Fixture("FIRST PRESS"),
}
FIXTURES.update(
    {
        "AGREEMENT_GAP": replace(FIXTURES["AGREEMENT"], release="PAY_MISS_V1"),
        "SCREEN_GAP": replace(FIXTURES["SCREEN"], release="SCREEN_MISS_V1"),
        "SCREEN_ONLY": replace(FIXTURES["SCREEN"], release="SCREEN_MISS_V1", observation=None),
        "INSTALL_GAP": replace(FIXTURES["INSTALL"], release="INSTALL_MISS_V1"),
    }
)


def pilot_allowed():
    return (
        os.getenv("VETRA_VEE_AUTO_MISS") != "1"
        and os.getenv("VETRA_VEE_PROFILE", "STANDARD") == "STANDARD"
    )


def enabled():
    return (
        os.getenv("VETRA_VEE_AUTO_MISS") == "1"
        and os.getenv("VETRA_VEE_EXPLAIN_SIMULATION") == "1"
        and os.getenv("VETRA_VEE_V2_SAMPLES") == "1"
        and os.getenv("VETRA_VEE_V2_SAMPLE_KB") == "1"
        and os.getenv("VETRA_VEE_PUBLISHED_KB") != "1"
        and os.getenv("VETRA_VEE_EXPLAIN_PROVIDER", "local") == "local"
        and os.getenv("VETRA_VEE_PROFILE", "STANDARD") == "STANDARD"
    )


def bind(c, case, topic, seed):
    """Called only by the loopback/test simulation route before the first save."""
    name = os.getenv("VETRA_VEE_AUTO_FIXTURE", "")
    fixture = FIXTURES.get(name)
    if not (
        enabled()
        and fixture
        # new_pin checked synthetic hash, locale and fixture environment in this transaction.
        and seed.sample_kb_digest == sample_knowledge.SAMPLE_DIGEST
        and scenario(case.source_sha256) in {"01", {"OTP": "03", "QUOTE": "02"}.get(name, "")}
    ):
        return seed
    if not one(c, "SELECT to_regclass('vee_explain_withdrawals') AS m20").m20:
        raise Problem(503, "VEE_SCHEMA_UPGRADE_REQUIRED")
    return replace(
        seed,
        base=(fixture.scope(),),
        sample_kb_digest=retrieval.pin(fixture.release),
        auto={
            "mode": MODE,
            "format": flex.FORMAT,
            "pin": flex.BUNDLE,
            "topic": topic,
            "source": name,
            "observed": fixture.observation,
            "source_revision": 0,
            "evidence_revision": 0,
            "guidance_revision": 0,
        },
    )


CONFIRMED = {
    ("Q02", "DEPOSIT"): "RECOVERY_DEPOSIT",
    ("Q05", "FORWARDED"): "FORWARDED",
    ("Q09", "CHANGED"): "AGREEMENT_CHANGED",
    ("Q10", "SAME"): "CHECK_SAME",
    ("Q10", "CONFIRMED"): "CHECK_CONFIRMED",
    ("Q10", "UNREACHABLE"): "CHECK_UNREACHABLE",
    ("Q14", "YES"): "INSTALL_REQUEST",
    ("Q15", "YES"): "SCREEN_REQUEST",
    ("Q16", "FAMILY"): "CLAIM_FAMILY",
    ("Q19", "REMOTE"): "QR_REMOTE",
}


def payload(state, scope):
    """Derive turn-local aliases from the pinned observation and bound answer issues."""
    observation = state.auto["observed"]
    if not observation or scope.quoted or "CONFLICT" in scope.signals:
        return None
    if scope.action_ref != "ACT_CONTEXT" or scope.negated or scope.denied:
        return None
    if observation in {"PAY", "TRANSFER_REQUEST"} and "PAY" not in scope.direct:
        return None
    if observation == "RECOVERY_TOPIC" and "RECOVER" not in scope.direct:
        return None
    clauses = [{"ref": "E1", "kind": "OBSERVED", "meaning": observation, "required": True}]
    issues = []
    for item in state.answers:
        issue = item.issue
        if issue.action_ref != scope.action_ref or issue.question_id == "Q07":
            continue
        if len(item.codes) != 1:
            return None
        meaning = CONFIRMED.get((issue.question_id, item.codes[0]))
        if not meaning or (
            issue.question_id in {"Q16", "Q19"} and observation != "TRANSFER_REQUEST"
        ):
            return None
        issues.append(issue.number)
        clauses.append(
            {"ref": f"U{len(issues)}", "kind": "CONFIRMED", "meaning": meaning, "required": True}
        )
    if not issues:
        return None
    try:
        return issues[0], flex.build(clauses)
    except ValueError:
        return None
