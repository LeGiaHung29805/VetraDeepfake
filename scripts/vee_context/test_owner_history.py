"""Closed-run guard. Temporary forged LEDGER fixtures never call providers."""

import pytest

from . import owner_history, owner_plan, owner_provider, owner_series
from .pairs import digest, exclusive
from .test_owner_plan import source


def test_closed_study_cannot_access_network_or_credentials(monkeypatch):
    monkeypatch.setattr(
        owner_provider, "read", lambda p: pytest.fail("opened closed study")
    )
    monkeypatch.setattr(
        owner_series, "read", lambda p: pytest.fail("reopened closed series")
    )
    for _, pin, _, groups in owner_history.STUDIES:
        with pytest.raises(ValueError, match="CLOSED_COHORT"):
            owner_series.verified(pin)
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


def test_interrupted_index_blocks_all_three_windows_and_retains_hold(
    tmp_path, monkeypatch
):
    pins = {}
    ledgers = []
    for i, (wave, topic) in enumerate(
        zip(("r", "s", "t"), ("Reed", "Sage", "Timber"), strict=True)
    ):
        data = source(topic)
        keys = [digest([wave, j]) for j in range(144)]
        plan = {
            "run": wave,
            "catalog": digest(data),
            "allow": {"test": dict.fromkeys(keys, 1)},
        }
        exclusive(tmp_path / wave / "plan.json", plan)
        exclusive(tmp_path / wave / "catalog.json", data)
        pins[wave] = digest(plan)
        if not i:
            ledgers = [
                {"step": "EMB", "state": "SUCCEEDED", "wire": k, "paid": 2}
                for k in keys[:3]
            ]
            ledgers.append(
                {
                    "step": "EMB",
                    "state": "REJECTED",
                    "wire": keys[3],
                    "paid": None,
                    "hold": 7,
                    "data": {"error": "HTTP_503"},
                }
            )
    top = {"pins": pins}
    pin = digest(top)
    started = {"pin": pins["r"]}
    exclusive(tmp_path / "series.json", top)
    exclusive(tmp_path / "started.json", {"pin": pin})
    exclusive(tmp_path / "r" / "started.json", started)
    seal = digest({"pin": pin, "started": started, "ledger": ledgers})
    monkeypatch.setattr(
        owner_history,
        "receipts",
        lambda p, w: ledgers if w == "r" else pytest.fail("untouched"),
    )
    monkeypatch.setattr(owner_history, "STOPPED_PIN", pin)
    monkeypatch.setattr(owner_history, "STUDIES", ((".", pin, seal, ("r", "s", "t")),))
    monkeypatch.setattr(owner_history, "SPENT", 13)

    def exclude(topic):
        data = source(topic)
        catalog = owner_plan.Catalog(data, expected=digest(data))
        return owner_history.extend(tmp_path, catalog, set(), {"previous_texts": 0})

    blocked, info = exclude("Marigold")
    assert len(blocked) == 432 and info["count"] == 4
    assert info["spent"] == 13 and info["excluded_variants"] == 428
    assert info["previous_texts"] == 54 and digest(["t", 143]) in blocked
    with pytest.raises(ValueError, match="SOURCE_REUSE"):
        exclude("Timber")
    ledgers[-1]["paid"] = 0
    with pytest.raises(ValueError, match="STOPPED_CHANGED"):
        exclude("Marigold")
    ledgers[-1]["paid"] = None
    exclusive(tmp_path / "s" / "started.json", {"pin": pins["s"]})
    with pytest.raises(ValueError, match="STOPPED_CHANGED"):
        exclude("Marigold")
