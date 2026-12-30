"""Follow one synthetic upload through context V2, Rule, KB, Shadow and operator 008.

This suite exercises the real HTTP handlers with a local worker. The gap branch is
the local FLEX simulation only. Neither branch permits a Gemini request.
"""

import pytest

from backend.app.jobs.runner import run_once
from backend.app.storage.db import one

from .test_system_monitoring import staff
from .test_vee_context_preview import preview
from .test_vee_local_context import send
from .test_vee_memory import enable
from .test_vee_monitoring import flags, ops
from .test_vee_revision import confirm, progress, text
from .test_vee_session_api import auth_headers, cmd_payload, new_uploaded_case, open_session


@pytest.mark.parametrize("label", ["SCREEN", "SCREEN_GAP"])
def test_screen_pipeline(env, monkeypatch, label):
    flags(monkeypatch)
    enable(monkeypatch)
    monkeypatch.setenv("VETRA_VEE_AUTO_MISS", "1")
    monkeypatch.setenv("VETRA_VEE_AUTO_FIXTURE", label)
    monkeypatch.setenv("VETRA_VEE_EXPLAIN_PROVIDER", "local")
    owner, user, rid, path = new_uploaded_case(env)
    start = open_session(owner, user, path, "SCREEN")
    assert start["technical"]["attachment"] == "PENDING"
    assert start["question"]["question_id"] == "Q15"
    assert start["decision"]["rule"] == "R13"

    # Capture the trace while the technical result is still pending.
    operator, _ = staff(env)
    (case,) = ops(operator)["case_traces"]
    tid = case["trace_id"]
    assert run_once(env.worker)
    current = owner.get(path).json()
    assert current["technical"]["attachment"] == "ATTACHED"
    assert current["version"] == start["version"] and current["decision"] == start["decision"]
    request = "Họ bảo mình chia sẻ màn hình."
    proposal = text(owner, user, path, current, request)
    assert proposal["selections"] == ["YES"]
    first = confirm(owner, user, path, current, proposal)
    assert first["decision"]["rule"] == "R08" and first["decision"]["action"] == "VERIFY"
    preview(owner, user, path, current, text=request, status=409)
    gap = label == "SCREEN_GAP"
    if gap:
        assert first["explanation"] == {"status": "PENDING"}
        assert not (first["knowledge"] or {}).get("cards")
        latest = first
    else:
        assert first["knowledge"]["cards"][0]["id"] == "K35"
        opened = progress(owner, user, path, first)
        assert opened["question"]["question_id"] == "Q11"
        done = text(owner, user, path, opened, "Mình chia sẻ xong rồi.")
        assert done["selections"] == ["DONE"]
        latest = confirm(owner, user, path, opened, done)
        assert latest["knowledge"]["cards"][0]["id"] == "K39"
        assert latest["context"]["revision"] > first["context"]["revision"]
        assert latest["decision"] == first["decision"]

    # A repeated finalization is a read of the same accepted transition.
    payload = cmd_payload(latest, "finalize")
    headers = auth_headers(user)
    for _ in range(2):
        response = owner.post(path + "/commands", json=payload, headers=headers)
        assert response.status_code == 200
        final = response.json()
        assert final["state"] == "FINALIZED" and final["version"] == latest["version"] + 1
        assert final["technical"] == current["technical"] and final["decision"] == first["decision"]
        assert final["context"]["revision"] == latest["context"]["revision"]
        if gap:
            assert final["explanation"]["status"] == "READY"
        else:
            assert final["explanation"] is None
    assert (
        send(
            owner,
            user,
            path,
            final,
            "retract",
            issue=0,
            binding=final["context"]["binding"],
            expected=409,
        )["code"]
        == "VEE_FINALIZED"
    )

    report = ops(operator, protocol="V2", vee_state="FINALIZED")
    assert [c["trace_id"] for c in report["case_traces"]] == [tid]
    summary = report["vee"]
    assert summary["sessions"] == summary["finalizations"] == summary["finalized_cases"] == 1
    assert summary["explain"]["reserved"] == int(gap)
    assert summary["explain"]["provider_calls"] == 0
    assert summary["shadow"]["records"] >= 2
    assert ops(operator, synthetic=False)["vee"]["sessions"] == 0
    trace = ops(operator, tid)
    assert trace["vee"]["state"] == "FINALIZED"
    digest = trace["vee"]["digest"]
    assert digest["first_rule"] == "R13" and digest["latest_rule"] == "R08"
    assert digest["replayed"]
    events = [e["reason"] for e in trace["events"] if e["stage"] == "VEE"]
    assert events.count("FINALIZED") == 1
    assert events.count("RESERVED") == events.count("DISPATCHED") == int(gap)
    assert events.count("SAVED") == summary["shadow"]["records"]
    assert events.index("ISSUED") < events.index("ANSWERED") < events.index("FINALIZED")
    if gap:
        assert "NO_CARD" in events and "ACCEPTED" in events
    else:
        # The digest only advertises active questions and the latest card.
        # Self-opened questions and the prior card live on the timeline.
        assert digest["questions"] == ["Q15"] and digest["cards"] == ["K39"]
        steps = [e for e in trace["events"] if e["stage"] == "VEE"]
        issued = [e["context"] for e in steps if e["reason"] == "ISSUED"]
        assert [(e["question_id"], e["active"]) for e in issued] == [("Q15", True), ("Q11", False)]
        assert [e["context"]["cards"] for e in steps if e["reason"] == "PRIMARY_ELIGIBLE"] == [
            ["K35"],
            ["K39"],
        ]
        q = summary["questions"]
        assert q["issued"] == q["answered"] == q["context_issued"] == q["context_answered"] == 1
    with env.app.begin() as c:
        count = one(c, "SELECT count(*) AS n FROM vee_explain_attempts WHERE request_id=:r", r=rid)
        assert count.n == int(gap)
    for secret in (rid, request, current["context"]["binding"], "selections", "SUPPORT_INTRO"):
        assert secret not in str(trace)


