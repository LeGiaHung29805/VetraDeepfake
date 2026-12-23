"""ML0 acceptance on synthetic evidence, including a real session round trip."""

from dataclasses import replace
from unicodedata import normalize

import pytest

from backend.app.vee.bundle import load_bundle
from backend.app.vee.ml0 import Segment, extract, self_reports, start_session
from backend.app.vee.observations import Observation, project

PAY = Segment("S1", "Chuyển tiền cho tôi")
MEDIA = Segment("S2", PAY.text, source="ASR", start_ms=0, end_ms=500, approved=True)


def test_channel_guards_and_copy_boundaries():
    assert extract([PAY])[0].start_ms is None
    for bad in (
        replace(MEDIA, approved=False),
        replace(MEDIA, end_ms=None),
        replace(MEDIA, start_ms=500),
        replace(MEDIA, start_ms=-1),
        replace(MEDIA, source="SELF_REPORT"),
        replace(PAY, text=" "),
    ):
        assert not extract([bad], duration_ms=500)
    assert not extract([MEDIA], duration_ms=499)
    assert not extract([MEDIA])
    with pytest.raises(ValueError):
        extract([PAY, PAY])
    first = replace(MEDIA, origin="TRACK")
    copy = replace(first, evidence_id="S3", source="OCR", start_ms=50)
    (event,) = extract([first, copy], duration_ms=1000)
    assert event.evidence_ids == ("S2", "S3")
    assert event.confidence is None
    for other in (
        replace(copy, origin=None),
        replace(copy, start_ms=500, end_ms=800),
        replace(copy, text="Đừng chuyển tiền cho tôi"),
        replace(copy, text="Chuyển tiền cho B"),
    ):
        assert len(extract([first, other], duration_ms=1000)) == 2


def test_pending_conflicts_and_source_permissions():
    (pay,) = extract([PAY])
    (pending,) = extract([replace(PAY, chat=True)])
    assert pending.status == "PENDING" and not project([pending])
    denial = Observation(
        "E", pay.action_ref, "SELF_REPORT", "PAY", None, "NO", ("R",), "V1", usable=True
    )
    assert "CONFLICT" in project([pay, denial])[0].signals
    assert "CONFLICT" not in project([pay, replace(denial, status="RETRACTED")])[0].signals
    for label in ("UNVERIFIED_ORIGIN", "DUBBED", "MISMATCH", "SYNC"):
        assert not project([replace(pay, label=label)])
        yes = replace(denial, label=label, polarity="YES")
        assert bool(project([yes])) == (label != "SYNC")
        assert not project([replace(yes, polarity="UNKNOWN")])
        assert not project([replace(yes, start_ms=0, end_ms=10)])


@pytest.mark.parametrize(
    "text,rule",
    [
        ("Đừng đọc mã OTP và chuyển tiền.", "R14"),
        ("Đừng chuyển tiền cho A mà chuyển tiền cho B.", "R06"),
        ("Mã OTP dành cho bạn.", "R13"),
        ("Đây là cách thanh toán hóa đơn.", "R13"),
        ("Chuyển ngay hồ sơ về trường.", "R13"),
        ("Đọc mã OTP", "R01"),
        ("Đừng đọc mã OTP", "R14"),
        ("Bản tin dẫn lời “gửi mã đăng nhập cho tôi”.", "R14"),
        ("Hãy chia sẻ màn hình, đừng hỏi ai", "R04"),
        ("Hãy cài ứng dụng này", "R08"),
        ("Mở đường dẫn này", "R13"),
        ("Gửi mã đặt chỗ cho tôi", "R13"),
        ("Nếu họ yêu cầu gửi mã OTP, hãy báo lại.", "R13"),
        ("Chuyển tiền cho A. B giục tôi lên xe ngay.", "R06"),
        ("Chuyển tiền cho A. Đừng hỏi ai.", "R02"),
        ("A nhờ tôi chuyển tiền. B yêu cầu tôi cài ứng dụng ngay.", "R04"),
        ("Đừng chuyển tiền cho A, hãy chuyển tiền cho B.", "R06"),
        ("Tên người nhận khác tên người liên hệ.", "R13"),
        ("Đừng chuyển tiền ngay.", "R14"),
        ("Phải đóng phí trước thì tôi mới làm.", "R07"),
        ("Đây là ví dụ “đọc mã OTP, chuyển tiền ngay”.", "R14"),
        ("Anh chuyển tiền và không được hỏi ai.", "R02"),
        ("Tôi đã chuyển tiền cho chị.", "R13"),
        ("Hãy đọc mã cho tôi.", "R13"),
        ("Anh có thể chia sẻ màn hình không?", "R08"),
        ("Đừng gửi mã cho ai.", "R14"),
        ("Tôi tự nhập mã OTP để đăng nhập.", "R13"),
        ("Đừng gửi mã OTP. Hãy chuyển tiền.", "R06"),
    ],
)
def test_manual(text, rule):
    events = extract([Segment("S1", normalize("NFD", text))])
    assert start_session(events).result(load_bundle())[0].rule == rule


