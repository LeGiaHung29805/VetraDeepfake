"""OR-A23. Expectations are isolated here, never used as routing inputs."""

import json
from dataclasses import replace

import pytest

from backend.app.jobs.runner import run_once
from backend.app.storage.db import one
from backend.app.vee import auto_inputs, auto_miss, flex, retrieval
from backend.app.vee.bundle import load_bundle
from backend.app.vee.engine import Scope, decide
from backend.app.vee.session import Answer, Issue

from .test_system_monitoring import staff
from .test_vee_local_context import option, send
from .test_vee_monitoring import ops
from .test_vee_session_api import new_uploaded_case, open_session

# profile, rule, question, choice, first card
CASES = {
    "A1": ("OTP", "R01", None, None, None),
    "A2": ("RUSH", "R02", None, None, None),
    "A3": ("RECIPIENT", "R03", "Q04", "YES", None),
    "A4": ("INSTALL_RUSH", "R04", "Q14", "YES", None),
    "B1": ("AGREEMENT", "R06", "Q09", "CHANGED", "K10"),
    "B2": ("QR", "R06", "Q19", "STORE", "K18"),
    "B3": ("INSTALL", "R08", "Q14", "YES", "K40"),
    "B4": ("SCREEN", "R08", "Q15", "YES", "K39"),
    "C1": ("CHECK", "R06", "Q10", "SAME", None),
    "C2": ("AGREEMENT_GAP", "R06", "Q09", "CHANGED", None),
    "C3": ("QR", "R06", "Q19", "REMOTE", None),
    "C4": ("FAMILY", "R06", "Q16", "FAMILY", None),
    "D1": ("INSTALL_GAP", "R08", "Q14", "YES", None),
    "D2": ("SCREEN_GAP", "R08", "Q15", "YES", None),
    "D3": ("RECOVERY", "R07", "Q02", "DEPOSIT", None),
    "D4": ("FORWARD", "R06", "Q05", "FORWARDED", None),
    "E1": ("PRESSURE", "R09", "Q12", None, None),
    "E2": ("MISMATCH", "R10", None, None, None),
    "E3": ("ORIGIN", "R11", "Q05", None, None),
    "E4": ("CONFLICT", "R12", None, None, None),
    "F1": ("EMPTY", "R13", None, None, None),
    "F2": ("QUOTE", "R14", None, None, None),
    "F3": ("ADVANCE", "R05", None, None, None),
    "F4": ("CHECK", "R06", "Q10", "UNREACHABLE", None),
}


def setup_auto(env, flags, profile):
    for name in (
        "V2_SAMPLES",
        "V2_SAMPLE_KB",
        "EXPLAIN_SIMULATION",
        "AUTO_MISS",
        "MONITORING",
        "RISK_SHADOW",
    ):
        flags.setenv("VETRA_VEE_" + name, "1")
    flags.setenv("VETRA_VEE_AUTO_FIXTURE", profile)
    clip = {"OTP": "03", "QUOTE": "02"}.get(profile, "01")
    web, user, rid, path = new_uploaded_case(env, name=f"{clip}-voice.mp4")
    assert run_once(env.worker)
    current = open_session(web, user, path)
    assert current["technical"]["attachment"] == "ATTACHED"
    assert current["explanation"] is None
    return web, user, rid, path, current


def answer(web, user, path, state, code):
    return send(
        web, user, path, state, "answer", issue=state["question"]["issue"], selections=[code]
    )


def _family_contract(env, rid):
    """Q16 FAMILY cannot be issued if both gated cards require that same choice."""
    from backend.app.vee.service import _decode, _latest

    bundle = load_bundle()
    with env.app.begin() as c:
        case = one(c, "SELECT * FROM analysis_requests WHERE request_id=:r", r=rid)
        state = _decode(_latest(c, rid), bundle)
        assert state.open_issue is None and state.asked == 0
        # A counterfactual at the 001/006 boundary only. Never write a fabricated issue.
        projected = replace(
            state, answers=(Answer(Issue(0, "ACT_CONTEXT", "Q16", True), ("FAMILY",)),)
        )
        hit, scope = auto_miss.selection(projected, bundle)
        proof = retrieval.Reader(c, case, True, state.sample_kb_digest).lookup(
            scope, hit.action, hit.rule
        )
        assert hit.rule == "R06" and proof.no_card
        _, data = auto_inputs.payload(projected, scope)
        assert len(flex.validate(data, flex.simulate(data))) == 2
        assert one(c, "SELECT 1 FROM vee_explain_attempts WHERE request_id=:r", r=rid) is None


