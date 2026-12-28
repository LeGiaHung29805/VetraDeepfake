"""No network, release data, labels or credentials. Only synthetic unit-test contracts."""

import json
from collections import Counter

import pytest

from backend.app.vee.gemini import ProviderError

from . import lite
from .followup import client, methods, run, study
from .followup.score import comparison
from .ledger import Journal, Stop
from .pairs import digest


def frame(text="Nên làm sao bây giờ hả bạn?"):
    return {
        "utterance": text,
        "targets": [
            {
                "index": 0,
                "question": "Q11",
                "operation": "PAY",
                "current": "NOT_STARTED",
                "allowed": ["REPLACE", "RETRACT"],
                "options": ["NOT_STARTED", "PREPARING", "DONE", "UNKNOWN"],
            }
        ],
    }


def test_balanced_schedule_and_locked_baseline():
    keys = [str(i) for i in range(36)]
    schedule = list(study.order(keys))
    assert schedule == list(study.order(keys[::-1]))
    assert len(schedule) == len(set(schedule)) == 72
    assert Counter(name for ref, name in schedule[::2]) == {
        methods.BASE: 18,
        methods.NEW: 18,
    }
    assert all(
        a == b and va != vb for (a, va), (b, vb) in zip(schedule[::2], schedule[1::2])
    )
    f = frame()
    original = methods.request(f, methods.BASE)
    assert original.body == methods.understand(f).body
    old = json.loads(original.body)
    new = json.loads(methods.request(f, methods.NEW).body)
    assert old["generationConfig"] == new["generationConfig"]
    assert old["systemInstruction"] != new["systemInstruction"]
    for prompt in (old, new):
        raw = json.loads(prompt["contents"][0]["parts"][0]["text"])
        assert raw == f or raw == f | {"n": len(f["utterance"])}
    assert old["generationConfig"]["candidateCount"] == 1


@pytest.mark.parametrize(
    "bad",
    [{"gold": "X"}, {"label": "X"}, {"ref": "private"}, {"targets": [], "next": "yes"}],
)
def test_identifiers_or_future_are_never_added_to_prompts(bad):
    for variant in (methods.NEW, methods.BASE):
        with pytest.raises(ValueError):
            methods.request(frame() | bad, variant)


def test_no_secret_or_unsupported_variant():
    with pytest.raises(ValueError, match="UNSAFE_INPUT"):
        methods.request(frame("Mã PIN của tôi là 123456"), methods.NEW)
    with pytest.raises(ValueError, match="BAD_VARIANT"):
        methods.request(frame(), "experimental")


def valid(value):
    return {"state": "SUCCEEDED", "data": {"value": value}}


@pytest.mark.parametrize(
    ("state", "route"),
    [
        ("FAILED", "M2_TRANSPORT"),
        ("UNKNOWN_SENT", "M2_TRANSPORT"),
        ("REJECTED", "M2_REJECTED"),
    ],
)
def test_failure_returns_only_the_current_m2_preview(state, route):
    p = methods.revised(frame("Bây giờ phải làm thế nào ạ?"))
    assert p["intent"] == "FOLLOW_UP"
    assert methods.choose(p, {"state": state, "data": {}}) == (p, route)
    assert methods.choose(p, None) == (p, "M2_DISABLED")


def test_model_cannot_force_writes_or_silence_explicit_questions():
    write = methods.revised(frame("Tôi đã chuyển khoản xong."))
    probe = methods.revised(frame("Mình nên làm gì tiếp đây?"))
    assert write["decision"] == "SUGGEST"
    assert methods.choose(write, valid(write)) == (write, "LITE")
    for change in (
        {"target": 1},
        {"selections": ["PREPARING"]},
        {"polarity": "NEG"},
        {"actor": "OTHER"},
        {"intent": "RETRACT"},
    ):
        assert methods.choose(write, valid(write | change)) == (
            write,
            "M2_UNSUPPORTED_WRITE",
        )
    assert methods.choose(probe, valid(write)) == (probe, "M2_QUESTION")
    assert methods.choose(probe, valid(probe | {"scope": "ASSERTED"})) == (
        probe,
        "M2_SCOPE",
    )
    for line in (
        "Nếu đã chuyển khoản thì sao?",
        "Em nghe bảo “đã chuyển khoản”.",
        "Mẹ tôi đã chuyển tiền rồi.",
    ):
        read = methods.revised(frame(line))
        assert read["decision"] == "READ_ONLY"
        assert methods.choose(read, valid(write)) == (read, "M2_SCOPE")
    sensitive = methods.revised(frame("Số tài khoản của em là 888800"))
    assert methods.choose(sensitive, valid(write)) == (sensitive, "M2_BLOCK")


