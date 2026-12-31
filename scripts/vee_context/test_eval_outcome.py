"""H12 and H13. An absent decision is not a correct refusal."""

import pytest

from .eval_v2 import grade, local


@pytest.mark.parametrize(
    "problem",
    ["blocked", "unfinished", "missing", "rights", "invalid", "normal", "pilot"],
)
def test_registered_refusal(problem):
    packet = local.exercise()
    rows = local.observations(packet)
    positives = [r for r in rows if r.decision == "ABSTAIN"]
    row = positives[0]
    if problem == "blocked":
        row.decision = "BLOCKED"
        row.reason = "NO_RIGHTS"
    if problem == "unfinished":
        row.finalized = False
    if problem == "missing":
        row.raw = None
    if problem == "rights":
        row.authorized = False
    if problem == "invalid":
        row.reason = "INVALID"
    if problem == "pilot":
        packet.run.synthetic = False
        packet.run.cohort = "PILOT"
        for split in packet.splits:
            split.cohort = "PILOT"
        packet.run.manifest = packet.pin()
    out = grade.join(packet, rows, grade.seal(rows))
    bad = problem not in {"normal", "pilot"}
    assert out["registered"] == len(rows)
    assert out["passed"] == (problem == "normal")
    assert out["refusal"]["TP"] == len(positives) - int(bad)
    assert out["blocked_eligible"] == int(problem == "blocked")
    assert out["invalid_decisions"] == int(bad and problem != "blocked")
    assert out["not_eligible"] == sum(
        g.rag_expectation == "NOT_ELIGIBLE" for g in packet.gold
    )
