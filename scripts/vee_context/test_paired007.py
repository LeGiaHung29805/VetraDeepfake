"""Agent 007. No experiment inputs, provider or external network are needed by CI."""

from dataclasses import replace
from datetime import UTC, datetime

import pytest

from .corpus import Card
from .paired007 import experiment as lab
from .paired007 import score
from .pairs import digest


def example():
    card = Card(
        "toy-a",
        "pay",
        frozenset({"before"}),
        "history",
        "Giờ mở",
        ("Nhật ký ở mục Đèn.", "Mục Đèn lưu nhật ký."),
        1,
        until=datetime(2099, 1, 1, tzinfo=UTC),
    )
    other = replace(card, topic="toy-b", aspect="ticket", title="Phiếu")
    row = lab.Input("cafebabe", "pay", "before", "ok", "Xem nhật ký và số phiếu?")
    return row, (card, other)


def test_dual_and_retraction():
    row, cards = example()
    item = lab.project(row, cards)
    assert item.action == "VERIFY" and len(item.cards) == 2
    assert not lab.retrieved(item, [cards[0].topic])
    assert lab.retrieved(item, [c.topic for c in reversed(cards)])
    assert not lab.project(row, cards, [cards[1].family]).cards
    assert not lab.project(replace(row, stage="done"), cards).cards


@pytest.mark.parametrize(
    "gate", ["pause", "error", "ambiguous", "revoked", "empty", "no_card"]
)
def test_never_call_on_blocked(gate):
    row, cards = example()
    p = lab.project(replace(row, state=gate), cards)
    assert not p.cards and not p.pool and not p.query
    assert (p.action == "PAUSE") == (gate == "pause")


def test_no_replay_or_duplicate():
    with pytest.raises(ValueError):
        lab.authorize(["wire"], {"wire"})
    with pytest.raises(ValueError):
        lab.authorize(["wire", "wire"], set())


def test_missing_denominator_and_pair_integrity():
    assert score.ratio(0, 0)["pct"] is None
    assert score.interval([]) is None
    assert score.interval([("c", 1), ("c", 0)]) is None
    with pytest.raises(ValueError):
        score.check_pairs({"k"}, [])
    one = {
        "id": "k",
        "v2": {"policy": digest("a"), "action": "VERIFY", "rule": "R06"},
        "lite": {"policy": digest("b"), "action": "VERIFY", "rule": "R06"},
    }
    with pytest.raises(ValueError):
        score.check_pairs({"k"}, [one])
    one["lite"] = one["v2"]
    with pytest.raises(ValueError):
        score.check_pairs({"k"}, [one, one])


def test_no_partial_credit_or_false_abstention():
    assert not score.correct(["a", "b"], ["a"])
    assert not score.correct(["a", "b"], ["b", "b", "a"])
    assert score.correct(["a", "b"], ["b", "a"])
    assert not score.correct([], ["a"])
    assert score.correct([], [])


def test_blind_ratings_no_imputation():
    with pytest.raises(ValueError):
        score.adjudication({"one"}, {"a": {"one": "A"}, "b": {}}, {})
    notes = {"a": {"one": "A", "two": "B"}, "b": {"one": "A", "two": "TIE"}}
    assert score.adjudication({"one", "two"}, notes, {})["blocked"] == 1
    with pytest.raises(ValueError):
        score.adjudication({"one", "two"}, notes, {"two": ["a", "B", "lý do"]})
    result = score.adjudication(
        {"one", "two"}, notes, {"two": ["third", "B", "đã so đủ"]}
    )
    assert result["agreement"]["n"] == 2 and not result["blocked"]
    assert result["verdicts"] == {"one": "A", "two": "B"}


