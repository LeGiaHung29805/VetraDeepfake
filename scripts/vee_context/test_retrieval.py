"""Mechanical controls. These tiny fixtures cannot contribute to reported AI metrics."""

from dataclasses import replace

import pytest

from .corpus import chunks, eligible, inventory
from .generation import grounded, reasoned
from .provider import normalized
from .retrieve import (
    aggregate,
    cosine,
    fuse,
    make_query,
    order,
    pack,
    reranked,
    rewrite,
)
from .score import rank_metrics


@pytest.fixture(autouse=True)
def lab_date(monkeypatch):
    from datetime import UTC, datetime

    from . import corpus

    class Fixed(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 28, tzinfo=UTC)

    monkeypatch.setattr(corpus, "datetime", Fixed)
    monkeypatch.setattr("backend.app.vee.retrieval.now", Fixed.now)


def test_rrf_on_parents_with_signed_absences():
    left = aggregate([("a", 5), ("a", 4), ("b", 3), ("b", 2)])
    right = {"c": 4, "b": 3, "d": 2, "a": 1}
    assert left == {"a": 5, "b": 3}
    priorities = {c: i for i, c in enumerate("abcd")}
    res = fuse(left, right, priorities)
    assert res["a"] == pytest.approx(1 / 61 + 1 / 64)
    assert res["b"] == pytest.approx(2 / 62)
    assert res["c"] == pytest.approx(1 / 61)
    assert order(res, priorities)[0] == "b"
    assert "b" not in fuse({"a": 5}, {"d": 1}, priorities)
    assert order({"c": 1, "b": 1}, priorities) == ["b", "c"]


def test_dimension_counterexample():
    v = normalized([2] + [0] * 767)
    assert cosine(v, v) == pytest.approx(1)
    assert cosine(v, [-x for x in v]) == pytest.approx(-1)
    with pytest.raises(ValueError):
        cosine(v, v[:29])


def test_refuse_stale_ineligible_and_inverted_progress_before_indexing():
    cards = inventory()
    assert len(cards) == 12
    signals = {"screen", "done"}
    legal = eligible(cards, signals, denied=set())
    assert len(legal) >= 2 and all("before" not in c.stages for c in legal)
    wrong = next(c for c in cards if c.work == "screen" and "before" in c.stages)
    denied = legal[0]
    assert denied not in eligible(cards, signals, denied={denied.family})
    assert wrong not in legal
    with pytest.raises(ValueError):
        chunks([replace(denied, grants=frozenset())], "K0")
    assert not eligible(cards, signals | {"pause"}, denied=set())
    for mode in ("K0", "K1", "K2"):
        originals = chunks(legal, mode)
        assert {k for k, _, _ in originals} == {c.key for c in legal}
        assert all(t for _, _, t in originals)


def test_retrieval_hit_does_not_imply_sufficient_evidence():
    a, b = inventory()[:2]
    assert not pack([a, b], {a.topic, b.topic}, limit=1)
    assert not pack([a, a], {a.topic, b.topic})
    assert pack([a, b], {a.topic, b.topic})
    metrics = rank_metrics(
        [
            ([a.key, b.key], [a.topic, b.topic], [a.key], [a.topic], a.key),
            ([], [], [], [], b.key),
        ]
    )
    assert metrics["hit3"]["n"] == 1 and not metrics["packed"]["n"]
    assert metrics["precision"]["value"] == 0.5 and metrics["reject"]["n"] == 0


def test_queries_encode_retraction_not_done_or_negative():
    frame = {
        "probe": "Puis-je vérifier cette indication ?",
        "signals": ["screen", "unspecified"],
    }
    query = make_query(frame)
    assert "chưa có thông tin" in query["Q1"]
    assert "đã chia sẻ" not in query["Q1"]
    assert query["Q0"] == frame["probe"]
    ids = [x["id"] for x in query["codes"]]
    assert rewrite({"ids": ids}, query)
    for bad in ([], ["absent"], ids + ids):
        with pytest.raises(ValueError):
            rewrite({"ids": bad}, query)
    with pytest.raises(ValueError):
        make_query(frame | {"signals": ["ambiguous"]})


def test_rerank_only_legal_aliases():
    assert reranked({"ids": ["b", "a"]}, ["a", "b"]) == ["b", "a"]
    for bad in (["x"], ["a", "a"]):
        with pytest.raises(ValueError):
            reranked({"ids": bad}, ["a", "b"])


