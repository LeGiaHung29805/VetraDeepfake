import json
from pathlib import Path

from backend.app.main import create_app
from backend.app.storage.db import engine


def test_all_knowledge_wire_schemas_and_roles_remain_frozen():
    original = json.loads(
        (Path(__file__).parents[2] / "contracts/ENG03_OpenAPI_v4.4.json").read_text(
            encoding="utf-8"
        )
    )
    current = create_app(engine("app", True), test=True).openapi()
    for name, value in original["components"]["schemas"].items():
        assert current["components"]["schemas"][name] == value
    operations = 0
    for path, methods in original["paths"].items():
        if "/knowledge/" not in path and path != "/api/v1/admin/feedback/review":
            continue
        for method, op in methods.items():
            actual = current["paths"][path][method]
            assert actual["requestBody"] if "requestBody" in op else True
            assert actual.get("requestBody") == op.get("requestBody")
            assert actual["responses"] == op["responses"]
            assert actual["x-required-role"] == op["x-required-role"]
            assert actual["security"] == [{"bearerAuth": []}]
            operations += 1
    assert operations == 12
    artifact = json.loads(
        (
            Path(__file__).parents[2]
            / "specs/backend/003-knowledge-release/contracts/knowledge-workflow.openapi.json"
        ).read_text(encoding="utf-8")
    )
    assert len(artifact["paths"]) == 30
    for path, methods in artifact["paths"].items():
        for method, op in methods.items():
            if path.startswith("/web/"):
                assert op["security"] == [{"staffCookie": []}]
                if method != "get":
                    required = {
                        p["name"] for p in op["parameters"] if p.get("required")
                    }
                    assert {"Origin", "X-CSRF-Token", "Idempotency-Key"} <= required
            else:
                assert op == current["paths"][path][method]
    for group, values in artifact["components"].items():
        for name, value in values.items():
            if name != "staffCookie":
                assert value == current["components"][group][name]
