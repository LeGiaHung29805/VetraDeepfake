"""Dry checks for CI-05. No DB, timers, or samples from a real run here."""

import json
import math

import pytest
from scripts import vee_auto_stability as timing


def paired():
    return {
        mode: [
            {
                "pair": i + 1,
                "position": 1 + (i + index) % 2,
                "response": 10 + index if i < 152 else 50,
                "connections": 1,
                "checkout": 2,
                "other": 8 + index if i < 152 else 48,
                "after_upload": 55,
                "shadow": 0.1,
            }
            for i in range(160)
        ]
        for index, mode in enumerate(timing.MODES)
    }


def test_p95_uses_rank_152_and_components_of_that_observation():
    data = paired()
    data["AUTO_MISS"][151].update(checkout=3, other=8)
    result = timing.summarize(data)
    assert result["pass"] and result["delta_pct"] == 10
    assert result["AUTO_MISS"]["at_response_p95"]["checkout"] == 3
    assert result["AUTO_MISS"]["checkout"]["p95_ms"] == 2
    data["AUTO_MISS"][151].update(response=11.001, other=8.001)
    assert not timing.summarize(data)["pass"]


def test_shadow_is_checked_separately():
    data = paired()
    for row in data["V2"][:9]:
        row["shadow"] = 50.01
    result = timing.summarize(data)
    assert result["response_within_10_pct"] and not result["pass"]


@pytest.mark.parametrize("failure", ["missing", "position", "connections", "nan", "zero", "time"])
def test_incomplete_or_unusable_baselines_are_blocked(failure):
    data = paired()
    rows = data["V2"]
    if failure == "missing":
        rows.pop()
    elif failure == "nan":
        rows[0]["checkout"] = math.nan
    elif failure == "time":
        rows[0]["other"] += 1
    elif failure == "zero":
        for row in rows:
            row.update(response=0, checkout=0, other=0)
    else:
        rows[0][failure] = 2
    with pytest.raises(ValueError):
        timing.summarize(data)


def test_failed_round_cannot_be_erased_by_better_runs(tmp_path, monkeypatch):
    monkeypatch.setattr(timing, "OUT", tmp_path)
    monkeypatch.setattr(timing, "_stamp", lambda: "dry")
    monkeypatch.setattr(timing.subprocess, "check_output", lambda *a, **k: "dry")
    monkeypatch.setattr(
        timing, "_measure", lambda path, n, code, pairs: {"pass": (n, code) != (1, "10")}
    )
    assert not timing.run("first")
    report = json.loads((tmp_path / "first/summary.json").read_text())
    assert report["status"] == "FAIL" and len(report["records"]) == 12
    with pytest.raises(FileExistsError):
        timing.run("first")
    timing.run("short", rounds=1, pairs=5)
    report = json.loads((tmp_path / "short/summary.json").read_text())
    assert report["status"] == "DIAGNOSTIC"
