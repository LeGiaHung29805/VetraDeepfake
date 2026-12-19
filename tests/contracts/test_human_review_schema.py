"""An additive 007 contract must not overwrite the frozen knowledge-review schema."""

import json
from pathlib import Path

from backend.app.main import create_app
from backend.app.storage.db import engine


def test_review_schemas_are_separate_from_eng03():
    schema = create_app(engine("app", True), test=True).openapi()
    baseline = json.loads(
        (Path(__file__).parents[2] / "contracts/ENG03_OpenAPI_v4.4.json").read_text(
            encoding="utf-8"
        )
    )
    for name, definition in baseline["components"]["schemas"].items():
        assert schema["components"]["schemas"][name] == definition
    path = schema["paths"]["/api/v1/deepfake/assessments/{id}/reviews"]
    response = path["post"]["responses"]["201"]["content"]["application/json"]["schema"]
    assert response == {"$ref": "#/components/schemas/HumanReview"}
    review = schema["components"]["schemas"]["HumanReview"]
    assert {"review_id", "revision", "state", "version", "outcome"} <= set(
        review["properties"]
    )
    chat = schema["components"]["schemas"]["HumanReviewConversation"]
    assert {"question_bank_version", "items", "review_id"} <= set(chat["properties"])
    for route, operation in [
        (path, "post"),
        (schema["paths"]["/api/v1/admin/reviews/{rid}/resolve"], "post"),
    ]:
        ref = route[operation]["requestBody"]["content"]["application/json"]["schema"][
            "$ref"
        ].split("/")[-1]
        assert schema["components"]["schemas"][ref]["additionalProperties"] is False