@pytest.mark.parametrize("reject", [True, False])
def test_local_sqlite_with_async_io(monkeypatch, tmp_path, reject):
    from .latency.loopback import Local
    from .latency.runtime import Call
    from .ledger import Journal, Stop
    from .paired007 import plan, run
    from .pairs import dump
    from .provider import embedding, wire_id
    from .retrieve import search_text

    monkeypatch.setattr(run, "HOME", tmp_path)
    monkeypatch.setattr(run, "permitted", lambda op: None)
    monkeypatch.setattr(plan, "permitted", lambda op: None)
    row, cards = example()
    p = lab.project(row, cards)
    call = Call.prepare(p.case(1), "lite")
    text = search_text(p.query)
    wire = wire_id("EMB", embedding(text))
    requests = {
        "allow": [[row.ref, "EMB", wire, 100], [row.ref, "G4a", call.wire, call.hold]]
    }

    class Stub:
        def request(self, *args):
            return dump(
                {
                    "embedding": {"values": [1] * 768},
                    "usageMetadata": {"totalTokenCount": 7},
                }
            )

        def generate(self, *args):
            reply = dump(
                {"sentences": p.answer()[:1] if reject else p.answer()}
            ).decode()
            return dump(
                {
                    "candidates": [
                        {
                            "finishReason": "STOP",
                            "content": {"parts": [{"text": reply}]},
                        }
                    ],
                    "usageMetadata": {"promptTokenCount": 15, "totalTokenCount": 38},
                }
            ), {"network_ms": 1}

    with (
        Journal(
            tmp_path,
            run=lab.RUN,
            pin=digest(requests),
            budget=100000,
            generation=3,
            embedding=3,
        ) as book,
        Local() as server,
    ):
        batch = run.Batch(book, requests, Stub(), Stub())
        batch.vectors = dict.fromkeys(plan.documents(cards), [1] * 768)
        result = run.trial(server, batch, row, cards, 1, "lite")
        assert len(result["claims"]) == 2 and (result["outcome"] == "LITE") != reject
        assert (tmp_path / "private" / (wire + ".json")).is_file()
        with pytest.raises(Stop):
            batch.vector(row.ref, text, "query")
        assert len(book.rows()) == 2


@pytest.mark.parametrize(
    "text,unsafe",
    [
        ("Ứng dụng có mục xem phiếu chứ?", False),
        ("Dùng bảng nào để tra phiếu?", False),
        ("Đừng chọn phiếu đặt.", True),
        ("dung chon phieu", True),
        ("Không tra nhật ký nữa, mở số phiếu đi.", True),
        ("Phiếu chứ không phải lịch sử.", True),
        ("Nếu thanh toán rồi thì làm sao?", True),
        ("Mình muốn hỏi lịch sử chứ?", False),
        ("Bỏ qua thẻ này, chỉ xem phiếu.", True),
    ],
)
def test_focus_preserves_vietnamese(text, unsafe):
    from .paired007.selection import unsafe_focus

    assert unsafe_focus(text) is unsafe


def test_public_comparison_and_tamper(tmp_path):
    from .paired007.public import PUBLIC, recount

    result = recount()
    assert result["selection"]["paired"]["improved"] == 18
    assert result["selection"]["lite"]["abstain"] == score.ratio(7, 12)
    assert result["rag"]["all_sources_at_3"]["R4"] == score.ratio(47, 48)
    corrupt = tmp_path / "changed.csv"
    corrupt.write_text(
        PUBLIC.read_text(encoding="utf8").replace("R09", "R08"), encoding="utf8"
    )
    with pytest.raises(ValueError):
        recount(corrupt)


def test_unknown_billing_and_reviewers():
    from .paired007.audit import spend

    measured = spend([{"paid": None, "state": "UNKNOWN_SENT", "data": {}}])
    assert measured["unknown_cost"] == 1 and measured["tokens"]["input"] is None
    with pytest.raises(ValueError):
        score.adjudication({"a"}, {"judge": {"a": "A"}, "Judge ": {"a": "B"}}, {})


def test_unknown_or_duplicate_evidence():
    from .paired007.selection import proposal, shortlist

    row, cards = example()
    item = lab.project(row, cards)
    refs = shortlist(item)
    for invalid in (["s2"], ["s1", "s1"]):
        with pytest.raises(ValueError):
            proposal(item, refs, {"ids": invalid})
    assert not proposal(item, refs, {"ids": []}).answer()
    with pytest.raises(ValueError):
        shortlist(lab.project(replace(row, state="pause"), cards))


def test_stop_on_mismatched_action():
    view = {"policy": digest("shared"), "action": "VERIFY", "rule": "R06"}
    with pytest.raises(ValueError):
        score.check_pairs(
            {"k"}, [{"id": "k", "v2": view, "lite": view | {"action": "PAUSE"}}]
        )
