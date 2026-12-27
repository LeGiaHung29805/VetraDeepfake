"""Session JSON must remain readable without recursively copying immutable state."""

import json
from copy import deepcopy
from types import SimpleNamespace
from uuid import uuid4

import pytest

from backend.app.vee import context_memory, service
from backend.app.vee.bundle import load_bundle
from backend.app.vee.engine import Scope
from backend.app.vee.session import Session


@pytest.mark.parametrize("context", [False, True])
def test_encoding_round_trip_with_optional_fields_and_nested_issues(context):
    bundle = load_bundle()
    base = (
        Scope(
            "FIRST",
            direct=frozenset({"PAY", "FIRST"}),
            same_payment=True,
            contexts=frozenset({("Z", "y"), ("A", "x")}),
            origin_ref="event-a" if context else None,
        ),
        Scope("SECOND"),
    )
    state = Session(bundle.digest, base, memory=context_memory.Memory() if context else None)
    opened = state.open_context(bundle, 0, ("Q11", "FIRST", "PAY"))
    answered = opened.answer(bundle, 1, 1, ["DONE"], event=uuid4())
    edited = answered.edit_answer(bundle, 2, 1, ["NOT_STARTED"], event=uuid4())
    for version in (state, opened, answered, edited, edited.retract(bundle, 3, 1, event=uuid4())):
        original = deepcopy(version)
        encoded = service._encode(version)
        raw = json.loads(encoded)
        assert raw["seen"] == sorted(original.seen)
        assert raw["base"][0]["contexts"] == [["A", "x"], ["Z", "y"]]
        assert raw["base"][0]["direct"] == ["FIRST", "PAY"]
        assert raw["base"][0]["same_payment"] is True
        assert "same_payment" not in raw["base"][1]
        assert ("origin_ref" in raw["base"][0]) == context
        assert ("memory" in raw) == context
        assert ("issue_support" in raw) == (context and version == opened)
        assert "auto" not in raw and "risk_policy" not in raw
        row = SimpleNamespace(state=raw, bundle_digest=bundle.digest, version=version.version)
        restored = service._decode(row, bundle)
        assert restored == original == version
        assert service._encode(restored) == encoded


def test_encoding_does_not_copy_frozen_evidence_just_to_write_json():
    class FrozenSignals(frozenset):
        def __deepcopy__(self, memo):
            raise AssertionError("Unnecessary traversal of immutable signals")

    scope = Scope("A", direct=FrozenSignals({"AUTH"}))
    state = Session(load_bundle().digest, (scope,), memory=context_memory.Memory())
    assert json.loads(service._encode(state))["base"][0]["direct"] == ["AUTH"]
