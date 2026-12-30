"""One-way transition from a sealed, synthetic owner run to a new plan.

No old probes, live ledgers, credentials, provider transport or remote calls.
"""

from datetime import UTC, datetime

import pytest

from . import owner_plan as plan
from . import owner_provider as adapter
from .pairs import digest, exclusive


def source(prefix):
    data = {"interfaces": {}, "questions": [], "cards": []}
    for stage in plan.STAGES:
        data["interfaces"][stage] = f"Phòng {prefix} {stage}"
        for aspect in sorted(plan.ASPECTS):
            topic = f"{prefix}_{stage}_{aspect}"
            label = topic.replace("_", " ")
            data["cards"].append(
                {
                    "stage": stage,
                    "topic": topic,
                    "aspect": aspect,
                    "title": f"Chỉ mục {label}",
                    "lines": [
                        f"Chỉ mục {label} nằm ở cột trái.",
                        f"Cột của thẻ {label}.",
                    ],
                }
            )
            data["questions"].append(
                {
                    "code": topic.upper(),
                    "stage": stage,
                    "text": f"{prefix} mục {aspect} cho {stage} ở đâu trong {prefix}?",
                }
            )
    return data


@pytest.fixture
def archive(monkeypatch, tmp_path):
    from . import corpus

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 1, tzinfo=UTC)

    monkeypatch.setattr(corpus, "datetime", Clock)
    monkeypatch.setattr(
        plan.owner_history,
        "extend",
        lambda root, catalog, previous, history: (previous, history),
    )
    monkeypatch.setitem(plan.study.POLICY, "expires", "2099-01-01T00:00:00+00:00")
    old, new = source("Orchid"), source("Lakeside")
    calls = [{"wire": digest(i)} for i in range(5956, 6010)]
    sealed = {"receipts": digest(calls)}
    exclusive(tmp_path / "catalog.json", old)
    exclusive(tmp_path / "closed.json", sealed)
    monkeypatch.setattr(plan, "HOME", tmp_path)
    monkeypatch.setattr(plan, "NEXT", tmp_path / "next")
    monkeypatch.setattr(plan, "CLOSED_SHA", digest(sealed))
    monkeypatch.setattr(plan, "receipts", lambda *unused: calls)
    monkeypatch.setattr(plan, "CATALOG", digest(old))
    monkeypatch.setattr(
        plan.study,
        "old_wires",
        lambda *unused: (
            {digest(i) for i in range(5956)},
            [],
            {"count": 5956, "previous_texts": 5118},
        ),
    )
    return old, new, calls


def test_closed_pin_cannot_request_credentials_or_read_a_copy(monkeypatch):
    monkeypatch.setattr(adapter, "read", lambda *unused: pytest.fail("read old plan"))
    with pytest.raises(ValueError, match="CLOSED_COHORT"):
        adapter.GeminiOwner(plan.CLOSED_PIN)


@pytest.mark.parametrize(
    "cause,reason",
    [
        ("same", "CLOSED_COHORT"),
        ("wire", "RECEIPTS_CHANGED"),
        ("source", "SOURCE_REUSE"),
        ("text", "SPLIT_LEAK"),
        ("id", "REUSED_CODE"),
        ("field", "UNEXPECTED_FIELDS"),
        ("close", "CLOSURE_CHANGED"),
        ("unsafe", "UNSAFE_INPUT"),
    ],
)
def test_copied_or_mixed_owner_inputs_are_rejected(archive, cause, reason):
    old, new, calls = archive
    if cause == "same":
        new = old
    elif cause == "wire":
        calls.pop()
    elif cause == "source":
        new["cards"][0]["topic"] = old["cards"][0]["topic"]
    elif cause == "text":
        new["questions"][0]["text"] = old["questions"][0]["text"].upper()
    elif cause == "id":
        new["questions"][0]["code"] = old["questions"][0]["code"]
    elif cause == "field":
        new["questions"][0]["label"] = "leak"
    elif cause == "close":
        (plan.HOME / "closed.json").write_text("{}", encoding="utf8")
    elif cause == "unsafe":
        new["interfaces"]["DONE"] = "https://invalid.example"
    with pytest.raises(ValueError, match=reason):
        plan.history_for(plan.Catalog(new, expected=digest(new)))


def test_unseen_batch_is_pinned_without_model_access(archive, monkeypatch):
    _, new, _ = archive
    exclusive(plan.NEXT / "catalog.json", new)
    labels = {q["code"]: [] for q in new["questions"]}
    exclusive(plan.NEXT / "referee/gold.json", labels)
    plan.freeze()
    merged = plan.read(plan.NEXT / "plan.json")
    assert merged["history"]["count"] == 6010
    assert merged["history"]["previous_texts"] == 5136
    assert merged["run"] != plan.RUN
    assert merged["catalog"] == digest(new)
    assert len(merged["allow"]) == 54
    assert sum(map(len, merged["allow"].values())) == 144
    assert merged["reserved_max"] <= 40000
    assert merged["gold"] == digest(labels)
    # Only freeze reads the referee file. A lookup worker must not depend on it.
    monkeypatch.setattr(adapter, "HOME", plan.NEXT)
    monkeypatch.setattr(adapter, "validate_release", lambda pin: None)
    seen = []

    def read(path):
        seen.append(path.name)
        return plan.read(path)

    monkeypatch.setattr(adapter, "read", read)
    owner = adapter.GeminiOwner(digest(merged))
    assert owner.stopped and not owner.available()
    assert sorted(seen) == ["catalog.json", "plan.json"]
    assert owner.catalog.offer("DONE").release == digest(new)
    exclusive(plan.NEXT / "started.json", {"pin": digest(merged)})
    with pytest.raises(ValueError, match="SEALED"):
        adapter.GeminiOwner(digest(merged))
    with pytest.raises(ValueError, match="ALREADY_STARTED"):
        plan.freeze()
