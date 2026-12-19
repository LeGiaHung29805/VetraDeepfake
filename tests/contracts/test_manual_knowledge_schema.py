import json
from pathlib import Path

from jsonschema import Draft202012Validator

from backend.app.main import create_app
from backend.app.storage.db import engine


def test_manual_schema_does_not_replace_frozen_contracts():
    schema = create_app(engine("app", True), test=True).openapi()
    baseline = json.loads(
        (Path(__file__).parents[2] / "contracts/ENG03_OpenAPI_v4.4.json").read_text(
            encoding="utf-8"
        )
    )
    for name, value in baseline["components"]["schemas"].items():
        assert schema["components"]["schemas"][name] == value
    for path, model in [
        ("/api/v1/admin/knowledge/manual/releases", "ManualReleaseListing"),
        ("/api/v1/deepfake/assessments/{request_id}/knowledge", "ManualKnowledgeView"),
    ]:
        assert (
            schema["paths"][path]["get"]["responses"]["200"]["content"][
                "application/json"
            ]["schema"]["$ref"]
            == "#/components/schemas/" + model
        )
    assert "/api/v1/admin/knowledge/publish" not in schema["paths"]
    root = Path(__file__).parents[2] / "specs/backend/003-knowledge-release/contracts"
    manifest = json.loads(
        (root / "manual-manifest.schema.json").read_text(encoding="utf-8")
    )
    Draft202012Validator.check_schema(manifest)
    published = json.loads(
        (root / "manual-knowledge.openapi.json").read_text(encoding="utf-8")
    )
    assert len(published["paths"]) == 4
    for path, operation in published["paths"].items():
        assert operation["get"]["responses"]["422"]["content"]["application/json"][
            "schema"
        ] == {"$ref": "#/components/schemas/Error"}
    for group, items in published["components"].items():
        for name, value in items.items():
            if name not in ("staffCookie", "userCookie"):
                assert schema["components"][group][name] == value