def test_g4a_does_not_accept_a_claim_from_the_neighbor_or_added_clause():
    c = inventory()[0]
    phrase = c.lines[0]
    reply = {"sentences": [{"text": phrase, "refs": ["v"]}]}
    signals = {"install", "preparing"}
    assert grounded(reply, {"v": c}, {c.topic}, set(), signals=signals)["claims"] == [
        c.topic
    ]
    for invalid in (None, {"install", "done"}, signals | {"pause"}, signals | {"done"}):
        with pytest.raises(ValueError, match="STALE"):
            grounded(reply, {"v": c}, {c.topic}, set(), signals=invalid)
    for wrong in [phrase + " Vậy là đã xong.", inventory()[1].lines[0]]:
        with pytest.raises(ValueError):
            grounded(
                {"sentences": [{"text": wrong, "refs": ["v"]}]},
                {"v": c},
                {c.topic},
                set(),
            )
    with pytest.raises(ValueError):
        grounded(reply, {"v": c}, {c.topic}, {c.family})
    with pytest.raises(ValueError):
        grounded(reply, {"v": c}, {c.topic, "uncovered"}, set(), signals=signals)
    with pytest.raises(ValueError):
        reasoned(reply, b"{}")


def test_g4b_needs_a_complete_independent_miss():
    from .generation import flex_input

    frame = {"signals": ["pay", "same"], "no_card": False}
    with pytest.raises(ValueError):
        flex_input(frame)
    for flag in ["revoked", "pause", "ambiguous", "error", "outside"]:
        with pytest.raises(ValueError):
            flex_input({"signals": [*frame["signals"], flag], "no_card": True})


def test_agreement_on_finite_variants_and_different_query_prefixes():
    from .lesson import variants
    from .retrieve import document, lexical, search_text

    q = make_query({"signals": ["pay", "preparing"], "probe": "Tra trạng thái ở đâu?"})
    assert "chưa thực hiện xong" in q["Q1"]
    assert all("chưa thực hiện xong" in x for x in variants(q))
    assert "không" in lexical("KHÔNG gửi") and "không_gửi" in lexical("KHÔNG gửi")
    assert search_text(q["Q0"]) != document("Mục", q["Q0"])
    with pytest.raises(ValueError):
        make_query({"signals": ["screen", "before", "done"], "probe": q["Q0"]})


def test_calibrate_no_valid_threshold_and_tie():
    from .retrieve import calibrate, choose, top

    a = ("a", 0.4, 0.13)
    assert calibrate([(a, {"a"}), (a, set())]) is None
    cut = calibrate([(a, {"a"}), (("a", 0.09, 0.02), set())])
    assert choose(a, cut) == "a"
    assert choose(top({"a": 0.7, "b": 0.7}, {"a": 1, "b": 2}), cut) is None
    assert choose(("a", 0.39, 0.39), {"score": 0.4, "margin": 0.13}) is None
    assert choose(a, None) is None


def test_reference_permission_and_complete_conditions_in_every_chunk():
    from datetime import UTC, datetime

    cards = inventory()
    for mode in ("K0", "K1", "K2"):
        for key, _, text in chunks(cards, mode):
            assert next(c for c in cards if c.key == key).context in text
    assert len(chunks(cards, "K1")) == 22
    assert len(set(chunks(cards, "K0")) & set(chunks(cards, "K1"))) == 2
    assert len({p for k in ("K0", "K1", "K2") for p in chunks(cards, k)}) == 44
    expired = replace(cards[0], until=datetime(2026, 12, 27, tzinfo=UTC))
    assert not eligible((expired,), {"install", "preparing"})
    with pytest.raises(ValueError):
        chunks([expired], "K2")
    assert all("display" not in c.grants for c in cards)


def test_untrusted_generation_cannot_swap_two_meanings():
    from .generation import REASONS, explain_data, flex_input

    for pair in REASONS:
        payload = flex_input({"no_card": True, "signals": sorted(pair)})
        clauses = explain_data(payload)["clauses"]
        rows = [{"text": c["choices"][0], "refs": [c["ref"]]} for c in clauses]
        reply = {"format": "FLEX_V1", "sentences": rows}
        assert reasoned(reply, payload)["count"] == 2
        rows[0]["refs"] = ["U1"]
        with pytest.raises(ValueError):
            reasoned(reply, payload)


def test_dense_branch_requires_every_parent_and_equal_dimensions():
    from .experiment import eligible_for_rerank
    from .retrieve import document, scores, search_text

    cards = eligible(inventory(), {"screen", "done"})
    frame = {"signals": ["screen", "done"], "probe": "Dấu hiệu đang phát là gì?"}
    q = make_query(frame)
    strings = [document(t, b) for _, t, b in chunks(cards, "K0")]
    vectors = {search_text(q["Q1"]): normalized([1] + [0] * 767)}
    base = scores(cards, "K0", q["Q1"], vectors)
    assert base.keys() == {"R1", "R2"}
    view = {"route": "lookup", "legal": cards, "query": q}
    assert eligible_for_rerank(view, vectors) == ([], False)
    for j, text in enumerate(strings):
        vectors[text] = normalized([j, 1 - j] + [0] * 766)
    actual = scores(cards, "K0", q["Q1"], vectors)
    assert actual.keys() == {"R1", "R2", "R3", "R4", "R5"}
    assert actual["R3"][cards[1].key] == 1
    assert all(c.key in actual["R4"] for c in cards)
    assert eligible_for_rerank({"route": "revoked"}, vectors) == ([], False)
