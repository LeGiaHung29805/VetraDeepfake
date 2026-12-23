"""Structured edits and self-opened questions using the actual session API."""

from backend.app.jobs.runner import run_once
from backend.app.vee.bundle import load_bundle, read_rows
from backend.app.vee.local_evaluation import context_comparison, report

from .test_vee_session_api import auth_headers, cmd_payload, new_uploaded_case, open_session


def send(web, user, path, session, op, expected=200, **fields):
    payload = cmd_payload(session, op, **fields)
    response = web.post(path + "/commands", json=payload, headers=auth_headers(user))
    assert response.status_code == expected, response.text
    return response.json()


def option(session, question_id):
    found = next(x for x in session["context_options"] if x["question_id"] == question_id)
    return {name: found[name] for name in ("question_id", "action_ref", "operation")}


def test_q11_switches_to_after_screen_share_and_edit_hides_it(env, monkeypatch):
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLE_KB", "1")
    web, user, _, path = new_uploaded_case(env)
    assert run_once(env.worker)
    start = open_session(web, user, path, "SCREEN")
    assert start["context_options"] == []  # one question at a time
    before = send(web, user, path, start, "answer", issue=0, selections=["YES"])
    assert before["knowledge"]["cards"][0]["id"] == "K35"
    q11 = option(before, "Q11")
    assert q11["operation"] == "SCREEN_REQUEST"
    assert (
        send(
            web,
            user,
            path,
            before,
            "open_context",
            expected=409,
            **(q11 | {"operation": "INSTALL_REQUEST"}),
        )["code"]
        == "VEE_CONTEXT_UNAVAILABLE"
    )
    opened = send(web, user, path, before, "open_context", **q11)
    q = opened["question"]
    assert q["active"] is False and q["question_id"] == "Q11"
    assert "chia sẻ màn hình" in q["prompt"]
    assert "PARTIAL" not in [x["code"] for x in q["options"]]
    send(web, user, path, opened, "answer", expected=422, issue=q["issue"], selections=["PARTIAL"])
    done = send(web, user, path, opened, "answer", issue=q["issue"], selections=["DONE"])
    assert done["asked_count"] == 1 and done["question"] is None
    (card,) = done["knowledge"]["cards"]
    assert card["id"] == "K39"
    assert {ref["id"] for ref in card["references"]} == {"D02", "US02", "US06"}
    assert done["decision"] == before["decision"] and done["technical"] == before["technical"]
    final = send(web, user, path, done, "finalize")
    assert all(x["edit_question"] is None for x in final["answers"])
    reopened = send(web, user, path, final, "reopen")
    edited = send(web, user, path, reopened, "replace", issue=0, selections=["NO"])
    assert edited["state"] == "STOPPED" and edited["asked_count"] == 1
    assert edited["knowledge"] is None and edited["question"] is None
    assert [x["question_id"] for x in edited["answers"]] == ["Q15"]
    assert edited["answers"][0]["selections"] == ["NO"]
    assert edited["technical"] == before["technical"]


def test_q07_and_q11_do_not_displace_pause_or_consume_budget(env):
    web, user, _, path = new_uploaded_case(env, name="03-voice.mp4")
    assert run_once(env.worker)
    before = open_session(web, user, path)
    assert before["decision"]["action"] == "PAUSE" and before["question"] is None
    q07 = send(web, user, path, before, "open_context", **option(before, "Q07"))
    after = send(
        web, user, path, q07, "answer", issue=q07["question"]["issue"], selections=["FILE"]
    )
    assert after["decision"] == before["decision"] and after["asked_count"] == 0
    assert after["source_hint"].startswith("Tìm bản gốc")
    assert "Q07" not in [x["question_id"] for x in after["context_options"]]
    stopped = send(web, user, path, after, "stop")
    q11 = send(web, user, path, stopped, "open_context", **option(stopped, "Q11"))
    assert q11["state"] == "STOPPED"
    assert q11["question"]["question_id"] == "Q11" and q11["decision"]["action"] == "PAUSE"
    done = send(web, user, path, q11, "answer", issue=q11["question"]["issue"], selections=["DONE"])
    assert done["decision"]["template"] == "SHARED_STOP"
    assert done["decision"]["rule"] == before["decision"]["rule"]
    assert done["technical"] == before["technical"] and done["asked_count"] == 0
    assert [x["question_id"] for x in done["answers"]] == ["Q07", "Q11"]


def test_synthetic_comparison_keeps_denominators_and_never_labels_independent():
    result = report()
    policy = result["policy_comparison"]["metrics"]
    assert policy["ENG03_44"]["false_pause"] == {"count": 0, "denominator": 80}
    assert policy["ENG03_44"]["missed_pause"] == {"count": 0, "denominator": 20}
    assert policy["PAUSE_ON_VERIFY"]["false_pause"] == {"count": 28, "denominator": 80}
    assert policy["PAUSE_ON_AUTH_ONLY"]["missed_pause"]["count"] > 0
    questions = result["question_regression"]
    assert not questions["mismatches"] and questions["rows"] == 33
    assert questions["legacy_qb_b"] == "NOT_RUN"
    contexts = result["context_replay"]
    assert contexts["measured_final_snapshots"] == 33 and not contexts["final_mismatches"]
    assert contexts["action"]["missed_pause"] == {"count": 0, "denominator": 7}
    assert contexts["primary_card"] == {
        "expected_primary_cards": 8,
        "returned_primary_cards": 8,
        "correct_primary_cards": 8,
        "correct_no_card": 25,
    }
    knowledge = result["knowledge_comparison"]
    assert knowledge["matched"] == {"TEST_R7": 8, "TEST_R8": 16}
    for release, metrics in knowledge["retrieval"].items():
        assert metrics["correct_cards"] == metrics["returned_cards"]
        assert metrics["correct_cases"] == metrics["eligible_cases"] == knowledge["matched"][release]
        assert metrics["correct_abstentions"] == metrics["ineligible_cases"]
        assert metrics["eligible_cases"] + metrics["ineligible_cases"] == knowledge["pairs"]
    assert knowledge["action_changes"] == 0 and not knowledge["mismatches"]
    assert result["independent_evaluation"] == "NOT_RUN"


def test_context_replay_does_not_apply_a_label_from_a_different_question():
    row = next(
        row for row in read_rows("007-agent-evaluation", "scopes44")
        if row["id"] == "NAME"
    )
    questions, snapshots = context_comparison(load_bundle(), [row | {"question": "Q15"}])
    assert questions["counts"]["wrong"] == 1
    assert snapshots["measured_final_snapshots"] == 0
    assert snapshots["cases"][0]["after"] is None
    assert snapshots["final_mismatches"] == ["NAME"]
