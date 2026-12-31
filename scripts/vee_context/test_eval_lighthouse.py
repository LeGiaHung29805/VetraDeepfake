"""Controls for registered latency and late evidence without a provider."""

from .eval_v2.lighthouse import metrics


def test_missing_or_wrong_source_blocks_approval():
    correct = {
        "model_exact": 1,
        "delivered_exact": 1,
        "upload_to_finalize_ms": 2000,
        "v8_exact": True,
        "offline_exact": 1,
        "dense5_all": 1,
    }
    pos = correct | {"decision": "GROUNDED", "expected_sources": 1}
    neg = correct | {"decision": "ABSTAIN", "expected_sources": 0, "dense5_all": ""}
    assert metrics([pos, neg], 2)["rg08"]
    assert not metrics([pos, neg], 3)["rg08"]
    assert not metrics([pos, neg | {"upload_to_finalize_ms": 3000}], 2)["rg08"]
    assert not metrics([pos | {"delivered_exact": 0}, neg], 2)["rg08"]
    assert metrics([], 54)["p95_ms"] is None
