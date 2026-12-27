"""Shape and privacy of the additive V2 context contracts on both transports."""

import json
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from backend.app.vee import api_models

CONTRACTS = Path(__file__).parents[2] / "specs/backend/009-backend-foundation/contracts"
SESSION = "/api/v1/deepfake/vee/v2/sessions/{request_id}"


@pytest.mark.parametrize(("prefix", "name"), [("", "backend"), ("/web", "web")])
def test_context_preview_contract(prefix, name):
    spec = json.loads((CONTRACTS / f"{name}.openapi.json").read_text(encoding="utf8"))
    operation = spec["paths"][prefix + SESSION + "/context-preview"]["post"]
    assert (
        operation["security"]
        == spec["paths"][prefix + SESSION + "/commands"]["post"]["security"]
    )
    assert "context" in spec["components"]["schemas"]["VeeSessionView"]["properties"]
    for key in [
        "VeeTextPreview",
        "VeeChoicePreview",
        "VeePreviewResult",
        "VeeMemoryView",
    ]:
        schema = spec["components"]["schemas"][key]
        assert schema["additionalProperties"] is False
        assert ("text" in schema["properties"]) == (key == "VeeTextPreview")
    for key in ["VeeAnswerInput", "VeeRetractInput"]:
        schema = spec["components"]["schemas"][key]
        assert "binding" in schema["properties"]
        assert "binding" not in schema["required"]
        assert "text" not in schema["properties"]


def test_preview_cannot_submit_event_or_unknown_evidence():
    parse = TypeAdapter(api_models.VeePreviewInput).validate_python
    base = {
        "mode": "TEXT",
        "expected_version": 0,
        "bundle_digest": "a" * 64,
        "binding": "b" * 64,
    }
    assert parse(base | {"text": "Đã gửi"}).issue is None
    for extra in [
        {"client_event_id": "unused"},
        {"selections": ["NO"]},
        {"scope": "OTHER"},
        {"fact": "AUTH"},
        {"operation": "PAY"},
        {"issue": True},
        {"text": ""},
        {"text": "   "},
        {"text": "a" * 513},
        {"text": "e\u200b"},
        {"binding": "bad"},
        {"expected_version": -1},
    ]:
        with pytest.raises(ValidationError):
            parse(base | {"text": "đã gửi"} | extra)
    choice = base | {"mode": "CHOICE", "issue": 1, "op": "retract"}
    assert parse(choice).issue == 1
    for extra in [
        {"text": "hủy"},
        {"op": "stop"},
        {"op": "answer"},
        {"selections": []},
        {"selections": ["NO"]},
        {"selections": None},
    ]:
        with pytest.raises(ValidationError):
            parse(choice | extra)
