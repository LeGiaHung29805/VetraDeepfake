"""Check the P95 gate independently of PostgreSQL or the opt-in benchmark."""

import pytest
from scripts.vee_pause_stability import summarize


def pairs(tail):
    # For 160 values, the 152nd value is the first of the top nine.
    return {
        key: [
            {
                "position": 1 + (i + side) % 2,
                "response": (tail if i >= 151 and side else 100),
                "checkout": 5,
                "other": 95,
            }
            for i in range(160)
        ]
        for side, key in enumerate(("V2", "SHADOW"))
    }


def test_tail_can_fail_even_if_median_pair_is_unchanged():
    result = summarize(pairs(112))
    assert result["control_ms"] == 100
    assert result["enabled_ms"] == 112
    assert result["median_paired_ms"] == 0
    assert not result["pass"]


def test_invalid_pairs_cannot_mask_slow_tail():
    data = pairs(108)
    assert summarize(data)["pass"]
    data["SHADOW"][0]["position"] = 1
    with pytest.raises(ValueError, match="alternating"):
        summarize(data)
    data["SHADOW"].pop()
    with pytest.raises(ValueError, match="160"):
        summarize(data)


def test_p95_gate_includes_exactly_ten_percent():
    at_limit = summarize(pairs(110))
    assert at_limit["pass"] and at_limit["delta_pct"] == 10
    assert not summarize(pairs(110.001))["pass"]
