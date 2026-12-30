"""No connection needed. A successful HTTP request is not a successful G1 prediction."""

import pytest

from .ledger import Journal, Stop
from .pairs import digest
from .provider import EMBED, MODEL, check_model, decode, normalized, price, usage


def opened(tmp_path, **change):
    args = {
        "run": "test-one",
        "pin": "c" * 64,
        "budget": 100_000,
        "generation": 3,
        "embedding": 5,
    }
    return Journal(tmp_path, **(args | change))


def test_crash_after_send_does_not_reissue_or_release_hold(tmp_path):
    task = digest(["text", 1])
    j = opened(tmp_path)
    j.begin(task, "G1", 5000, "d" * 64)
    j.close()
    with opened(tmp_path) as recovered:
        assert recovered.status()["held"] == 5000
        with pytest.raises(Stop):
            recovered.begin(task, "G1", 5000, "d" * 64)
        with pytest.raises(Stop):
            recovered.begin(digest(4), "G1", 5000, "e" * 64)
        recovered.quarantine(task)
        assert recovered.row(task)["state"] == "UNKNOWN_SENT"
        assert recovered.status()["held"] == 5000
        with pytest.raises(Stop):
            recovered.begin(task, "G1", 5000, "d" * 64)
    with pytest.raises(Stop):
        opened(tmp_path, pin="f" * 64)


@pytest.mark.parametrize("state", ["FAILED", "SUCCEEDED", "REJECTED", "UNKNOWN_SENT"])
def test_sent_never_rearmed_even_under_another_name(tmp_path, state):
    key = digest("one")
    with opened(tmp_path) as j:
        j.begin(key, "EMB", 1000, key)
        j.end(key, state, {"ms": 12, "tokens": None}, None)
        assert j.status()["held"] == 1000
        assert j.row(key)["data"]["tokens"] is None
        with pytest.raises(Stop):
            j.begin(key, "EMB", 1000, key)
    with opened(tmp_path, run="test-two") as j, pytest.raises(Stop):
        j.begin(digest("other"), "EMB", 1000, key)


def test_shared_budget_cap_and_no_refill_on_failure(tmp_path):
    with opened(tmp_path, budget=5000, generation=1) as j:
        k = digest(0)
        with pytest.raises(Stop):
            j.begin(k, "G2", 5001, k)
        j.begin(k, "G2", 5000, k)
        j.end(k, "FAILED", {}, 100)
        with pytest.raises(Stop):
            j.begin(digest(1), "G1", 100, digest(1))
        with pytest.raises(Stop):
            j.begin(digest(1), "EMB", 4901, digest(1))
        j.begin(digest(2), "EMB", 4900, digest(2))
        j.end(digest(2), "FAILED", {"error": "HTTP_429"}, None)
        assert j.status()["halt"] == "HTTP_429"


def test_source_revocation_prevents_cache_reads(tmp_path):
    k = digest(1)
    with opened(tmp_path) as j:
        j.begin(k, "EMB", 100, k)
        j.end(k, "SUCCEEDED", {"vector": [4]}, 10)
        j.revoke()
        assert j.row(k)["state"] == "REVOKED"
        assert "vector" not in j.row(k)["data"]
        with pytest.raises(Stop):
            j.begin(digest(2), "G1", 1, digest(2))


@pytest.mark.parametrize(
    "raw",
    [
        b'{"a":1,"a":2}',
        b"{}{}",
        b"NaN",
        b'{"x":Infinity}',
        b"\xff",
        b"{}" * 5000,
        b'{"x":"\\ud800"}',
    ],
)
def test_closed_json(raw):
    with pytest.raises(ValueError):
        decode(raw)


def test_model_and_token_accounting():
    for model, ver, op in [
        (MODEL, "3.6-flash-07-2026", "generateContent"),
        (EMBED, "2", "embedContent"),
    ]:
        card = {
            "name": "models/" + model,
            "version": ver,
            "supportedGenerationMethods": [op],
        }
        check_model(model, card)
        for x in (
            {"version": "other"},
            {"name": "alias"},
            {"supportedGenerationMethods": []},
        ):
            with pytest.raises(ValueError):
                check_model(model, card | x)
    assert usage({}, MODEL)["output"] is None
    u = usage(
        {
            "usageMetadata": {
                "promptTokenCount": 30,
                "totalTokenCount": 130,
                "thoughtsTokenCount": 40,
                "candidatesTokenCount": 60,
            }
        },
        MODEL,
    )
    assert u["output"] == 100 and u["thoughts"] == 40
    assert price(MODEL, 1000, 200) == 1500 and price(EMBED, 100) == 20
    assert price(EMBED, None) is None
    for v in [[1.0] * 767, [0.0] * 768, [True] * 768, [float("nan")] * 768]:
        with pytest.raises(ValueError):
            normalized(v)