def test_confirm_edit_retract_with_attached_p1(env, monkeypatch):
    from backend.app.jobs.runner import run_once
    from backend.app.vee import service

    from .test_vee_local_context import send
    from .test_vee_session_api import new_uploaded_case, open_session

    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    base = start_session(extract([PAY]), personal_payment=True).base
    monkeypatch.setattr(service, "initial_scopes", lambda _: base)
    web, user, _, path = new_uploaded_case(env)
    assert run_once(env.worker)
    first = open_session(web, user, path)
    assert first["question"]["question_id"] == "Q04"
    assert first["technical"]["attachment"] == "ATTACHED"
    yes = send(web, user, path, first, "answer", issue=0, selections=["YES"])
    no = send(web, user, path, yes, "replace", issue=0, selections=["NO"])
    again = send(web, user, path, no, "replace", issue=0, selections=["YES"])
    last = send(web, user, path, again, "retract", issue=0)
    for state, action in zip(
        (first, yes, no, again, last), ("VERIFY", "PAUSE", "VERIFY", "PAUSE", "VERIFY"), strict=True
    ):
        assert state["decision"]["action"] == action
        assert state["technical"] == first["technical"]
        assert state["explanation"] is None
    assert last["answers"] == [] and last["decision"] == first["decision"]


@pytest.mark.parametrize(
    "text,question,yes,action",
    [
        ("Gửi mã OTP", "Q01", "SEND", "PAUSE"),
        ("Chuyển tiền", "Q13", "TRANSFER", "VERIFY"),
        ("Cài ứng dụng", "Q14", "YES", "VERIFY"),
        ("Chia sẻ màn hình", "Q15", "YES", "VERIFY"),
    ],
)
def test_free_chat_needs_structured_confirmation(text, question, yes, action):
    bundle = load_bundle()
    events = extract([Segment("S", text, chat=True)])
    base = start_session(events, personal_chat=True)
    assert base.open_issue.question_id == question
    assert base.result(bundle)[0].action == "INSUFFICIENT"
    unknown = base.answer(bundle, 0, 0, ("UNKNOWN",))
    assert unknown.result(bundle)[0].action == "INSUFFICIENT"
    accepted = unknown.edit_answer(bundle, 1, 0, (yes,))
    assert accepted.result(bundle)[0].action == action
    (report,) = self_reports(accepted, events)
    assert report.source == "SELF_REPORT" and report.polarity == "YES"
    assert project(events + (report,))[0].confirmed == accepted.project(bundle)[0].confirmed
    withdrawn = accepted.retract(bundle, 2, 0)
    assert withdrawn.project(bundle) == base.base and not self_reports(withdrawn, events)


def test_score_detects_misses_and_false_positives():
    from .ml0_evaluation import measure_events

    def flip(inputs):
        return tuple(
            replace(e, polarity="DIRECT") for e in extract(inputs) if e.polarity != "DIRECT"
        )

    counts = measure_events(flip)["counts"]
    for key in (
        "fn",
        "fp",
        "NEGATED_to_positive",
        "QUOTED_to_positive",
        "missed_pause",
        "false_pause",
        "bad_pairs",
    ):
        assert counts[key] > 0


def test_ml0_frozen_dev_baseline():
    import json
    from pathlib import Path

    from .ml0_evaluation import report

    result = report()
    assert result["MANUAL"]["counts"]["cases"] == 45
    assert result["007_benign"]["counts"]["cases"] == 100
    for name in ("MANUAL", "007_benign"):
        assert not result[name]["differences"]
    assert result["SELF_REPORT"]["errors"] == []
    assert result["explain_reservations"] == result["network_connections"] == 0
    for checks in result["source_checks"].values():
        assert (
            checks["accepted"]
            == checks.get("copy_errors", 0)
            == checks.get("invalid_emissions", 0)
            == 0
        )
    snapshot = Path(__file__).parents[2] / "reports" / "vee-ml0-dev.json"
    assert json.loads(snapshot.read_text(encoding="utf8")) == result
