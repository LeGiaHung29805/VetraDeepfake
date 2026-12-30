"""Offline regression checks for a single-use, multi-window experiment."""

import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from . import owner_plan as plan
from . import owner_provider as adapter
from . import owner_series as series
from .latency import runtime
from .pairs import digest, exclusive, read
from .test_owner_plan import source


@pytest.fixture
def series_input(tmp_path, monkeypatch):
    monkeypatch.setattr(series, "NEXT", tmp_path)
    monkeypatch.setattr(plan, "NEXT", tmp_path)
    monkeypatch.setattr(adapter, "HOME", tmp_path)
    monkeypatch.setattr(
        plan.owner_history,
        "extend",
        lambda root, catalog, previous, history: (previous, history),
    )
    monkeypatch.setitem(plan.study.POLICY, "expires", "2099-01-01T00:00:00+00:00")
    monkeypatch.setattr(plan, "history_for", lambda catalog: (set(), {"n": 9}))
    for wave, prefix in zip(
        series.WINDOWS, ("Obsidian", "Rosewood", "Topaz"), strict=True
    ):
        data = source(prefix)
        exclusive(tmp_path / wave / "catalog.json", data)
        labels = {q["code"]: [] for q in data["questions"]}
        exclusive(tmp_path / wave / "referee" / "gold.json", labels)
    return tmp_path


def test_series_is_pinned_before_sending_and_never_reads_gold_live(
    series_input, monkeypatch
):
    root = series_input
    # The synthetic history has no connection to real API spend. Exercise
    # both sides of the cap using this test's own reservation, including a
    # rejection by one micro-USD before the first manifest can be written.
    maximum = sum(
        plan.compile_plan(*plan.batch_inputs(root / wave))["reserved_max"]
        for wave in series.WINDOWS
    )
    assert 0 < maximum < 120000
    monkeypatch.setattr(series, "SPENT", 120000 - maximum + 1)
    with pytest.raises(ValueError, match="SERIES_BUDGET"):
        series.freeze_series()
    assert not (root / "series.json").exists()
    assert not list(root.glob("*/plan.json"))
    monkeypatch.setattr(series, "SPENT", 120000 - maximum)
    series.freeze_series()
    top = read(root / "series.json")
    pin = digest(top)
    assert top["reserved_max"] == top["budget"] == maximum == 120000 - series.SPENT
    assert list(top["pins"]) == list(series.WINDOWS)
    with pytest.raises(ValueError, match="ALREADY_STARTED"):
        series.freeze_series()
    with pytest.raises(ValueError, match="SERIES_LOCKED"):
        plan.freeze()
    with pytest.raises(ValueError, match="SERIES_CHANGED"):
        series.verified(digest({}))
    monkeypatch.setattr(adapter, "validate_release", lambda p: None)
    with pytest.raises(ValueError, match="SERIES_LOCKED"):
        adapter.GeminiOwner(top["pins"][series.WINDOWS[0]])

    def restricted(path):
        assert "referee" not in path.parts
        return read(path)

    monkeypatch.setattr(adapter, "read", restricted)
    monkeypatch.setattr(series, "read", restricted)
    first = adapter.GeminiOwner(pin, wave=series.WINDOWS[0])
    assert first.root == root / series.WINDOWS[0] and first.stopped
    with pytest.raises(FileNotFoundError):
        series.resolve(pin, series.WINDOWS[1])
    data = read(root / series.WINDOWS[2] / "catalog.json")
    data["interfaces"]["DONE"] = "Changed"
    (root / series.WINDOWS[2] / "catalog.json").write_text(
        json.dumps(data), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="CATALOG_DRIFT"):
        series.verified(pin)


@pytest.mark.parametrize("problem", ["halt", "held", "unknown", "missing", "ok"])
def test_wave_must_reconcile_before_next(tmp_path, monkeypatch, problem):
    rows = [
        {
            "state": "SUCCEEDED",
            "paid": 1,
            "step": "EMB",
            "wire": digest(i),
            "data": {"id": str(i), "kind": "LIVE"},
        }
        for i in range(54)
    ]
    expected = {str(i) + "/EMB": {digest(i): 1} for i in range(54)}
    if problem == "unknown":
        rows[-1]["state"] = "UNKNOWN_SENT"
    if problem == "missing":
        rows.pop()
    monkeypatch.setattr(series, "receipts", lambda root, run: rows)
    exclusive(
        tmp_path / "closed.json",
        {
            "receipts": digest(rows),
            "cases": 18,
            "adapter": "GEMINI",
            "outbox": {
                "halt": "HTTP_429" if problem == "halt" else None,
                "held": int(problem == "held"),
                "states": {"SUCCEEDED": 54},
            },
        },
    )
    data = {"run": "closed", "allow": expected}
    if problem == "ok":
        series.require_complete(tmp_path, data)
    else:
        with pytest.raises(ValueError, match="PREDECESSOR_INCOMPLETE"):
            series.require_complete(tmp_path, data)