@pytest.mark.parametrize("label", list(CASES))
def test_scenario(env, monkeypatch, label):
    profile, rule, question, choice, card = CASES[label]
    if label in {"E2", "E4"}:
        hit = decide(load_bundle(), Scope("ACT_CONTEXT", direct=frozenset({profile})))
        assert (hit.rule, hit.action) == (rule, "VERIFY")
        return
    calls = []
    generate = flex.simulate

    def respondent(data):
        calls.append(data)
        result = generate(data)
        if label == "F4":
            output = json.loads(result)
            output["sentences"][1]["text"] = "Bạn cho biết người thân đã phủ nhận."
            return json.dumps(output).encode()
        return result

    monkeypatch.setattr(flex, "simulate", respondent)
    web, user, rid, path, session = setup_auto(env, monkeypatch, profile)
    technical = session["technical"]
    if label in {"A1", "F2"}:
        assert technical["result"]["p1"] == pytest.approx({"A1": 0.08, "F2": 0.96}[label])
    if label == "C4":
        _family_contract(env, rid)
        assert len(calls) == 1
        return
    if label == "E3":
        with env.app.begin() as c:
            assert (
                one(
                    c,
                    "SELECT count(*) AS n FROM vee_monitoring_steps WHERE request_id=:r AND reason='QUESTION_ONLY'",
                    r=rid,
                ).n
                == 1
            )
        assert session["asked_count"] == 1
    if question:
        assert session["question"] and session["question"]["question_id"] == question
    if choice:
        session = answer(web, user, path, session, choice)
    if label in {"B3", "B4"}:
        if label == "B4":
            assert session["knowledge"]["cards"][0]["id"] == "K35"
        opened = send(web, user, path, session, "open_context", **option(session, "Q11"))
        session = answer(web, user, path, opened, "DONE")
    assert session["decision"]["rule"] == rule
    expected = (
        "PAUSE"
        if label.startswith("A") or label == "F3"
        else {"F1": "INSUFFICIENT", "F2": "NO_MATCH"}.get(label, "VERIFY")
    )
    assert session["decision"]["action"] == expected
    if card:
        assert session["knowledge"]["cards"][0]["id"] == card
    if expected == "PAUSE":
        assert not session["question"] and not session["knowledge"]
    should_generate = label[0] in {"C", "D"} or label == "F4"
    assert len(calls) == int(should_generate)
    if should_generate:
        assert session["explanation"] == {"status": "PENDING"}
    final = send(web, user, path, session, "finalize")
    assert final["technical"] == technical and final["state"] == "FINALIZED"
    assert final["decision"] == session["decision"]
    assert len(calls) == int(should_generate)
    if label == "F4":
        assert final["explanation"] == {"status": "FALLBACK", "reason": "INVALID_GROUNDING"}
    elif should_generate:
        assert final["explanation"]["status"] == "READY"
        assert len(final["explanation"]["sentences"]) == 2
    else:
        assert final["explanation"] is None
    with env.app.begin() as c:
        row = one(c, "SELECT * FROM vee_explain_attempts WHERE request_id=:r", r=rid)
        assert bool(row) == should_generate
        if row:
            assert row.dispatched_at and row.received_at and row.fixture == "AUTO_MISS"
            assert (row.used_at is None) == (label == "F4")
        assert not one(
            c,
            "SELECT 1 FROM vee_monitoring_steps WHERE request_id=:r AND context::text LIKE '%SUPPORT_INTRO%'",
            r=rid,
        )

    reloaded = web.get(path).json()
    for key in ("decision", "technical", "explanation", "knowledge", "state"):
        assert reloaded[key] == final[key]
    assert len(calls) == int(should_generate)
    operator, _ = staff(env)
    summary = ops(operator)
    trace = ops(operator, summary["case_traces"][0]["trace_id"])
    assert trace["vee"]["state"] == "FINALIZED"
    assert trace["vee"]["digest"]["latest_rule"] == rule
    assert summary["vee"]["explain"]["reserved"] == int(should_generate)
    assert summary["vee"]["explain"]["provider_calls"] == 0
    assert summary["vee"]["shadow"]["records"] >= 1
    if expected == "PAUSE":
        assert sum(e["reason"] == "PAUSE_SENT" for e in trace["events"] if e["stage"] == "VEE") == 1
    if label == "E3":
        with env.app.begin() as c:
            assert one(
                c,
                "SELECT 1 FROM vee_monitoring_steps WHERE request_id=:r AND reason='QUESTION_ONLY'",
                r=rid,
            )

    if should_generate:
        elapsed = (row.completed_at - row.reserved_at).total_seconds()
        assert 0 <= elapsed < 3
        print(label, "reservation_ms", round(elapsed * 1000, 3), row.status)