def tiny_plan(tmp_path, monkeypatch, first):
    monkeypatch.setattr(lite, "ROOT", tmp_path)
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "HOME", tmp_path)
    monkeypatch.setattr(run, "LIMIT", 2)
    monkeypatch.setattr(run, "verify", lambda _: None)
    monkeypatch.setattr(run, "access", lambda _: None)
    monkeypatch.setattr(run, "check_prior", lambda: None)
    monkeypatch.setattr(run.DevJournal, "delay", lambda *args: 0)
    monkeypatch.setenv("VETRA_CONTEXT_VERIFIED_UTC", "unit-test")

    def init(self, pin):
        self.metadata = {"name": "models/" + client.MODEL, "version": client.VERSION}

    sent = []

    def fake(self, body, phases):
        sent.append(body)
        if len(sent) == 1:
            raise ProviderError(first)
        return b'{"candidates":[]}'

    monkeypatch.setattr(client.DevClient, "__init__", init)
    monkeypatch.setattr(client.DevClient, "_fetch", fake)
    slots = []
    tasks = []
    f = frame()
    for v in [methods.BASE, methods.NEW]:
        c = methods.request(f, v)
        slots.append(
            {
                "ref": "row",
                "variant": v,
                "frame": digest(f),
                "wire": run.wire(c.body),
                "hold": run.hold(c),
            }
        )
        tasks.append(c)
    plan = {"run": study.RUN, "slots": slots, "reserve": sum(s["hold"] for s in slots)}
    with Journal(
        tmp_path,
        run=study.RUN,
        pin=digest(plan),
        budget=plan["reserve"],
        generation=2,
        embedding=1,
    ):
        pass
    return (plan, {"row": f}, tasks), sent


def test_real_ledger_resume_skips_a_sent_slot_and_binds_seal(tmp_path, monkeypatch):
    args, sent = tiny_plan(tmp_path, monkeypatch, "HTTP_503")
    with pytest.raises(Stop, match="PROVIDER_STOP"):
        run.execute(*args)
    assert len(sent) == 1
    assert run.execute(*args)["sent_now"] == 1
    assert run.execute(*args)["sent_now"] == 0
    assert len(set(sent)) == 2
    rows, done = run.checked(args[0])
    assert done and [r["state"] for r in rows] == ["FAILED", "REJECTED"]
    for field in (
        {"model": "other"},
        {"version": "other"},
        {"kind": "MOCK"},
        {"access": "PAID"},
        {"variant": "invalid"},
    ):
        with pytest.raises(ValueError, match="BAD_DEV_RECEIPT"):
            run.receipts(args[0], [rows[0] | {"data": rows[0]["data"] | field}])
    with pytest.raises(ValueError, match="BAD_USAGE"):
        run.receipts(args[0], [rows[0] | {"paid": 23}])
    with pytest.raises(Stop, match="BUSY_OR_UNCERTAIN"):
        run.receipts(args[0], [rows[0] | {"state": "IN_FLIGHT"}])
    with pytest.raises(ValueError):
        run.receipts(args[0], rows[::-1])


@pytest.mark.parametrize("reason", ["HTTP_429", "HTTP_401", "HTTP_403", "HTTP_404"])
def test_provider_halt_is_not_a_reason_to_change_keys(tmp_path, monkeypatch, reason):
    params, sent = tiny_plan(tmp_path, monkeypatch, reason)
    for _ in range(2):
        with pytest.raises(Stop, match=reason):
            run.execute(*params)
    assert len(sent) == 1


def test_timeout_is_not_retried_or_priced_as_zero(tmp_path, monkeypatch):
    args, sent = tiny_plan(tmp_path, monkeypatch, "TIMEOUT")
    assert run.execute(*args)["total"] == 2
    assert len(sent) == 2 and sent[0] != sent[1]
    row = run.checked(args[0])[0][0]
    assert row["state"] == "UNKNOWN_SENT" and row["paid"] is None and row["hold"] > 0


def test_revocation_after_send_erases_private_reply(tmp_path, monkeypatch):
    args, sent = tiny_plan(tmp_path, monkeypatch, "TIMEOUT")

    def stop(_):
        if sent:
            raise ValueError("REVOKED")

    monkeypatch.setattr(run, "verify", stop)
    with pytest.raises(Stop, match="REVOKED"):
        run.execute(*args)
    meta, rows = lite.snapshot(study.RUN)
    assert meta["halt"] == "REVOKED" and len(sent) == 1 and rows[0]["data"] == {}