def test_envelope_rejects_cut_double_candidate_and_semantically_invalid():
    import json

    from .provider import candidate, validate_g1

    item = {"ids": ["f"]}
    row = {"finishReason": "STOP", "content": {"parts": [{"text": json.dumps(item)}]}}
    assert candidate({"candidates": [row]}, "G3") == item
    for rows in (
        [],
        [row, row],
        [row | {"finishReason": "MAX_TOKENS"}],
        [row | {"content": {"parts": [{"text": "[]"}]}}],
    ):
        with pytest.raises(ValueError):
            candidate({"candidates": rows}, "G3")
    data = {
        "utterance": "Em làm rồi.",
        "targets": [
            {
                "index": 0,
                "question": "Q11",
                "operation": "PAY",
                "current": None,
                "options": ["DONE"],
                "allowed": ["ANSWER"],
            }
        ],
    }
    value = {
        "decision": "SUGGEST",
        "target": 0,
        "intent": "ANSWER",
        "selections": ["DONE"],
        "reading": {
            "actor": "SELF",
            "kind": "PROGRESS",
            "polarity": "POS",
            "scope": "ASSERTED",
        },
        "support": {"targets": [0], "spans": [[0, 10]]},
        "reason": "EXPLICIT",
    }
    assert validate_g1(value, data)["target"] == 0
    for patch in (
        {"support": {"targets": [0], "spans": [[0, 30]]}},
        {"target": True},
        {"intent": "REPLACE"},
        {"selections": ["UNKNOWN"]},
        {"reading": value["reading"] | {"actor": "OTHER"}},
    ):
        with pytest.raises(ValueError):
            validate_g1(value | patch, data)


def test_no_egress_without_purpose_and_exact_bytes(tmp_path, monkeypatch):
    from datetime import UTC, datetime

    from .pairs import rights
    from .provider import TARIFF, Gate, embedding, wire_id

    monkeypatch.setitem(TARIFF, "through", "2099-12-31")
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.setenv("VETRA_CONTEXT_LAB", "1")
    monkeypatch.setenv("VETRA_CONTEXT_TIER", "FREE")
    monkeypatch.setenv("VETRA_CONTEXT_VERIFIED_UTC", datetime.now(UTC).isoformat())
    monkeypatch.setenv("VETRA_CONTEXT_VERIFIED_SUFFIX", "demo")
    body = embedding("task: search result | query: thông tin mới")
    policy = {
        "origin": "ORIGINAL_SYNTHETIC",
        "synthetic": True,
        "expires": "2030-01-01T00:00:00Z",
        "provider": "gemini",
        "grants": ["local", "embed"],
        "revision": "d",
    }
    rights(policy, "embed")
    for patch in (
        {"expires": "2000-01-01T00:00:00Z"},
        {"provider": "other"},
        {"grants": ["local"]},
        {"synthetic": False},
    ):
        with pytest.raises(ValueError):
            rights(policy | patch, "embed")
    with opened(tmp_path) as j:
        gate = Gate(j, policy, {wire_id("EMB", body)}, lambda: True)
        gate.authorize("EMB", body)
        with pytest.raises(Stop, match="DENIED_OR_INPUT_CHANGED"):
            gate.authorize("G1", body)
        with pytest.raises(Stop):
            gate.authorize("EMB", body + b" ")
        monkeypatch.delenv("VETRA_CONTEXT_LAB")
        with pytest.raises(Stop):
            gate.authorize("EMB", body)
        assert not j.status()["states"]


def test_free_tier_requires_fresh_matching_project_before_metadata(
    tmp_path, monkeypatch
):
    from datetime import UTC, datetime, timedelta

    from .provider import Gate, free_access

    monkeypatch.setenv("VETRA_CONTEXT_VERIFIED_SUFFIX", "demo")
    monkeypatch.setenv("VETRA_CONTEXT_VERIFIED_UTC", datetime.now(UTC).isoformat())
    monkeypatch.setenv("VETRA_CONTEXT_TIER", "PAID")
    with pytest.raises(Stop, match="BILLING_UNKNOWN"):
        free_access()
    monkeypatch.setenv("VETRA_CONTEXT_TIER", "FREE")
    free_access()
    monkeypatch.setenv("GEMINI_API_KEY", "different-test")
    with opened(tmp_path) as j:
        with pytest.raises(Stop, match="UNVERIFIED_PROJECT"):
            Gate(j, {}, set(), lambda: True).connect()
        assert not j.rows()
    monkeypatch.setenv(
        "VETRA_CONTEXT_VERIFIED_UTC",
        (datetime.now(UTC) - timedelta(hours=2)).isoformat(),
    )
    with pytest.raises(Stop, match="BILLING_UNKNOWN"):
        free_access()


def test_reset_boundary_and_atomic_free_call_limit(tmp_path):
    from datetime import UTC, datetime

    with opened(tmp_path, generation=30) as j:
        assert (
            j.free_day("G1", datetime(2026, 12, 28, 7, 59, tzinfo=UTC))["day"]
            == "2026-12-27"
        )
        assert (
            j.free_day("G1", datetime(2026, 12, 28, 8, 0, tzinfo=UTC))["day"]
            == "2026-12-28"
        )
        for i in range(20):
            task = digest([i])
            j.begin(task, "G1", 1, digest(i))
            j.end(task, "REJECTED", {}, None)
        assert j.free_day("G2")["used"] == 20 and j.free_day("EMB")["used"] == 0
        with pytest.raises(Stop, match="FREE_DAY_LIMIT"):
            j.begin(digest([21]), "G4a", 1, digest(21), free=True)
        assert len(j.rows()) == 20