@pytest.mark.parametrize("label", ["EDIT", "RETRACT"])
def test_screen_questions_are_read_only_at_the_owner_boundary(env, monkeypatch, label):
    """A question about the UI cannot confirm, retract, or replace a fact."""
    flags(monkeypatch)
    enable(monkeypatch)
    monkeypatch.setenv("VETRA_VEE_AUTO_MISS", "0")
    owner, user, rid, path = new_uploaded_case(env)
    assert run_once(env.worker)
    start = open_session(owner, user, path, "SCREEN")
    first = confirm(
        owner, user, path, start, text(owner, user, path, start, "Họ bảo mình chia sẻ màn hình.")
    )

    def check(snapshot, line):
        draft = preview(owner, user, path, snapshot, text=line)
        assert draft["decision"] == "READ_ONLY"
        assert not draft["selections"] and draft["impact"] is None
        assert not any(key in draft for key in ("knowledge", "explanation", "cards"))
        latest = owner.get(path).json()
        for key in (
            "context",
            "version",
            "answers",
            "technical",
            "decision",
            "knowledge",
            "asked_count",
        ):
            assert latest[key] == snapshot[key]

    ask_name = "Ai rủ chiếu bài này, tra tên ở mục nào ạ?"
    ask_time = "Muốn coi người vừa xem cùng giờ kết thúc buổi chia sẻ ở đâu?"
    check(first, ask_name)
    opened = progress(owner, user, path, first)
    done = confirm(
        owner, user, path, opened, text(owner, user, path, opened, "Mình chia sẻ xong rồi.")
    )
    check(done, ask_time)
    issue = opened["question"]["issue"]
    if label == "EDIT":
        change = preview(
            owner, user, path, done, op="replace", issue=issue, selections=["NOT_STARTED"]
        )
    else:
        change = preview(owner, user, path, done, op="retract", issue=issue)
    assert change["impact"]["remove"] == ["SCREEN_SHARED"]
    corrected = confirm(owner, user, path, done, change)
    assert corrected["knowledge"]["cards"][0]["id"] == "K35"
    assert corrected["technical"] == done["technical"]
    assert corrected["context"]["binding"] != done["context"]["binding"]
    preview(owner, user, path, done, text=ask_time, status=409)
    final = send(owner, user, path, corrected, "finalize")
    assert final["decision"] == first["decision"] and final["state"] == "FINALIZED"
    operator, _ = staff(env)
    report = ops(operator)
    assert report["vee"]["questions"]["edited"] == int(label == "EDIT")
    assert report["vee"]["questions"]["retracted"] == int(label == "RETRACT")
    assert report["vee"]["explain"]["provider_calls"] == 0
    (case,) = report["case_traces"]
    trace = ops(operator, case["trace_id"])
    assert trace["vee"]["digest"]["cards"] == ["K35"]
    event = "REPLACED" if label == "EDIT" else "RETRACTED"
    assert sum(e["reason"] == event for e in trace["events"] if e["stage"] == "VEE") == 1
    with env.app.begin() as c:
        saved = one(
            c,
            "SELECT jsonb_agg(state) AS states FROM vee_session_versions WHERE request_id=:r",
            r=rid,
        )
    for line in (ask_name, ask_time):
        assert line not in str(trace) and line not in str(saved.states)
