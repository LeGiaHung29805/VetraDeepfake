"""006 additions preserve the four operator routes and the nine-field export."""

from backend.app.main import create_app
from backend.app.storage.db import engine


def test_case_cursor_and_export_contract():
    doc = create_app(engine(test=True), test=True).openapi()
    op = doc["paths"]["/api/v1/admin/cases"]["get"]
    params = {p["name"]: p for p in op["parameters"]}
    assert params["cursor"]["schema"]["anyOf"][0]["maxLength"] == 2048
    assert not params["cursor"]["required"]
    assert op["security"] == [{"staffSession": []}]
    response = op["responses"]["200"]["content"]["application/json"]["schema"]
    page = doc["components"]["schemas"][response["$ref"].split("/")[-1]]
    assert set(page["required"]) == {
        "items",
        "truncated",
        "page_cursor",
        "next_cursor",
        "as_of",
        "snapshot_expires_at",
    }
    export = doc["paths"]["/api/v1/admin/cases/{id}/summary"]["get"]
    ref = export["responses"]["200"]["content"]["application/json"]["schema"]["$ref"]
    summary = doc["components"]["schemas"][ref.split("/")[-1]]
    assert summary["additionalProperties"] is False
    assert set(summary["properties"]) == {
        "case_ref",
        "synthetic",
        "scenario_code",
        "model_id",
        "release_id",
        "p1",
        "revision",
        "decision",
        "review_state",
    }
    users = doc["paths"]["/api/v1/admin/users"]["get"]
    assert "cursor" not in {p["name"] for p in users["parameters"]}
