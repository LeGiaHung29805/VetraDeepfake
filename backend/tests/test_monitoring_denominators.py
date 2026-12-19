from uuid import uuid4

from backend.app.monitoring.metrics import distribution, process_peak_rss, summarize


def event(kind, request=None, **kw):
    return {
        "event_id": uuid4(),
        "kind": kind,
        "request_id": request,
        "environment": "fixture",
        "device": "cpu",
        "worker_count": 1,
        "model_id": None,
        **kw,
    }


def test_mo01_mo02_distinct_cases_events_and_percentiles():
    cases = [{"request_id": x} for x in ("a", "b", "c")]
    timeout = event("TIMEOUT", "a")
    events = [timeout, timeout, event("TIMEOUT", "a")]
    events += [
        event("COMPLETE", r, total_ms=ms)
        for r, ms in zip(("a", "b", "c", None), (100, 200, 600, None), strict=True)
    ]
    events += [event("REJECTED"), event("ACCEPTED", "a"), event("DUPLICATE", "a")]
    result = summarize(
        cases,
        [{"request_id": r, "revision": v} for r, v in (("a", 1), ("a", 2), ("b", 1), ("c", 1))],
        events,
        [],
    )
    assert result["counts"]["cases"] == 3
    assert result["counts"]["finalizations"] == 4
    assert result["counts"]["timeout_events"] == 2
    assert result["counts"]["affected_cases"] == 1
    assert result["counts"]["attempts"] == 3
    assert result["latency"]["total"] == {
        "n": 3,
        "missing": 1,
        "p50_ms": 200,
        "p95_ms": 600,
        "reason": None,
    }
    assert result["coverage"]["audio"]["ratio"] is None


def test_missing_and_invalid_measurements_never_become_zero():
    assert distribution([None, -1, True, float("nan"), float("inf")])["p95_ms"] is None
    assert distribution([None])["n"] == 0
    assert distribution([0])["p95_ms"] == 0
    value = process_peak_rss()
    assert value is None or value > 0


def test_coverage_and_groups_use_their_own_denominators():
    result = summarize(
        [{"request_id": "a"}, {"request_id": "b"}],
        [],
        [
            event("COMPLETE", "a", process_ms=100, total_ms=150),
            event("COMPLETE", "b", device="cuda", worker_count=2, process_ms=200, total_ms=210),
            event("TIMEOUT", "a", process_ms=9999),
        ],
        [{"request_id": "a", "channel": "audio", "usable": True}],
    )
    assert result["coverage"]["audio"] == {
        "usable": 1,
        "observed": 1,
        "unobserved": 1,
        "ratio": 1.0,
        "reason": "PARTIAL_OBSERVATIONS",
    }
    assert result["latency"]["process"]["p95_ms"] == 200
    assert len(result["groups"]) == 2
    assert result["groups"][0]["ram_peak_bytes"] is None
