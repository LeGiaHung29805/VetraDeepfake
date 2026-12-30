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
    assert audit.meets_targets(sample)
    assert not audit.meets_targets(sample[:-1])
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
    assert not audit.meets_targets(sample)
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
    assert not audit.meets_targets(sample)
    assert not audit.passes(sample)


def test_late_selection_needs_both_timeout_steps_and_no_display():
    def event(phase, reason, sources=None):
        return {
            "context": {"rag": {"phase": phase, "sources": sources}},
            "reason": reason,
        }

    case = {"status": "FALLBACK", "reason": "TIMEOUT", "sources": []}
    prefix = [
        event(x, "")
        for x in ["GATE", "EMBED", "EMBED", "EMBED", "DENSE", "SELECT", "SELECT"]
    ]
    late = event("SELECT", "RAG_LATE")
    decision = [event("EVIDENCE", "TIMEOUT", 0), event("RESPONSE", "TIMEOUT", 0)]
    steps = prefix + decision + [late]
    audit.owner.verify_order(case, steps)
    timed_out = [
        event("GATE", "RAG_ALLOWED"),
        event("EMBED", "RESERVED"),
        event("EMBED", "DISPATCHED"),
        *decision,
        dict(event("EMBED", "TIMEOUT"), status="ERROR"),
    ]
    audit.owner.verify_order(case, timed_out)
    for malformed in (
        timed_out[:2] + [event("EMBED", "RECORDED")] + timed_out[3:],
        timed_out[:-1] + [dict(timed_out[-1], status="OK")],
        timed_out[:3] + [event("EVIDENCE", "TIMEOUT", 1)] + timed_out[4:],
    ):
        with pytest.raises(ValueError, match="UNVERIFIED_EMBED_TIMEOUT"):
            audit.owner.verify_order(case, malformed)
    for malformed in (
        steps[:-1],
        prefix + [late] + decision,
        steps + [late],
        steps[:-1] + [event("SELECT", "RECORDED")],
        prefix + [event("EVIDENCE", "RAG_RETURNED", 1), decision[-1], late],
    ):
        with pytest.raises(ValueError, match="UNVERIFIED_LATE"):
            audit.owner.verify_order(case, malformed)
    with pytest.raises(ValueError, match="UNVERIFIED_LATE"):
        audit.owner.verify_order(dict(case, sources=["extra"]), steps)
    with pytest.raises(ValueError, match="INCOMPLETE_TURN"):
        audit.owner.verify_order(dict(case, status="ABSTAIN"), steps)


def test_name_subgroup_excludes_windows_and_additional_biography():
    assert audit.name_boundary("Mời xem đèn gắn đá, xem họ tên ở dòng nào?")
    assert not audit.name_boundary("Bảng bọc dạ, xem ở mục nào?")
    assert not audit.name_boundary("Ép lá đa, xem tên và ngày sinh tại đâu?")