def test_cross_window_reuse_fails_before_lock(series_input):
    card = read(series_input / series.WINDOWS[1] / "catalog.json")
    card["questions"][0]["text"] = read(
        series_input / series.WINDOWS[0] / "catalog.json"
    )["questions"][0]["text"]
    (series_input / series.WINDOWS[1] / "catalog.json").write_text(
        json.dumps(card), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="SERIES_OVERLAP"):
        series.freeze_series()
    assert not list(series_input.glob("*/plan.json"))


@pytest.fixture
def socket_stub(monkeypatch):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.setenv("VETRA_CONTEXT_LAB", "1")
    conn = Mock(sock=None)
    conn.connect.side_effect = lambda: setattr(conn, "sock", Mock())
    conn.getresponse.return_value = SimpleNamespace(
        status=200, read=lambda limit: b"{}"
    )
    opener = Mock(return_value=conn)
    monkeypatch.setattr(runtime.http.client, "HTTPSConnection", opener)
    # Bypass credentials and real SSL, but keep the production connection lifecycle.
    obj = object.__new__(runtime.Transport)
    obj._credential = None
    obj._conn = None
    obj._context = object()
    return obj, conn, opener


def test_serial_tls_shared_across_embedding_and_selection(socket_stub):
    obj, conn, opener = socket_stub
    order = []

    def before():
        order.append("check")

    def dispatched():
        order.append("send")

    _, a = obj.embed(b"{}", before_send=before, sent=dispatched)
    _, b = obj.generate(
        runtime.LITE, b"{}", False, None, before_send=before, sent=dispatched
    )
    assert order == ["check", "send"] * 2 and not a["reuse"] and b["reuse"]
    assert [q.args[1] for q in conn.request.call_args_list] == [
        f"/v1beta/models/{runtime.EMBED}:embedContent",
        f"/v1beta/models/{runtime.LITE}:generateContent",
    ]
    opener.assert_called_once()
    conn.connect.assert_called_once()
    obj.close()
    conn.close.assert_called_once()


@pytest.mark.parametrize(
    "reason",
    [
        "TIMEOUT",
        "HTTP_429",
        "RESPONSE_LIMIT",
        "SCOPE_CHANGED",
        "CONNECT_DEADLINE",
        "INPUT_LIMIT",
        "LAB_DISABLED",
    ],
)
def test_session_is_not_reattempted(socket_stub, reason, monkeypatch):
    obj, conn, opener = socket_stub
    if reason == "TIMEOUT":
        conn.getresponse.side_effect = TimeoutError()
    if reason == "HTTP_429":
        conn.getresponse.return_value.status = 429
    if reason == "RESPONSE_LIMIT":
        conn.getresponse.return_value.read = lambda _: b"x" * 65537
    if reason == "LAB_DISABLED":
        monkeypatch.setenv("CI", "1")

    def guard():
        if reason == "SCOPE_CHANGED":
            raise runtime.ProviderError(reason)

    with pytest.raises(runtime.ProviderError, match=reason):
        obj.embed(
            b"x" * (8193 if reason == "INPUT_LIMIT" else 1),
            deadline=0 if reason == "CONNECT_DEADLINE" else None,
            before_send=guard,
        )
    assert conn.request.call_count == int(
        reason in {"TIMEOUT", "HTTP_429", "RESPONSE_LIMIT"}
    )
    assert obj._conn is None and opener.call_count <= 1


def test_reserved_lab_folder_cannot_lock_new_plans(tmp_path, monkeypatch):
    root = tmp_path / "final"
    monkeypatch.setattr(series, "NEXT", root)
    with pytest.raises(ValueError, match="CLOSED_COHORT"):
        series.freeze_series()
    assert not root.exists()
    with pytest.raises(ValueError, match="CLOSED_COHORT"):
        series.verified(plan.owner_history.UNSENT_PIN)
    with pytest.raises(ValueError, match="CLOSED_COHORT"):
        series.verified(plan.owner_history.METADATA_ONLY_PIN)
    for _, pin, _, _ in plan.owner_history.STUDIES:
        with pytest.raises(ValueError, match="CLOSED_COHORT"):
            series.verified(pin)
        with pytest.raises(ValueError, match="CLOSED_COHORT"):
            adapter.validate_release(pin)