def test_paired_denominators_do_not_drop_missing_or_false_positive_questions():
    base = {"decision": "READ_ONLY", "intent": "NONE"}
    question = {"decision": "READ_ONLY", "intent": "FOLLOW_UP"}
    expected = {"a": base, "b": question, "c": base, "d": question, "e": base}
    predictions = {
        k: dict(expected)
        for k in (
            methods.LOCAL,
            methods.REVISED,
            methods.BASE,
            methods.NEW,
            methods.COMBINED,
        )
    }
    predictions[methods.BASE]["b"] = None
    predictions[methods.NEW]["e"] = question
    m, _, diffs = comparison(
        [list("abcd")], ["e"], list(expected), predictions, expected
    )
    assert m[methods.BASE]["valid"]["d"] == 4 and m[methods.BASE]["all"]["d"] == 5
    assert m[methods.BASE]["all_four"]["n"] == 0
    assert m[methods.NEW]["false_follow"] == 1
    assert (
        m[methods.NEW]["follow_precision"]["n"] == 2
        and m[methods.NEW]["follow_precision"]["d"] == 3
    )
    diff = diffs[methods.NEW + "-" + methods.BASE]
    assert diff["improved"] == diff["regressed"] == 1 and diff["families"] == 2


def test_sensitive_signal_never_returns_a_pending_edit():
    local = methods.revised(frame("Tôi chuyển tiền xong rồi"))
    blocked, route = methods.choose(
        local, valid({"decision": "BLOCK", "reason": "SENSITIVE", "intent": "NONE"})
    )
    assert (
        route == "PRIVACY_BLOCK"
        and blocked["decision"] == "BLOCK"
        and not blocked["selections"]
    )


def test_successful_transport_uses_original_validator_and_redacts_failed_codes(
    tmp_path, monkeypatch
):
    args, _ = tiny_plan(tmp_path, monkeypatch, "TIMEOUT")
    plan, frames, tasks = args
    proposal = {
        "decision": "READ_ONLY",
        "intent": "FOLLOW_UP",
        "reason": "FOLLOW_UP",
        "target": -1,
        "selections": [],
        "support": {"spans": [], "targets": []},
        "reading": {
            "actor": "UNRESOLVED",
            "kind": "OTHER",
            "polarity": "UNCERTAIN",
            "scope": "QUESTION",
        },
    }

    def reply(*args):
        return json.dumps(
            {
                "modelVersion": client.MODEL,
                "usageMetadata": {"promptTokenCount": 20, "totalTokenCount": 30},
                "candidates": [
                    {
                        "finishReason": "STOP",
                        "content": {"parts": [{"text": json.dumps(proposal)}]},
                    }
                ],
            }
        ).encode()

    monkeypatch.setattr(client.DevClient, "_fetch", reply)
    obj = client.DevClient(digest(plan))
    triplet = plan["slots"][0], tasks[0], frames["row"]
    status, info, paid = obj.collect(*triplet)
    assert status == "SUCCEEDED" and info["value"]["intent"] == "FOLLOW_UP"
    assert paid == client.price(20, 10)
    proposal["target"] = 0
    status, info, _ = obj.collect(*triplet)
    assert status == "REJECTED" and info["detail"] == "EXTRA_TARGET"
    assert "value" not in info and "utterance" not in str(info)


def test_readonly_assistance_survives_when_no_target_is_editable():
    f = {"utterance": "Em xin hướng dẫn kế tiếp với ạ", "targets": []}
    same = methods.revised(f)
    assert same["intent"] == "FOLLOW_UP"
    assert methods.choose(same, valid(same))[1] == "LITE"
    assert methods.choose(same, {"state": "FAILED", "data": {}}) == (
        same,
        "M2_TRANSPORT",
    )


def test_cannot_infer_active_operation_from_a_provider_question():
    unknown = frame("Vậy tôi có nên cài app tiếp không ạ?")
    denied = frame("Thế giờ mình có nên chia sẻ màn hình nữa ko?")
    denied["targets"][0].update(
        question="Q15", operation=None, current="NO", options=["YES", "NO", "UNKNOWN"]
    )
    question = valid(methods.revised(frame("Giờ tôi cần làm gì?")))
    different = frame("Vậy giờ em nên đọc mã nữa không?")
    different["targets"][0].update(
        question="Q01",
        operation=None,
        current="SELF",
        options=["READ", "SEND", "SELF", "NONE", "UNKNOWN"],
    )
    for f in [unknown, denied, different, frame("Anh tôi cần làm gì tiếp?")]:
        locked = methods.revised(f)
        assert locked["decision"] == "READ_ONLY" and locked["intent"] == "NONE"
        assert methods.choose(locked, question) == (locked, "M2_SCOPE")


