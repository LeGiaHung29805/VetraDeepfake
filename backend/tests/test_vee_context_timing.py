"""Vary client lifespan without changing either comparison arm or the original gate."""

import json

import pytest
from scripts import vee_auto_stability as timing


@pytest.mark.parametrize("reuse", [False, True])
def test_opt_in_lifespan_is_recorded_and_never_hides_a_failed_round(tmp_path, monkeypatch, reuse):
    calls = []

    def measured(path, n, code, pairs, *, context=False, reuse_client=False):
        calls.append((n, code, pairs, context, reuse_client))
        return {"pass": (n, code) != (1, "01")}

    monkeypatch.setattr(timing, "OUT", tmp_path)
    monkeypatch.setattr(timing, "_stamp", lambda: "dry")
    monkeypatch.setattr(timing.subprocess, "check_output", lambda *a, **k: "dry")
    monkeypatch.setattr(timing, "_measure", measured)
    assert not timing.run("trial", context=True, reuse_client=reuse)
    result = json.loads((tmp_path / "trial/summary.json").read_text())
    assert result["status"] == "FAIL" and result["modes"] == ["LEGACY", "CONTEXT_V2"]
    assert result["reuse_client"] is reuse
    assert calls == [
        (n, code, 160, True, reuse)
        for n, order in enumerate(timing.ORDERS, start=1)
        for code in order
    ]
