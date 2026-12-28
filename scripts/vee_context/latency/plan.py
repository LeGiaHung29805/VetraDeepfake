"""A single synthetic release, immutable request bodies and a dedicated outbox."""

import hashlib
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from ..followup.study import RUN as PREVIOUS
from ..followup.study import check_prior
from ..ledger import Journal
from ..lite import snapshot
from ..pairs import (
    ROOT,
    check_groups,
    digest,
    exclusive,
    historical,
    implementation,
    read,
    require,
    rights,
)
from .cases import exercises
from .runtime import ARMS, VERSIONS, Call

HOME = Path("artifacts/vee-latency")
RUN = "lt2-261229-a"
BUDGET = 500_000
CAP = 120
RECEIPTS = "8b39234fcc52683f46605e2a7c15e17da54fb36dc5be3633b51c1be838374204"
POLICY = {
    "revision": RUN,
    "origin": "ORIGINAL_SYNTHETIC",
    "provider": "gemini",
    "synthetic": True,
    "expires": "2026-12-31T23:59:59+00:00",
    "grants": ["generate", "local"],
}


def previous(cases):
    # Read only hashes/inputs from earlier trials, never re-run their predictors.
    seen = check_prior()
    _, receipts = snapshot(PREVIOUS)
    require(digest(receipts) == RECEIPTS and len(receipts) == 72, "HISTORY_CHANGED")
    seen.update(r["wire"] for r in receipts)
    require(len(seen) == 202, "HISTORY_CHANGED")
    past = historical()
    texts = [
        t["utterance"]
        for seq in read(ROOT / "lab-01/inputs.json")
        for t in seq["turns"]
    ]
    texts.extend(t["utterance"] for t in read(ROOT / "fu-dev-01/inputs.json").values())
    for folder in (
        ROOT / "fu-local-02",
        Path("artifacts/vee-ground/viet03"),
        Path("artifacts/vee-ground/viet04"),
    ):
        texts.extend(t["utterance"] for t in read(folder / "inputs.json"))
    texts.extend(read("artifacts/vee-ground/kb/inputs.json"))
    past.extend(
        {"family": "old", "groups": ["old"], "text": t, "split": "old"} for t in texts
    )
    fresh = [
        {"family": r.group, "groups": [r.group], "text": r.query, "split": "dev"}
        for r in cases
    ]
    check_groups(fresh + past)
    return seen, {"n": len(past), "past": digest(past), "locked": digest(sorted(seen))}


def registry():
    items = exercises()
    pilot = []
    order = list(ARMS)
    for i, row in enumerate(items[:8]):
        offset = i % len(order)
        pilot.extend(Call.prepare(row, arm) for arm in order[offset:] + order[:offset])
    arms = {arm: [Call.prepare(r, arm) for r in items[8:]] for arm in order}
    all_calls = pilot + [c for seq in arms.values() for c in seq]
    require(
        len({c.wire for c in all_calls})
        == len({c.key for c in all_calls})
        == len(all_calls),
        "DUPLICATE_INPUT",
    )
    for seq in arms.values():
        require(
            len(pilot + seq) <= CAP and sum(c.hold for c in pilot + seq) <= BUDGET,
            "BUDGET",
        )
    return pilot, arms


def permitted():
    require(not (HOME / "STOP").exists() and not (ROOT / "STOP").exists(), "DENIED")
    rights(POLICY, "generate")
    require(datetime.now(UTC).date().isoformat() <= "2026-12-31", "PRICE_UNKNOWN")


def manifest():
    permitted()
    old, prior = previous(exercises())
    pilot, arms = registry()
    batch = pilot + [c for seq in arms.values() for c in seq]
    require(not old.intersection(c.wire for c in batch), "ALREADY_SENT")
    return {
        "run": RUN,
        "policy": POLICY,
        "models": VERSIONS,
        "cap": CAP,
        "budget_micro_usd": BUDGET,
        "payer": "CREDIT_AUTHORIZED",
        "cohort": "DEV_ONLY",
        "history": prior,
        "deadline_ms": 3000,
        "rounds": 3,
        "per_round": 20,
        "selection": "most on time, then valid, then lower P95, then lower list price",
        "allow": [c.commit() for c in batch],
        "code": digest(
            [
                implementation(),
                {
                    p.name: hashlib.sha256(
                        p.read_text(encoding="utf-8").encode()
                    ).hexdigest()
                    for p in sorted(Path(__file__).parent.glob("*.py"))
                },
            ]
        ),
    }


def journal(pin):
    return Journal(HOME, run=RUN, pin=pin, budget=BUDGET, generation=CAP, embedding=1)


def verify(pin):
    locked = read(HOME / "plan.json")
    require(digest(locked) == pin and manifest() == locked, "PLAN_CHANGED")
    return registry()


def lock():
    locked = manifest()
    require(not (HOME / "outbox.sqlite3").exists(), "EXISTING_RUN")
    exclusive(HOME / "plan.json", locked)
    print(RUN, digest(locked), "prior", locked["history"]["n"])


def choose(rows):
    require(
        Counter(r["data"]["arm"] for r in rows) == {k: 8 for k in ARMS},
        "PILOT_INCOMPLETE",
    )

    def key(arm):
        seq = [r for r in rows if r["data"]["arm"] == arm]
        return (
            -sum(r["data"]["on_time"] for r in seq),
            -sum(r["data"]["valid"] for r in seq),
            max(r["data"]["ready_ms"] for r in seq),
            sum(r["paid"] if r["paid"] is not None else r["hold"] for r in seq),
        )

    result = min(ARMS, key=key)
    require(key(result)[0] < 0, "NO_VALID_PILOT")
    return result