def test_sealed_recount_refuses_revoked_permission(tmp_path, monkeypatch):
    from .followup import offline

    monkeypatch.setattr(offline, "ROOT", tmp_path)
    monkeypatch.setattr(offline, "rights", lambda grant, purpose: None)
    (tmp_path / "STOP").touch()
    with pytest.raises(ValueError, match="REVOKED"):
        offline.archive()


def test_offline_evaluation_requires_the_same_frame_and_never_sends(monkeypatch):
    from .followup import offline

    def stop(*a, **kwargs):
        pytest.fail("network access or label input")

    monkeypatch.setattr(client.DevClient, "__init__", stop)
    monkeypatch.setattr(offline, "read", stop)
    f = frame("Vui lòng cho em xin lời khuyên ạ")
    row = {"state": "FAILED", "data": {"frame": digest(f)}}
    result, routes = offline.evaluate({"i": f}, {("i", methods.NEW): row})
    assert result[methods.REVISED] == result[methods.COMBINED]
    assert result[methods.REVISED]["i"]["intent"] == "FOLLOW_UP"
    assert routes == {"i": "M2_TRANSPORT"}
    other = frame("Em phải làm thế nào bây giờ?")
    with pytest.raises(ValueError, match="WRONG_FRAME"):
        offline.evaluate({"i": other}, {("i", methods.NEW): row})


@pytest.mark.parametrize(
    "bad", ["plan", "complete", "receipt", "score", "local", "labels", "seal", None]
)
def test_closed_dev_evidence_cannot_be_substituted(tmp_path, monkeypatch, bad):
    from .followup import offline

    plan = {"rights": offline.POLICY, "inputs": "synthetic"}
    pin = digest(plan)
    local = {"pin": pin}
    seal = {"pin": pin, "receipt": digest(local)}
    labels = {"labels": []}
    rows = [{"state": "SUCCEEDED"}]
    score = {"calls": digest(rows), "plan": pin, "local": digest(local)}
    # Freeze commitments before the mutation.
    monkeypatch.setattr(offline, "HOME", tmp_path)
    monkeypatch.setattr(offline, "PLAN", pin)
    monkeypatch.setattr(offline, "SCORE", digest(score))
    monkeypatch.setattr(offline, "GOLD", digest(labels))
    monkeypatch.setattr(offline, "LABELS", tmp_path / "labels.json")
    monkeypatch.setattr(offline, "ORIGINAL", tmp_path / "score.json")
    monkeypatch.setattr(offline, "access_local", lambda: None)
    monkeypatch.setattr(offline, "check_prior", lambda: None)
    monkeypatch.setattr(offline, "checked", lambda _: (rows, bad != "complete"))
    monkeypatch.setattr(offline, "receipts", lambda p, r: r)
    monkeypatch.setattr(offline, "dataset", dict)
    if bad == "receipt":
        rows[0]["state"] = "FAILED"
    for tag, name, value in [
        ("plan", "plan.json", plan),
        ("score", "score.json", score),
        ("local", "local.json", local),
        ("seal", "local-seal.json", seal),
        ("labels", "labels.json", labels),
    ]:
        (tmp_path / name).write_text(
            json.dumps({} if bad == tag else value), encoding="utf8"
        )
    if bad:
        with pytest.raises(
            ValueError,
            match="PLAN_CHANGED|NOT_COMPLETE|SCORE_CHANGED|BAD_LOCAL|LABEL_CHANGE",
        ):
            offline.archive()
    else:
        assert offline.archive() == (plan, {}, local, score, rows)


def test_command_on_sealed_run_has_no_send_path(tmp_path, monkeypatch, capsys):
    import sys

    from .followup import __main__ as cli

    (tmp_path / "completed.json").touch()
    monkeypatch.setattr(cli, "HOME", tmp_path)
    monkeypatch.setattr(cli, "archive", lambda: ({}, {}, {}, {}, {}))
    monkeypatch.setattr(cli, "load", lambda: pytest.fail("must not rebuild requests"))
    monkeypatch.setattr(cli, "execute", lambda *a: pytest.fail("must not send"))
    monkeypatch.setattr(sys, "argv", ["run", "execute", "--only-unsent"])
    assert cli.main() == 0
    assert json.loads(capsys.readouterr().out) == {
        "event": "ALREADY_COMPLETE",
        "sent_now": 0,
    }
    monkeypatch.setattr(sys, "argv", ["run", "execute"])
    assert cli.main() == 2
    assert json.loads(capsys.readouterr().out)["reason"] == "UNSENT_ONLY"
