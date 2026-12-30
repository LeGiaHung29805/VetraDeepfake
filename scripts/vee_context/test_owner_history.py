"""Closed-run guard. Temporary forged LEDGER fixtures never call providers."""

import pytest

from . import owner_history, owner_plan, owner_provider, owner_series
from .pairs import digest, exclusive
from .test_owner_plan import source


def test_closed_study_cannot_access_network_or_credentials(monkeypatch):
    monkeypatch.setattr(
        owner_provider, "read", lambda p: pytest.fail("opened closed study")
    )
    for _, pin, _, groups in owner_history.STUDIES:
        with pytest.raises(ValueError, match="CLOSED_COHORT"):
            owner_provider.GeminiOwner(pin)
        with pytest.raises(ValueError, match="CLOSED_COHORT"):
            owner_provider.GeminiOwner(pin, wave=groups[0])


def test_cumulative_cap_is_lower_than_three_per_release_caps(monkeypatch):
    monkeypatch.setattr(owner_series, "no_overlap", lambda *a: None)
    with pytest.raises(ValueError, match="SERIES_BUDGET"):
        owner_series.envelope([], [{"reserved_max": 40000}] * 3)


def test_forbidden_variants_new_case_and_history_integrity(tmp_path, monkeypatch):
    pins = {}
    seals = []
    ledger = {}
    for wave, subject in zip(
        owner_history.RELEASES, ("Orchid", "Hibiscus", "Juniper"), strict=True
    ):
        folder = tmp_path / wave
        data = source(subject)
        ids = [digest([wave, i]) for i in range(144)]
        plan = {
            "run": wave,
            "catalog": digest(data),
            "allow": {"test": dict.fromkeys(ids, 1)},
        }
        ledger[wave] = [
            {"wire": wid, "state": "SUCCEEDED", "paid": 1} for wid in ids[:54]
        ]
        closed = {
            "adapter": "GEMINI",
            "cases": 18,
            "outbox": {"held": 0, "halt": None},
            "receipts": digest(ledger[wave]),
        }
        for name, record in (("plan", plan), ("catalog", data), ("closed", closed)):
            exclusive(folder / (name + ".json"), record)
        pins[wave] = digest(plan)
        seals.append(digest(closed))
    top = {"pins": pins}
    exclusive(tmp_path / "series.json", top)
    closed = {"pin": digest(top), "windows": seals}
    exclusive(tmp_path / "closed.json", closed)
    exclusive(tmp_path / "started.json", {"pin": digest(top)})
    monkeypatch.setattr(owner_history, "receipts", lambda p, w: ledger[w])
    monkeypatch.setattr(
        owner_history,
        "STUDIES",
        ((".", digest(top), digest(closed), owner_history.RELEASES),),
    )
    monkeypatch.setattr(owner_history, "SPENT", 162)

    def extend(prefix):
        content = source(prefix)
        return owner_history.extend(
            tmp_path,
            owner_plan.Catalog(content, expected=digest(content)),
            {"old"},
            {"previous_texts": 100},
        )

    excluded, info = extend("Azalea")
    assert info["count"] == 163 and info["previous_texts"] == 154
    assert len(excluded) == 433 and info["excluded_variants"] == 270
    assert digest(["c", 143]) in excluded
    with pytest.raises(ValueError, match="SOURCE_REUSE"):
        extend("Hibiscus")
    ledger["b"][0]["paid"] = None
    with pytest.raises(ValueError, match="PARENT_INCOMPLETE"):
        extend("Azalea")
