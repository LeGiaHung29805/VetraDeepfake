import json
from pathlib import Path

import pytest

from backend.app.main import create_app
from backend.app.monitoring.models import OPS_MEDIA
from backend.app.monitoring.ops_routes import accepts
from backend.app.storage.db import engine
from backend.app.storage.transactions import Problem


def test_008_content_negotiation_and_baseline_schemas():
    schema = create_app(engine("app", True), test=True).openapi()
    baseline = json.loads(
        (Path(__file__).parents[2] / "contracts/ENG03_OpenAPI_v4.4.json").read_text(
            encoding="utf-8"
        )
    )
    for name, value in baseline["components"]["schemas"].items():
        assert schema["components"]["schemas"][name] == value
    for suffix in ("overview", "traces/{trace_id}"):
        path = "/api/v1/admin/monitoring/" + suffix
        old = baseline["paths"][path]["get"]["responses"]["200"]["content"]
        new = schema["paths"][path]["get"]["responses"]["200"]["content"]
        assert new["application/json"] == old["application/json"]
        assert new[OPS_MEDIA]["schema"]["$ref"].startswith("#/components/schemas/Ops")
    assert not accepts("*/*")
    assert not accepts("application/json")
    assert accepts(OPS_MEDIA)
    assert not accepts(OPS_MEDIA + ";q=0, application/json")
    with pytest.raises(Problem):
        accepts("application/xml")
    published = json.loads(
        (
            Path(__file__).parents[2]
            / "specs/backend/008-system-monitoring/contracts/monitoring.openapi.json"
        ).read_text(encoding="utf-8")
    )
    for group, components in published["components"].items():
        for name, value in components.items():
            if name != "staffCookie":
                assert value == schema["components"][group][name]
    assert len(published["paths"]) == 4
    for path, operations in published["paths"].items():
        op = operations["get"]
        assert "406" in op["responses"]
        expected = "staffCookie" if path.startswith("/web/") else "bearerAuth"
        assert op["security"] == [{expected: []}]


def test_ops_v3_opt_in():
    from backend.app.monitoring.models import VEE_MEDIA

    assert accepts(VEE_MEDIA) == VEE_MEDIA
    assert accepts(f"{OPS_MEDIA}, {VEE_MEDIA}") == VEE_MEDIA
    assert accepts(f"{OPS_MEDIA}, {VEE_MEDIA};q=0") == OPS_MEDIA
    assert not accepts("*/*")
    with pytest.raises(Problem):
        accepts(VEE_MEDIA + ";q=0")
    app = create_app(engine("app", True), test=True)
    for prefix, schema in (("", app.openapi()), ("/web", app.state.web_openapi)):
        for path in ("overview", "traces/{trace_id}"):
            op = schema["paths"][prefix + "/api/v1/admin/monitoring/" + path]["get"]
            assert set(op["responses"]["200"]["content"]) == {
                "application/json",
                OPS_MEDIA,
                VEE_MEDIA,
            }
