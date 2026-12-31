"""VT06 and VT08 controls. No raw study files or API access."""

from types import SimpleNamespace

import pytest

from scripts import vee_wave2_load as load
from scripts import vee_wave2_retrieval as lab
from scripts import vee_wave2_stats as stats
from scripts.vee_context import owner_series as series


def test_grant_bound_to_fresh_ordered_catalogs_and_history(monkeypatch):
    monkeypatch.setattr(series, "no_overlap", lambda *_: None)
    plans = [
        {
            "catalog": c,
            "history": {"parent": series.TIMELINE_SEAL},
            "reserved_max": 13874,
        }
        for c in series.AUTHORIZED_CATALOGS
    ]
    assert series.envelope([], plans)["reserved_max"] == 41622
    with pytest.raises(ValueError, match="SERIES_BUDGET"):
        series.envelope([], plans[::-1])
    plans[0]["reserved_max"] += 2
    with pytest.raises(ValueError, match="SERIES_BUDGET"):
        series.envelope([], plans)
    plans[0].update(reserved_max=13874, history={})
    with pytest.raises(ValueError, match="SERIES_BUDGET"):
        series.envelope([], plans)


def test_complete_sets_do_not_reduce_to_a_single_hit():
    data = {"case": (["one", "two"], ["one"], 0.2), "none": (["one"], ["one"], 0.3)}
    result = lab.evaluate({"variant": data}, {"case": ["one", "two"], "none": []})[
        "variant"
    ]
    assert result["hit1"] == result["all5"] == 1
    assert result["packed"] == 0 and result["false_returns"] == 1
    assert result["card_precision"] == 0.5
    with pytest.raises(ValueError, match="COVERAGE"):
        lab.evaluate({"variant": data}, {"case": ["one", "two"]})


def test_guard_effect_is_reported_apart_from_ranking():
    q = SimpleNamespace(group="family", ref="one", probe="Cái này có nhật ký không?")
    candidates = {
        "R0/Q1/K0": {"one": ([], [], None)},
        "R4/Q1/K0": {"one": (["a"], ["a"], 1)},
    }
    out = stats.paired(candidates, {"one": ["a"]}, [q])
    assert out["paired"] == {"0->1": 1}
    assert out["paired_same_guard"] == {"0->0": 1}
    assert not out["release"]


def test_d07_uses_same_http_scope_and_counterbalanced_workers():
    assert len(load.CODES) == 21
    assert set(load.CASES) - set(load.CODES) == {"C4", "E2", "E4"}
    assert load.ORDER == (2, 4, 4, 2, 2, 4)
