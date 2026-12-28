"""LT2b is conditional on a complete sealed G4a run. Never re-issue a G4a call."""

from ..ledger import Journal
from ..pairs import digest, exclusive, read, require
from . import plan
from .miss import missing
from .report import checked, receipts, stats, validate
from .runtime import Call

PARENT_PIN = "62bf0eb740c41e4d578dd3079ead4a16c820ee71584321bc76cfeb707ce4124e"
PARENT_RECEIPTS = "9197f65d9a36bf30e22d6fe49f788914633f95ac1c076cdf4b9a0c752d783ce1"
HOME = plan.HOME / "miss"
RUN = "lt2b-261229-a"
CAP = 24
BUDGET = 50_000


def calls():
    return [Call.prepare(c, "lite") for c in missing()]


def manifest():
    boundary = plan.manifest()
    parent = checked()
    require(
        digest(read(plan.HOME / "plan.json")) == PARENT_PIN
        and parent["receipts"] == PARENT_RECEIPTS
        and parent["chosen"] == "lite"
        and parent["gate"]
        and parent["total"]["n"] == 84,
        "PARENT_CHANGED",
    )
    new = calls()
    old = receipts(plan.HOME, plan.RUN)
    previous, _ = plan.previous([])
    previous.update(r["wire"] for r in old)
    require(
        len(previous) == 286 and len(previous.union(c.wire for c in new)) == 286 + CAP,
        "DUPLICATE_INPUT",
    )
    require(
        len(old) + len(new) <= plan.CAP
        and sum(r["hold"] for r in old) + BUDGET <= plan.BUDGET
        and sum(c.hold for c in new) <= BUDGET,
        "BUDGET",
    )
    return {
        "run": RUN,
        "parent": PARENT_RECEIPTS,
        "policy": plan.POLICY,
        "code": boundary["code"],
        "payer": boundary["payer"],
        "models": {"lite": new[0].model},
        "deadline_ms": 3000,
        "rounds": 3,
        "per_round": 8,
        "cohort": "DEV_ONLY",
        "cap": CAP,
        "budget_micro_usd": BUDGET,
        "allow": [c.commit() for c in new],
    }


def lock():
    data = manifest()
    HOME.mkdir(exist_ok=False)
    exclusive(HOME / "plan.json", data)
    print(RUN, digest(data))


def verify(pin):
    locked = read(HOME / "plan.json")
    require(digest(locked) == pin and manifest() == locked, "PLAN_CHANGED")
    return calls()


def journal(pin):
    return Journal(HOME, run=RUN, pin=pin, budget=BUDGET, generation=CAP, embedding=1)


def results():
    rows = receipts(HOME, RUN)
    planned = calls()
    validate(rows, planned, RUN)
    data = read(HOME / "plan.json")
    require(
        data["parent"] == PARENT_RECEIPTS
        and data["allow"] == [c.commit() for c in planned]
        and sum(r["hold"] for r in rows) <= BUDGET,
        "BAD_RECEIPT",
    )
    rounds = []
    for i in (1, 2, 3):
        subset = [r for r in rows if r["data"]["turn"] == i]
        group = stats(subset)
        # Two/three facts are not articles, so remove G4a-specific fields.
        group.pop("two_sources")
        group.pop("both_on_time")
        group["pass"] = group["on_time"] == 8 if len(subset) == 8 else None
        rounds.append(group)
    combined = stats(rows)
    for label in ("pass", "two_sources", "both_on_time"):
        combined.pop(label)
    return {
        "run": RUN,
        "cohort": "DEV_ONLY",
        "receipts": digest(rows),
        "rounds": rounds,
        "overall": combined,
        "gate": all(g["pass"] for g in rounds) if len(rows) == 24 else None,
    }
