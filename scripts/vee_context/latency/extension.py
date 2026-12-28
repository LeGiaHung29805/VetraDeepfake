"""LT2b is conditional on a complete sealed G4a run. Never re-issue a G4a call."""

from ..ledger import Journal
from ..pairs import digest, read, require
from . import plan
from .miss import missing
from .report import receipts, stats, validate
from .runtime import Call

HOME = plan.HOME / "miss"
RUN = "lt2b-261229-a"
CAP = 24
BUDGET = 50_000


def calls():
    return [Call.prepare(c, "lite") for c in missing()]


def journal(pin):
    return Journal(HOME, run=RUN, pin=pin, budget=BUDGET, generation=CAP, embedding=1)


def results():
    rows = receipts(HOME, RUN)
    require(
        digest(rows)
        == "e6a8f1d475b5863be29183d17757b65b32862de519cad092eee4fafd5bd26bd1"
        and digest(read(HOME / "plan.json"))
        == "e6149d43e9577a0debd4216be4edf975e6edfbd27d5b2552f6336c60b2c1c6aa",
        "BAD_RECEIPT",
    )
    planned = calls()
    validate(rows, planned, RUN)
    data = read(HOME / "plan.json")
    require(
        data["parent"] == plan.G4A_RECEIPTS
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
