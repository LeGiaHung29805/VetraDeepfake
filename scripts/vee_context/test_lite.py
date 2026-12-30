"""Network-free checks for the model switch. Fixtures never use a live outbox."""

import json
from datetime import UTC, datetime

import pytest

from backend.app.vee.gemini import ProviderError

from . import lite
from .ledger import Journal, Stop
from .lesson import Call
from .lite import client
from .pairs import digest


def batch():
    steps = ["G1"] * 32 + ["G2"] * 8 + ["G4a"] * 8 + ["G4b"] * 4 + ["G1"] * 16
    tasks = [
        (j // 2, j % 2, Call(step, str(k).encode(), dict, digest(k)))
        for k, step in enumerate(steps)
        for j in [k if k < 52 else k - 36]
    ]
    prior = [{"wire": digest(["emb", i]), "step": "EMB"} for i in range(62)] + [
        {"wire": c.wire, "step": c.step} for _, _, c in tasks[:52]
    ]
    for row in prior:
        row.update(state="UNKNOWN_SENT", done="yesterday")
    return tasks, prior


def test_only_untouched_complete_pairs_can_change_model():
    tasks, prior = batch()
    tail = lite.unfinished(tasks, prior)
    assert tail == tasks[52:]
    assert len({t[0] // 2 for t in tail}) == 4
    assert all(c.wire != client.wire(c.body) for _, _, c in tail)


@pytest.mark.parametrize(
    "case",
    ["inflight", "reordered", "extra", "missing", "repeat", "wrong_turn", "other_step"],
)
def test_partial_or_changed_parent_is_closed(case):
    tasks, prior = batch()
    i, n, c = tasks[-1]
    if case == "inflight":
        prior[-1]["state"] = "IN_FLIGHT"
    if case == "reordered":
        prior[-2:] = reversed(prior[-2:])
    if case == "extra":
        prior.append(dict(prior[-1]))
    if case == "missing":
        prior.pop()
    if case == "repeat":
        tasks[-1] = tasks[-2]
    if case == "wrong_turn":
        tasks[-1] = (i, 2, c)
    if case == "other_step":
        tasks[-1] = (i, n, Call("G2", c.body, dict, c.key))
    with pytest.raises(ValueError):
        lite.unfinished(tasks, prior)


def test_lite_reference_price_and_size():
    assert client.price(1_000_000, 1_000_000) == 2_800_000
    assert client.price(1, 1) == 3
    assert client.price(1, None) is None
    with pytest.raises(ValueError):
        client.price(-1, 4)
    with pytest.raises(ValueError):
        client.hold(Call("G2", b"1", dict, "x"))


def test_access_closed_by_default_and_in_ci(monkeypatch):
    monkeypatch.delenv("VETRA_CONTEXT_VERIFIED_UTC", raising=False)
    with pytest.raises(Stop, match="BILLING_UNKNOWN"):
        client.access("pin")
    for name, v in {
        "CI": "1",
        "VETRA_CONTEXT_TIER": "FREE",
        "VETRA_CONTEXT_VERIFIED_UTC": datetime.now(UTC).isoformat(),
        "VETRA_CONTEXT_VERIFIED_SUFFIX": "test",
        "VETRA_CONTEXT_APPROVED_MANIFEST": "pin",
        "VETRA_CONTEXT_LAB": "1",
        "VETRA_GEMINI_MODEL": client.MODEL,
    }.items():
        monkeypatch.setenv(name, v)
    with pytest.raises(Stop, match="LAB_DISABLED"):
        client.access("pin")


def test_wrong_version_or_method_cannot_start():
    model = {
        "name": "models/" + client.MODEL,
        "version": client.VERSION,
        "supportedGenerationMethods": ["generateContent"],
    }
    assert client.verify_model(model)["version"] == client.VERSION
    for change in (
        {"version": "changed"},
        {"supportedGenerationMethods": []},
        {"name": "models/other"},
    ):
        with pytest.raises(ValueError, match="MODEL_DRIFT"):
            client.verify_model(model | change)


def fixture_run(tmp_path, monkeypatch):
    tasks = lite.unfinished(*batch())
    parent = "spec-pilot"
    with Journal(
        tmp_path, run=parent, pin=digest(parent), budget=1000, generation=2, embedding=1
    ) as db:
        db.begin(digest("original"), "G1", 40, digest("old"))
        db.end(digest("original"), "UNKNOWN_SENT", {"error": "TIMEOUT"}, None)
        anchor = digest(db.rows())
    slots = [
        {"source": c.wire, "wire": client.wire(c.body), "hold": client.hold(c)}
        for _, _, c in tasks
    ]
    plan = {
        "parent": parent,
        "run": parent + "-lite",
        "release": digest(parent),
        "anchor": anchor,
        "profile": client.TERMS,
        "slots": slots,
        "reserve_micro_usd": sum(s["hold"] for s in slots),
    }
    monkeypatch.setattr(lite, "ROOT", tmp_path)
    monkeypatch.setattr(lite, "build", lambda name: (plan,))
    monkeypatch.setattr(lite, "access", lambda pin: None)
    monkeypatch.setattr(lite.LiteJournal, "delay", lambda *a: 0)
    monkeypatch.setenv("VETRA_CONTEXT_VERIFIED_UTC", datetime.now(UTC).isoformat())
    lite.write_once(tmp_path / "runs" / plan["run"] / "plan.json", plan)
    return plan, tasks


def simulator(monkeypatch, first):
    sent = []

    def setup(self, pin):
        self.metadata = {"name": "models/" + client.MODEL, "version": client.VERSION}

    def reject(self, body):
        sent.append(body)
        if len(sent) == 1:
            raise ProviderError(first)
        return json.dumps({"candidates": []}).encode()

    monkeypatch.setattr(client.Client, "__init__", setup)
    monkeypatch.setattr(client.Client, "_request", reject)
    return sent


def test_transient_fault_resumes_on_next_slot_then_seals(tmp_path, monkeypatch):
    plan, tasks = fixture_run(tmp_path, monkeypatch)
    sent = simulator(monkeypatch, "HTTP_503")
    with pytest.raises(Stop, match="PROVIDER_STOP"):
        lite.execute(plan, tasks)
    assert len(sent) == 1
    assert lite.execute(plan, tasks)["sent_now"] == 15
    assert lite.execute(plan, tasks)["sent_now"] == 0
    assert sent == [c.body for _, _, c in tasks]
    meta, receipts = lite.snapshot(plan["parent"])
    assert digest(receipts) == plan["anchor"]
    assert meta["halt"] == lite.TRANSFER
    with (
        Journal(
            tmp_path,
            run=plan["parent"],
            pin=plan["release"],
            budget=1000,
            generation=2,
            embedding=1,
        ) as db,
        pytest.raises(Stop, match=lite.TRANSFER),
    ):
        db.begin(digest(100), "G1", 1, digest(101))


@pytest.mark.parametrize("error", ["HTTP_429", "HTTP_403", "HTTP_401"])
def test_halt_survives_restart(tmp_path, monkeypatch, error):
    plan, tasks = fixture_run(tmp_path, monkeypatch)
    sent = simulator(monkeypatch, error)
    for _ in range(2):
        with pytest.raises(Stop, match=error):
            lite.execute(plan, tasks)
    assert len(sent) == 1
    assert lite.snapshot(plan["run"])[0]["halt"] == error


def test_uncertain_call_charges_lite_only_and_never_reissues(tmp_path, monkeypatch):
    plan, tasks = fixture_run(tmp_path, monkeypatch)
    sent = simulator(monkeypatch, "TIMEOUT")
    assert lite.execute(plan, tasks)["sent_now"] == 16
    with lite.LiteJournal(
        tmp_path,
        run=plan["run"],
        pin=digest(plan),
        budget=plan["reserve_micro_usd"],
        generation=16,
        embedding=1,
    ) as db:
        assert db.status()["held"] == plan["reserve_micro_usd"]
        assert db.free_day("G1")["used"] == 16
        assert db.rows()[0]["state"] == "UNKNOWN_SENT"
        with pytest.raises(Stop, match="FREE_DAY_LIMIT"):
            db.begin(digest(999), "G1", 20, digest(998), free=True)
    assert len(set(sent)) == 16


def test_mixed_receipts_and_inflight_are_never_scoreable(tmp_path, monkeypatch):
    plan, tasks = fixture_run(tmp_path, monkeypatch)
    simulator(monkeypatch, "TIMEOUT")
    lite.execute(plan, tasks)
    _, rows = lite.snapshot(plan["run"])
    with pytest.raises(Stop, match="BUSY_OR_UNCERTAIN"):
        lite.checked_rows(plan, [rows[0] | {"state": "IN_FLIGHT"}])
    for change in (
        {"kind": "MOCK"},
        {"version": "other"},
        {"access": "PAID"},
        {"original_slot": "wrong"},
    ):
        with pytest.raises(ValueError, match="BAD_LITE_RECEIPT"):
            lite.checked_rows(plan, [rows[0] | {"data": rows[0]["data"] | change}])
    with pytest.raises(ValueError, match="BAD_LITE_RECEIPT"):
        lite.checked_rows(plan, rows[::-1])
    with pytest.raises(ValueError, match="BAD_USAGE"):
        lite.checked_rows(plan, [rows[0] | {"paid": 5}])


def test_valid_reply_is_still_subject_to_the_original_span_validator(
    tmp_path, monkeypatch
):
    plan, tasks = fixture_run(tmp_path, monkeypatch)
    simulator(monkeypatch, "TIMEOUT")
    payload = {
        "decision": "BLOCK",
        "intent": "NONE",
        "target": 0,
        "selections": [],
        "reading": {
            "actor": "UNRESOLVED",
            "kind": "OTHER",
            "polarity": "UNCERTAIN",
            "scope": "QUESTION",
        },
        "support": {"spans": [], "targets": []},
        "reason": "UNSUPPORTED",
    }
    response = {
        "candidates": [
            {
                "finishReason": "STOP",
                "content": {"parts": [{"text": json.dumps(payload)}]},
            }
        ],
        "modelVersion": client.MODEL,
        "usageMetadata": {
            "promptTokenCount": 10,
            "totalTokenCount": 21,
            "candidatesTokenCount": 11,
        },
    }
    monkeypatch.setattr(
        client.Client, "_request", lambda self, body: json.dumps(response).encode()
    )
    mock_client = client.Client(digest(plan))
    call = tasks[0][2]
    state, info, paid = mock_client.collect(call)
    assert (state, info["value"], paid) == ("SUCCEEDED", payload, client.price(10, 11))

    def invalid(value):
        raise ValueError("BAD_SPAN")

    state, info, paid = mock_client.collect(Call("G1", call.body, invalid, call.key))
    assert state == "REJECTED" and info["error"] == "BAD_SPAN"
    assert "value" not in info and paid == client.price(10, 11)


def test_parent_mutation_blocks_handoff_before_dispatch(tmp_path, monkeypatch):
    plan, tasks = fixture_run(tmp_path, monkeypatch)
    sent = simulator(monkeypatch, "TIMEOUT")
    with Journal(
        tmp_path,
        run=plan["parent"],
        pin=plan["release"],
        budget=1000,
        generation=2,
        embedding=1,
    ) as db:
        db.begin(digest(100), "G1", 1, digest(101))
    with pytest.raises(ValueError, match="PARENT_CHANGED"):
        lite.execute(plan, tasks)
    assert not sent
    assert not lite.snapshot(plan["parent"])[0]["halt"]
