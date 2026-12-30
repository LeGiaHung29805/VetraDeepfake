"""Pure metric tests. No network and no private study data."""

import pytest

from scripts import vee_l11_audit as audit


def rows():
    return [
        {
            "case": f"Z{i:02}",
            "expected_sources": int(i >= 27),
            "decision": "ABSTAIN" if i < 27 else "GROUNDED",
            "delivered_exact": 1,
            audit.FULL: 1000 + i,
        }
        for i in range(54)
    ]


def test_refusal_is_positive_and_fallback_never_earns_credit():
    sample = rows()
    sample[0].update(decision="FALLBACK", delivered_exact=0)
    sample[-1].update(decision="ABSTAIN", delivered_exact=0)
    result = audit.score(sample)
    assert (result["TP"], result["FP"], result["FN"], result["TN"]) == (26, 1, 1, 26)
    assert result["errors"] == 1 and not audit.passes(sample)
    assert audit.score([sample[0]])["precision"] is None


def test_nearest_rank_includes_cold_starts_and_is_strict():
    sample = rows()
    assert audit.p95(sample) == 1051
    assert audit.p95(sample[:18]) == 1017
    for row in sample[:2]:
        row[audit.FULL] = 3500
    assert audit.passes(sample)
    sample[2][audit.FULL] = 3000
    assert audit.p95(sample) == 3000 and not audit.passes(sample)
    with pytest.raises(ValueError, match="SAMPLE_CHANGED"):
        audit.validate(sample[1:])


def test_wrong_source_blocks_success_even_when_refusal_metrics_pass():
    sample = rows()
    sample[-1]["delivered_exact"] = 0
    assert audit.score(sample)["precision"] == audit.score(sample)["recall"] == 100
    assert not audit.passes(sample)
    sample[-1]["delivered_exact"] = 1
    for row in sample[-2:]:
        row.update(decision="ABSTAIN", delivered_exact=0)
    assert audit.score(sample)["precision"] == 93.1034
    assert not audit.passes(sample)
