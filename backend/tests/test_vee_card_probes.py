"""Replay the R8 probes on the selector shared by the Vee API and offline replay."""

import pytest

from backend.app.vee.bundle import read_rows
from backend.app.vee.engine import Scope
from backend.app.vee.sample_catalog import load_sample_kb

# TEST_R8 is a local simulation without source grants. The published reader
# has its own HTTP tests for expired and missing display rights.
PROBES = [
    row for row in read_rows("007-agent-evaluation", "card_probes")
    if row["grant"] not in {"EXPIRED", "NO_RIGHTS"}
]


@pytest.mark.parametrize("row", PROBES, ids=lambda row: row["id"])
def test_card_probe(row):
    kb = load_sample_kb(row["release"])
    revoked = frozenset({("CARD", row["card"])}) if row["grant"] == "REVOKED" else frozenset()
    scope = Scope("ACT_A", flags=frozenset(row["signals"]))
    selected = {card["id"] for card in kb.select(scope, row["action"], revoked)}
    assert (row["card"] in selected) == row["eligible"]
