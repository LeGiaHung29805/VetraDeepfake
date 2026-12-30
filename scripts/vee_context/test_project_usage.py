"""Offline accounting. Only Studio usage verified after the reporting lag may be reconciled."""

from datetime import UTC, datetime, timedelta

import pytest

from .ledger import Journal, Stop
from .pairs import digest


def open_lab(root, name="case-study"):
    return Journal(
        root, run=name, pin="c" * 64, budget=100000, generation=74, embedding=68
    )


@pytest.fixture()
def usage(tmp_path, monkeypatch):
    from . import ledger

    class Fixed(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 28, 6, tzinfo=UTC)

    monkeypatch.setattr(ledger, "datetime", Fixed)
    monkeypatch.setenv("VETRA_CONTEXT_PROJECT", "study")
    with open_lab(tmp_path) as db:
        for i in range(20):
            key = digest(["request", i])
            db.begin(key, "G1", 1, digest(i))
            data = {
                "kind": "LIVE",
                "access": "FREE",
                "verified_utc": f"2026-12-28T0{i // 8 + 1}:00:00+00:00",
            }
            db.end(key, "UNKNOWN_SENT", data, None)
            db.db.execute(
                "UPDATE calls SET sent='2026-12-28 04:00:00',done='2026-12-28 04:00:01' WHERE task=?",
                [key],
            )
        yield (
            db,
            {
                "checked": datetime(2026, 12, 28, 5, 55, tzinfo=UTC),
                "generation": 8,
                "embedding": 644,
                "previous_checks": ["2026-12-28T01:00:00+00:00"],
                "anchor": digest(db.rows()),
            },
        )


def test_project_quota_preserves_global_totals_and_survives_restart(usage, tmp_path):
    db, evidence = usage
    old = db.status()
    assert db.free_day("G1")["used"] == 20
    db.reconcile(**evidence)
    assert db.free_day("G1")["used"] == 8
    assert db.free_day("EMB")["used"] == 644
    assert db.status() == old
    assert digest(db.rows()) == evidence["anchor"]
    with open_lab(tmp_path) as resumed:
        assert resumed.free_day("G1")["used"] == 8
        with pytest.raises(Stop, match="ALREADY_SENT"):
            resumed.begin(digest("new-id"), "G1", 1, digest(0), free=True)
        for i in range(12):
            key = digest(["different", i])
            resumed.begin(key, "G1", 1, digest([i]), free=True)
            resumed.end(key, "FAILED", {"error": "HTTP_503"}, None)
            resumed.db.execute(
                "UPDATE calls SET sent='2026-12-28 05:59:00' WHERE task=?", (key,)
            )
        assert db.free_day("G4a")["used"] == 20
        with pytest.raises(Stop, match="FREE_DAY_LIMIT"):
            db.begin(digest("stop"), "G1", 1, digest("over"), free=True)
        assert db.status()["generation"] == 32
        assert db.status()["held"] == 32
        assert db.free_day("G1", datetime(2026, 12, 28, 8, tzinfo=UTC))["used"] == 0


def test_snapshot_cannot_be_replaced_or_reused_by_other_projects(
    usage, tmp_path, monkeypatch
):
    db, evidence = usage
    db.reconcile(**(evidence | {"generation": 14}))
    assert db.free_day("G2")["used"] == 14
    with pytest.raises(Stop, match="QUOTA_ALREADY_LOCKED"):
        db.reconcile(**evidence)
    with open_lab(tmp_path, "second-run") as second:
        assert second.free_day("G1")["used"] >= 20
    monkeypatch.setenv("VETRA_CONTEXT_PROJECT", "other")
    with pytest.raises(Stop, match="PROJECT_MISMATCH"):
        db.free_day("G1")
    monkeypatch.delenv("VETRA_CONTEXT_PROJECT")
    with pytest.raises(Stop, match="PROJECT_MISMATCH"):
        db.free_day("G1")


@pytest.mark.parametrize(
    "bad",
    [
        {"generation": 7},
        {"generation": 21},
        {"embedding": 1001},
        {"generation": True},
        {"previous_checks": []},
        {"previous_checks": ["no-match"]},
        {"anchor": "0" * 64},
    ],
)
def test_unverified_or_inconsistent_usage_cannot_release_calls(usage, bad):
    db, evidence = usage
    with pytest.raises(Stop):
        db.reconcile(**(evidence | bad))
    assert db.free_day("G1")["used"] == 20


def test_snapshot_requires_recent_day_and_quiet_window(usage):
    db, evidence = usage
    for d in (timedelta(hours=-1), timedelta(seconds=301), timedelta(days=-1)):
        with pytest.raises(Stop):
            db.reconcile(**(evidence | {"checked": evidence["checked"] + d}))
    db.db.execute("UPDATE calls SET done='2026-12-28 05:54:00' WHERE rowid=1")
    with pytest.raises(Stop):
        db.reconcile(**(evidence | {"anchor": digest(db.rows())}))
    assert db.free_day("G1")["used"] == 20


def test_snapshot_never_clears_provider_halt(usage):
    db, evidence = usage
    db.db.execute("UPDATE runs SET halt='HTTP_429'")
    with pytest.raises(Stop, match="HTTP_429"):
        db.reconcile(**evidence)
    with pytest.raises(Stop, match="HTTP_429"):
        db.begin(digest("stop"), "G1", 1, digest("over"), free=True)


def test_legacy_receipt_corruption_blocks_resume(usage, tmp_path):
    db, evidence = usage
    db.reconcile(**evidence)
    db.db.execute("UPDATE calls SET hold=hold+1 WHERE rowid=1")
    with (
        open_lab(tmp_path) as resumed,
        pytest.raises(Stop, match="INVALID_USAGE_RECEIPTS"),
    ):
        resumed.free_day("G1")


def test_only_registered_quota_upgrade_can_use_old_plan(monkeypatch):
    from pathlib import Path

    from . import experiment, run
    from .pairs import read

    release = read(Path(experiment.__file__).with_name("quota-release.json"))
    old = release["before"]
    plan = {"implementation": old, "manifest": {"config": experiment.config(old)}}
    monkeypatch.setattr(run, "implementation", lambda: release["after"])
    assert run.compatible(plan, "gemini")
    assert not run.compatible(plan, "local")
    assert not run.compatible(plan | {"manifest": {"config": "0" * 64}}, "gemini")
    monkeypatch.setattr(run, "implementation", lambda: "f" * 64)
    assert not run.compatible(plan, "gemini")
    assert not experiment.quota_parent("f" * 64)
